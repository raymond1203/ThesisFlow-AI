"""README 실행 화면 캡처 (C-02 A-06). .env와 상관없이 데모 모드로 띄워 docs/images/demo.png 를 만든다.

  uv run python scripts/capture_readme.py
"""
from __future__ import annotations

import socket
import sys
import tempfile
import threading
import time
from pathlib import Path

import uvicorn
from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from app.config import load_settings  # noqa: E402
from app.main import create_app  # noqa: E402

OUT = ROOT / "docs" / "images" / "demo.png"


def free_port() -> int:
    with socket.socket() as s:
        s.bind(("127.0.0.1", 0))
        return s.getsockname()[1]


def main(question_index: int = 1) -> None:
    settings = load_settings({}, data_dir=Path(tempfile.mkdtemp()))
    port = free_port()
    server = uvicorn.Server(uvicorn.Config(create_app(settings), host="127.0.0.1", port=port, log_level="warning"))
    threading.Thread(target=server.run, daemon=True).start()
    while not server.started:
        time.sleep(0.05)
    OUT.parent.mkdir(parents=True, exist_ok=True)
    with sync_playwright() as p:
        browser = p.chromium.launch(channel="chrome", headless=True)
        page = browser.new_page(viewport={"width": 1440, "height": 900}, device_scale_factor=1)
        page.goto(f"http://127.0.0.1:{port}/")
        page.wait_for_selector("#demo-question option[value]", state="attached")
        page.select_option("#demo-question", index=question_index)
        options = page.locator("#cutoff-select option")
        page.select_option("#cutoff-select", index=options.count() - 1)
        page.click("#run")
        page.wait_for_selector(".claim")
        page.locator(".citation").first.click()
        page.wait_for_selector("#passage-panel:not([hidden]) .passage-text mark")
        page.click("#compare")
        page.wait_for_selector("#calc-table tbody tr")
        page.evaluate("window.scrollTo(0, 0)")
        page.screenshot(path=str(OUT), full_page=False)
        browser.close()
    server.should_exit = True
    print(f"saved {OUT.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
