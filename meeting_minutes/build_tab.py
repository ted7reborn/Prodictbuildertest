"""회의록 요약(JSON) + 발언록(transcribe.py 결과 JSON) → 시트 탭용 CSV.

사용법:
    python build_tab.py <summary.json> <transcript.json> <out.csv>

생성된 CSV를 Drive에 스프레드시트로 업로드한 뒤 회의록 파일로 탭 복사합니다.
summary.json 키: title, date, file, duration, participants, context, purpose,
                 topics[[주제, 내용, 시각]], decisions[[구분, 내용]], actions[[담당, 할 일, 기한, 우선순위, 시각]]
"""
import csv
import json
import re
import sys


def detect_lang(text: str) -> str:
    """문자 체계로 언어 판별 (Whisper 구간 언어 태그가 부정확한 경우 대비)."""
    ko = len(re.findall(r"[가-힣]", text))
    ja = len(re.findall(r"[぀-ヿ]", text))
    if ja and ja >= ko:
        return "日本語"
    if ko:
        return "한국어"
    if re.search(r"[一-鿿]", text):
        return "中文"
    return "English"


def hms(sec: float) -> str:
    s = int(sec)
    return f"[{s // 3600:02d}:{s % 3600 // 60:02d}:{s % 60:02d}]"


def main() -> None:
    summary = json.load(open(sys.argv[1], encoding="utf-8"))
    tr = json.load(open(sys.argv[2], encoding="utf-8"))
    rows: list[list[str]] = []
    add = rows.append

    add([f"회의록: {summary['title']}"])
    add([])
    add(["기본 정보"])
    for k, v in [("회의일", summary["date"]), ("원본 파일", summary["file"]), ("길이", summary["duration"]),
                 ("사용 언어", summary.get("languages", "")), ("참석자(추정)", summary["participants"]),
                 ("회의 맥락(추정)", summary["context"]), ("회의 목적(추정)", summary["purpose"])]:
        add([k, v])
    add([])
    add(["주요 내용"])
    add(["No.", "주제", "내용", "근거 발언 시각"])
    for i, (t, c, ts) in enumerate(summary["topics"], 1):
        add([str(i), t, c, ts])
    add([])
    add(["결정·보류 사항"])
    add(["구분", "내용"])
    for d in summary["decisions"]:
        add(d)
    add([])
    add(["액션 아이템"])
    add(["담당자", "할 일", "기한", "우선순위", "근거 발언 시각"])
    for a in summary["actions"]:
        add(a)
    add([])
    add(["발언록 (자동 전사, 발언자 구분 없음. 고유명사·숫자는 원본 음성으로 확인)"])
    add(["시각", "언어", "발언 내용"])
    for s in tr["segments"]:
        if s["text"]:
            add([hms(s["start"]), detect_lang(s["text"]), s["text"]])

    with open(sys.argv[3], "w", encoding="utf-8", newline="") as f:
        csv.writer(f).writerows(rows)
    print(f"{sys.argv[3]}: {len(rows)} rows")


if __name__ == "__main__":
    main()
