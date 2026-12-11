"""회의 음성 파일 → 타임스탬프 발언록(JSON + TXT).

사용법:
    python transcribe.py <audio_file> [--out-dir DIR] [--model large-v3-turbo]

- 언어를 고정하지 않고 구간별로 자동 감지합니다(한국어/일본어/영어 혼용 회의 대응).
- 결과 JSON의 segments[]: start, end, lang, text
- 회의록 요약·액션 정리는 이 결과를 읽어 Claude가 작성합니다.
"""
import argparse
import json
import subprocess
import time
from pathlib import Path

import numpy as np
from faster_whisper import WhisperModel


def fmt(sec: float) -> str:
    sec = int(sec)
    return f"{sec // 3600:02d}:{sec % 3600 // 60:02d}:{sec % 60:02d}"


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("audio")
    ap.add_argument("--out-dir", default=".")
    ap.add_argument("--model", default="large-v3-turbo")
    args = ap.parse_args()

    audio = Path(args.audio)
    out_dir = Path(args.out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)

    model = WhisperModel(args.model, device="cpu", compute_type="int8")
    t0 = time.time()
    # ffmpeg로 16kHz mono PCM 디코딩 (PyAV 버전 호환 문제 회피)
    pcm = subprocess.run(
        ["ffmpeg", "-nostdin", "-v", "error", "-i", str(audio), "-f", "s16le", "-ac", "1", "-ar", "16000", "-"],
        check=True, capture_output=True,
    ).stdout
    samples = np.frombuffer(pcm, np.int16).astype(np.float32) / 32768.0
    segments, info = model.transcribe(
        samples,
        multilingual=True,  # 구간별 언어 감지
        vad_filter=True,
        vad_parameters={"min_silence_duration_ms": 500},
        beam_size=5,
        condition_on_previous_text=False,  # 반복 환각 방지
    )

    rows = []
    txt_path = out_dir / f"{audio.stem}.txt"
    with txt_path.open("w", encoding="utf-8") as f:
        for s in segments:
            lang = getattr(s, "language", None) or info.language
            row = {"start": round(s.start, 1), "end": round(s.end, 1), "lang": lang, "text": s.text.strip()}
            rows.append(row)
            f.write(f"[{fmt(s.start)}] ({lang}) {row['text']}\n")
            f.flush()

    meta = {
        "file": audio.name,
        "duration_sec": round(info.duration, 1),
        "main_language": info.language,
        "elapsed_sec": round(time.time() - t0, 1),
        "segments": rows,
    }
    (out_dir / f"{audio.stem}.json").write_text(json.dumps(meta, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"done: {audio.name} {fmt(info.duration)} → {len(rows)} segments in {meta['elapsed_sec']}s")


if __name__ == "__main__":
    main()
