# Threads 투고 자동 생성 (서비스 교체형)

## 구조
| 파일 | 역할 | 바꾸는 빈도 |
|---|---|---|
| `META_PROMPT.md` | 공통 규칙(바이럴 원칙·투고 타입·薬機法/景表法/ステマ 체크·출력 형식) | 거의 안 바꿈 |
| `services/<id>.md` | 홍보 대상 서비스 프로필 (지금: `belleup_jp`) | 서비스마다 1개 |
| `references/reference_posts.md` | 반응 좋은 레퍼런스 글 본문 + 수치 | 수시로 추가 |
| `scripts/build_prompt.py` | 위 3개를 합쳐 완성 프롬프트 생성 | — |

## 사용
```bash
python3 threads/scripts/build_prompt.py --service belleup_jp --count 7 --theme "冬の乾燥"
# → threads/output/belleup_jp_YYYYMMDD_prompt.md 를 Claude에 붙여넣기
```

## 서비스 바꾸기
1. `services/_TEMPLATE.md` 복사 → `services/ample_n.md` 등으로 저장, 사실만 채우기
2. `--service ample_n` 으로 실행. 메타프롬프트·레퍼런스는 그대로 재사용
