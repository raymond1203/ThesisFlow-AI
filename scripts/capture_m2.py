"""README M2 실행 화면 캡처 (C-02 A-06, C-06). 데모 모드로 떠 있는 채팅창(`docker compose up`)에서 docs/images/m2-chat.png 를 만든다.

  docker compose up -d --build              # .env 없이 → 데모 모드
  uv run python scripts/capture_m2.py       # 기본 주소 http://localhost:3000
"""
from __future__ import annotations

import argparse
from pathlib import Path

from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "docs" / "images" / "m2-chat.png"


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--base", default="http://localhost:3000")
    ap.add_argument("--question", default="q1", help="데모 고정 질문 ID (demo/questions.json)")
    args = ap.parse_args()
    with sync_playwright() as p:
        browser = p.chromium.launch(channel="chrome", headless=True)
        page = browser.new_page(viewport={"width": 1440, "height": 900}, device_scale_factor=1)
        page.goto(args.base)
        page.click(f".suggestion[data-question-id={args.question}]")
        page.click("#send")
        page.wait_for_selector("#chat-log .msg-answer .claim")
        page.wait_for_selector("section.genui table[data-testid=calc-table]")
        page.locator(".citation").first.click()
        page.wait_for_selector("#passage-panel .passage-text")
        dock_top = page.evaluate("document.querySelector('.dock').getBoundingClientRect().top")
        table_bottom = page.evaluate("document.querySelector('section.genui').getBoundingClientRect().bottom + window.scrollY")
        page.evaluate(f"window.scrollTo(0, {table_bottom} - {dock_top} + 16)")   # 표 아래 끝을 입력 영역 바로 위에
        page.wait_for_timeout(300)
        OUT.parent.mkdir(parents=True, exist_ok=True)
        page.screenshot(path=str(OUT), full_page=False)
        browser.close()
    print(f"saved {OUT.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
