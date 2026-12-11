# 음성 → 회의록 자동 정리

Drive 폴더에 회의 음성을 올리면 전사, 회의록 작성, 스프레드시트 탭 추가까지 처리합니다.

- 음성 폴더: https://drive.google.com/drive/folders/1GrVOFAFbs6iui22BodDd856IUiyphkD7
- 회의록 시트: https://docs.google.com/spreadsheets/d/15ZWDY6K_5PiKRrJrSTssQJS8Tknj5bKev_3NbX7c3Nk/edit
- 클라우드 환경: "Prodictbuildertest (회의록 전사)" (Hugging Face, Drive 다운로드 허용)

## 절차 (Claude에게 "새 음성 정리해줘"라고 요청)

1. 폴더에서 새 음성 파일을 찾는다. 파일은 "링크가 있는 모든 사용자 - 뷰어"로 공유되어 있어야 한다.
   `curl -L "https://drive.usercontent.google.com/download?id=<ID>&export=download&confirm=t"`
2. `pip install faster-whisper` 후 전사:
   `HF_HUB_DISABLE_XET=1 python transcribe.py <audio> --out-dir out`
   (CPU 4코어 기준 실제 시간의 약 4~6배 속도, 3시간 녹음에 약 26분)
3. 발언록을 읽고 `<name>.summary.json`을 작성한다(키는 build_tab.py 참고).
   맥락·목적 추론, 주요 내용(근거 시각 포함), 결정·보류, 담당자별 액션.
4. `python build_tab.py <summary.json> <transcript.json> <out.csv>`
5. CSV를 Drive에 스프레드시트로 업로드하고 회의록 시트에 탭을 복사해 `회의명_MMDD`로 이름을 바꾼다.
6. `회의 목록`과 `액션 아이템` 탭에 행을 추가한다.

## 한계

- 발언자 구분은 하지 않는다. 회의록의 참석자·담당자는 내용으로 추정한 값이다.
- 한국어 구간 일부가 영어로 번역되어 전사되는 경우가 있다. 숫자·고유명사는 원본 음성으로 확인한다.
