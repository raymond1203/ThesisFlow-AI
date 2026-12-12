"""화면 시험 (Windows의 Chrome, NFR-06) — T-09a, T-09b(화면), T-04f, IF-01(화면).

기준의 출처 (docs/srs.md)
- T-09a: "앱이 뜨고 '데모 모드'와 빠진 설정 이름이 표시됨"
- T-09b: "화면 시험은 Playwright 네트워크 기록에서 localhost가 아닌 요청 0건" (Q-19)
- T-04f: "답의 인용을 누름 → 클릭 1번으로 그 구간 본문과 문서 제목·공개 시각(KST)·원문 링크가 보임"
- IF-01: "빈 입력 → 빠진 항목 이름 표시. 형식 오류·미래 시각 → 이유 표시, 분석 실행 0건"
화면 요소 이름(#mode-banner, #run 등)은 설계 7.3절의 화면 약속이다.
"""
from __future__ import annotations

import socket
import threading
import time
from contextlib import contextmanager
from datetime import datetime, timedelta
from urllib.parse import urlparse

import httpx
import pytest
import uvicorn

from app.config import load_settings
from app.main import create_app
from tests.oracle.judge import KST
from tests.support.fakes import FakeClock, FakeLLM, FakeSec, TEST_KEY, TEST_UA, company_payloads

playwright_api = pytest.importorskip("playwright.sync_api")


def free_port() -> int:
    with socket.socket() as s:
        s.bind(("127.0.0.1", 0))
        return s.getsockname()[1]


@contextmanager
def serve(app):
    port = free_port()
    server = uvicorn.Server(uvicorn.Config(app, host="127.0.0.1", port=port, log_level="warning"))
    thread = threading.Thread(target=server.run, daemon=True)
    thread.start()
    deadline = time.time() + 15
    while not server.started:
        if time.time() > deadline:
            raise RuntimeError("server did not start")
        time.sleep(0.05)
    try:
        yield f"http://127.0.0.1:{port}"
    finally:
        server.should_exit = True
        thread.join(timeout=10)


@pytest.fixture(scope="module")
def browser():
    with playwright_api.sync_playwright() as p:
        try:
            b = p.chromium.launch(channel="chrome", headless=True)
        except Exception as exc:  # Chrome이 없는 환경
            pytest.skip(f"Chrome을 띄울 수 없음: {exc}")
        yield b
        b.close()


def is_local(url: str) -> bool:
    host = urlparse(url).hostname
    return url.startswith(("data:", "blob:", "about:")) or host in {"127.0.0.1", "localhost", "::1"}


def test_T09a_T09b_T04f_demo_scenario_in_browser(tmp_path, browser):
    app = create_app(load_settings({}, data_dir=tmp_path))
    with serve(app) as base:
        page = browser.new_page()
        requests: list[str] = []
        page.on("request", lambda r: requests.append(r.url))
        page.goto(base)

        banner = page.locator("#mode-banner")
        banner.wait_for()
        assert "데모 모드" in banner.inner_text()
        assert "ANTHROPIC_API_KEY" in banner.inner_text()
        assert "SEC_USER_AGENT" in banner.inner_text()

        options = page.locator("#cutoff-select option")
        assert options.count() == 3

        page.click("#run")
        page.locator(".claim").first.wait_for(timeout=15000)
        assert page.locator(".claim").count() >= 1

        page.locator(".citation").first.click()
        panel = page.locator("#passage-panel")
        panel.wait_for(state="visible")
        assert panel.locator(".passage-text").inner_text().strip()
        assert panel.locator(".passage-title").inner_text().strip()
        assert "KST" in panel.locator(".passage-time").inner_text()
        assert panel.locator("a.passage-link").get_attribute("href").startswith("https://www.sec.gov/Archives/")

        page.click("#compare")
        page.locator("#calc-table tbody tr").first.wait_for(timeout=15000)
        assert page.locator("#calc-table tbody tr").count() >= 1
        page.close()

    assert requests
    assert [u for u in requests if not is_local(u)] == []


def test_IF01_input_errors_in_browser(tmp_path, browser):
    sec = FakeSec()
    sec.install(company_payloads())
    llm = FakeLLM()
    clock = FakeClock()
    settings = load_settings({"ANTHROPIC_API_KEY": TEST_KEY, "SEC_USER_AGENT": TEST_UA}, data_dir=tmp_path)
    app = create_app(settings, sec_transport=sec.transport(), llm=llm, clock=clock)
    with serve(app) as base:
        assert httpx.post(f"{base}/api/companies", json={"ticker": "TST"}, timeout=30).status_code == 200
        page = browser.new_page()
        page.goto(base)
        page.locator("#run").wait_for()

        page.click("#run")
        error = page.locator("#form-error")
        error.wait_for(state="visible")
        for name in ["종목", "기준 시각", "질문"]:
            assert name in error.inner_text()

        page.fill("#tickers", "TST")
        page.fill("#question", "데이터센터 수요가 매출에 준 영향은?")
        page.fill("#cutoff", "2026/06/30 18:00")
        page.click("#run")
        page.wait_for_function("document.querySelector('#form-error').innerText.includes('형식')")

        future = (datetime.fromtimestamp(clock.now(), KST) + timedelta(days=1)).strftime("%Y-%m-%d %H:%M")
        page.fill("#cutoff", future)
        page.click("#run")
        page.wait_for_function("document.querySelector('#form-error').innerText.includes('지금보다 늦')")
        page.close()

        assert httpx.get(f"{base}/api/analyses", timeout=30).json() == []
    assert llm.calls == []
