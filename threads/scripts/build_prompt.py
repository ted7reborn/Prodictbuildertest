#!/usr/bin/env python3
"""메타프롬프트 + 서비스 프로필 + 레퍼런스 글 → 붙여넣기용 완성 프롬프트 생성.

예)
  python3 threads/scripts/build_prompt.py --service belleup_jp
  python3 threads/scripts/build_prompt.py --service belleup_jp --count 7 --theme "겨울 건조"
"""
import argparse, datetime, pathlib, re, sys

ROOT = pathlib.Path(__file__).resolve().parent.parent


def load_reference_posts(path: pathlib.Path) -> str:
    text = path.read_text(encoding="utf-8")
    blocks = re.split(r"^### POST\s*$", text, flags=re.M)[1:]
    filled = []
    for b in blocks:
        body = re.search(r"```\s*\n(.*?)```", b, flags=re.S)
        if body and body.group(1).strip():
            filled.append("### POST" + b.rstrip())
    return "\n\n".join(filled) if filled else "(参考投稿なし。STEP1は省略)"


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--service", required=True, help="services/<id>.md 의 id")
    p.add_argument("--count", type=int, default=7, help="만들 투고 수 (기본 1주=7)")
    p.add_argument("--theme", default="", help="이번 주 테마/시즌 (선택)")
    a = p.parse_args()

    svc = ROOT / "services" / f"{a.service}.md"
    if not svc.exists():
        sys.exit(f"서비스 프로필 없음: {svc}\n→ services/_TEMPLATE.md 를 복사해 만드세요.")

    task = f"【サービスプロフィール】の投稿配分に従い、Threads投稿案を{a.count}本作ってください。"
    if a.theme:
        task += f" 今回のテーマ・季節要素:{a.theme}"

    prompt = (ROOT / "META_PROMPT.md").read_text(encoding="utf-8")
    prompt = prompt.split("---", 1)[1].strip()  # 상단 사용법 설명 제거
    prompt = (prompt
              .replace("{{SERVICE_PROFILE}}", svc.read_text(encoding="utf-8").strip())
              .replace("{{REFERENCE_POSTS}}", load_reference_posts(ROOT / "references" / "reference_posts.md"))
              .replace("{{TASK}}", task))

    out = ROOT / "output" / f"{a.service}_{datetime.date.today():%Y%m%d}_prompt.md"
    out.write_text(prompt, encoding="utf-8")
    print(out)


if __name__ == "__main__":
    main()
