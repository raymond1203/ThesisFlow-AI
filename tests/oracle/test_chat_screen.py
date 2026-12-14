"""채팅창 화면 시험 (Windows의 Chrome, NFR-06) — FR-12 화면, IF-01 칩, IF-03 실패 안내, FR-09 채팅판, FR-11 T-11b.

기준의 출처 (docs/srs.md v1.1)
- T-09a: "앱이 뜨고 '데모 모드'와 빠진 설정 이름(둘 다 없으면 둘 다)이 표시됨"
- T-09b M2 (설계 10.8): 데모 채팅 시나리오에서 Playwright 네트워크 기록의 localhost 밖 요청 0건, `next start`의 연결 감시 기록 0건
- T-11b: "주장 카드의 출처 표시를 누름 → 클릭 1번으로 원문 패널에 그 구간 본문과 문서 제목·공개 시각(KST)·원문 링크가 보임"
- T-12a (화면): "한 대화에 같은 종목으로 질문 두 개를 차례로 보냄 → … 화면에 질문·답 메시지 4개가 보낸 순서대로 보임"
- T-12c: "데모 모드의 빈 대화 → 고정 질문 3개가 제안으로 보이고, 하나를 골라 보내면 녹화된 답이 대화에 재생되고, 제안은 그 뒤에도
  보이며, 이어서 다른 제안을 골라 보내면 그 답이 같은 대화에 이어 붙음. 제안 밖 자유 입력 → 안내만 나오고 재생·답 생성이 0건"
  제안을 누르면 입력칸에 그 질문, 종목 칩은 그 질문의 종목으로 잠김, 기준 시각 칩은 녹화 기준 시각 3개(기본 가장 늦은 것) (설계 10.6)
- T-12d: "메시지가 4개인 대화에서 같은 브라우저로 페이지를 다시 엶 → 같은 4개 메시지가 같은 순서로 보임"
- T-12e (화면): "가짜 Claude가 늦게 답하는 동안 → 진행 상태에 '답 쓰는 중'이 보이고, 검사를 마친 답이 오기 전에는 그 답의 주장 글이
  화면(DOM)에 없음"
- IF-01 M2: "실제 모드의 채팅창에서 종목 칩이 빈 채 보냄 → 빠진 항목 이름 표시, 요청 0건. 기준 시각 칩에 형식 오류·미래 시각 →
  이유 표시, 요청 0건. 데모 모드의 기준 시각 칩은 고른 질문의 녹화 기준 시각 3개만 고를 수 있고 기본은 가장 늦은 것".
  기준 시각 칩의 기본은 지금(FR-12 "기본은 지금"), 빠진 질문도 이름을 보임(IF-01 "필수값이 빠지면 어느 값인지 표시")
- IF-03 M2: 채팅 경로 실패 → "실패 안내, 저장된 답 0건"

화면 요소 이름(#chat-log, .msg-user, .msg-answer, .suggestion, #chip-tickers, #chip-cutoff, #composer, #send, #composer-error,
#progress, .claim, .citation, #passage-panel)은 설계 10.6의 약속이다.
"""
from __future__ import annotations

import json
import threading
from datetime import datetime, timedelta
from urllib.parse import urlparse

import httpx
import pytest

from app.config import load_settings
from app.main import create_app
from tests.oracle.judge import KST
from tests.support.fakes import FakeClock, FakeLLM, FakeSec, TEST_KEY, TEST_UA, company_payloads, default_answer
from tests.support.web import build_problem, web_stack

playwright_api = pytest.importorskip("playwright.sync_api")
PROBLEM = build_problem()
pytestmark = pytest.mark.skipif(PROBLEM is not None, reason=f"채팅창 빌드 없음: {PROBLEM}")

Q1 = "데이터센터 수요가 매출에 준 영향은?"
Q2 = "그 수요가 다음 분기에도 이어질까?"
FIRST_CLAIM = "공시는 수요 증가를 언급한다."      # tests/support/fakes.py default_answer의 사실 주장 글
EARLY = "2026-06-01 09:00"
LATE = "2026-12-01 09:00"
MESSAGES = "#chat-log .msg-user, #chat-log .msg-answer"


@pytest.fixture(scope="module")
def browser():
    with playwright_api.sync_playwright() as p:
        try:
            b = p.chromium.launch(channel="chrome", headless=True)
        except Exception as exc:  # Chrome이 없는 환경
            pytest.skip(f"Chrome을 띄울 수 없음: {exc}")
        yield b
        b.close()


@pytest.fixture(scope="module")
def stack(tmp_path_factory):
    with web_stack(tmp_path_factory.mktemp("web")) as s:
        yield s


def is_local(url: str) -> bool:
    host = urlparse(url).hostname
    return url.startswith(("data:", "blob:", "about:")) or host in {"127.0.0.1", "localhost", "::1"}


def open_chat(browser, stack):
    context = browser.new_context()
    page = context.new_page()
    requests: list[str] = []
    errors: list[str] = []
    page.on("request", lambda r: requests.append(r.url))
    page.on("pageerror", lambda e: errors.append(str(e)))
    page.goto(stack.base)
    page.wait_for_function("document.querySelector('#mode-banner') && document.querySelector('#mode-banner').innerText.trim()")
    return page, requests, errors


def messages(page) -> list[tuple[str, str]]:
    return page.eval_on_selector_all(
        MESSAGES, "els => els.map(e => [e.classList.contains('msg-user') ? 'user' : 'answer', e.innerText])")


def wait_answers(page, n: int) -> None:
    page.wait_for_function(f"document.querySelectorAll('#chat-log .msg-answer').length >= {n}", timeout=20000)


def demo_app(tmp_path):
    return create_app(load_settings({}, data_dir=tmp_path))


def real_app(tmp_path, llm: FakeLLM):
    sec = FakeSec()
    sec.install(company_payloads())
    clock = FakeClock()
    settings = load_settings({"ANTHROPIC_API_KEY": TEST_KEY, "SEC_USER_AGENT": TEST_UA}, data_dir=tmp_path)
    return create_app(settings, sec_transport=sec.transport(), llm=llm, clock=clock), clock


def ask_real(page, question: str, tickers: str, cutoff: str) -> None:
    page.fill("#chip-tickers", tickers)
    page.fill("#chip-cutoff", cutoff)
    page.fill("#composer", question)
    page.click("#send")


def demo_questions(stack) -> list[dict]:
    return httpx.get(stack.base + "/api/demo/questions", timeout=30).json()


# ---------- 데모 모드 ----------


def test_T09a_T12c_T11b_T09b_demo_chat(tmp_path, browser, stack):
    stack.use(demo_app(tmp_path))
    fixed = {q["id"]: q for q in demo_questions(stack)}
    page, requests, errors = open_chat(browser, stack)

    banner = page.locator("#mode-banner").inner_text()
    assert "데모 모드" in banner and "ANTHROPIC_API_KEY" in banner and "SEC_USER_AGENT" in banner

    suggestions = page.locator(".suggestion")
    suggestions.first.wait_for()
    assert suggestions.count() == 3
    assert sorted(suggestions.evaluate_all("els => els.map(e => e.dataset.questionId)")) == sorted(fixed)

    first, second = "q1", "q3"
    page.click(f".suggestion[data-question-id={first}]")
    assert page.input_value("#composer") == fixed[first]["question"]
    assert not page.locator("#chip-tickers").is_editable()
    for ticker in fixed[first]["tickers"]:
        assert ticker in (page.input_value("#chip-tickers") or page.inner_text("#chip-tickers"))
    options = page.eval_on_selector_all("#chip-cutoff option", "els => els.map(e => e.value)")
    assert sorted(options) == sorted(fixed[first]["cutoffs"])
    assert page.input_value("#chip-cutoff") == max(fixed[first]["cutoffs"])

    page.click("#send")
    wait_answers(page, 1)
    assert page.locator("#chat-log .msg-answer").first.locator(".claim").count() >= 1
    assert page.locator(".suggestion").count() == 3

    page.locator(".citation").first.click()
    panel = page.locator("#passage-panel")
    panel.wait_for(state="visible")
    assert panel.locator(".passage-text").inner_text().strip()
    assert panel.locator(".passage-title").inner_text().strip()
    assert "KST" in panel.locator(".passage-time").inner_text()
    assert panel.locator("a.passage-link").get_attribute("href").startswith("https://www.sec.gov/Archives/")

    page.click(f".suggestion[data-question-id={second}]")
    page.click("#send")
    wait_answers(page, 2)
    listed = messages(page)
    assert [kind for kind, _ in listed] == ["user", "answer", "user", "answer"]
    assert fixed[first]["question"] in listed[0][1] and fixed[second]["question"] in listed[2][1]

    page.fill("#composer", "엔비디아 재고 위험은?")
    page.click("#send")
    page.locator("#composer-error").wait_for(state="visible")
    assert page.inner_text("#composer-error").strip()
    page.wait_for_timeout(500)
    assert len(messages(page)) == 4
    assert len(httpx.get(stack.base + "/api/analyses", timeout=30).json()) == 2

    assert errors == []
    page.context.close()
    assert requests and [u for u in requests if not is_local(u)] == []
    assert stack.guard_lines() == []


def test_T12d_reopen_shows_same_messages(tmp_path, browser, stack):
    stack.use(demo_app(tmp_path))
    page, _, _ = open_chat(browser, stack)
    page.locator(".suggestion").first.wait_for()
    for qid in ("q1", "q2"):
        page.click(f".suggestion[data-question-id={qid}]")
        page.click("#send")
        wait_answers(page, 1 if qid == "q1" else 2)
    before = messages(page)
    assert len(before) == 4
    page.reload()
    wait_answers(page, 2)
    assert messages(page) == before
    page.context.close()


# ---------- 실제 모드 (가짜 SEC·가짜 Claude) ----------


def test_T12a_followup_messages_in_order(tmp_path, browser, stack):
    llm = FakeLLM()
    app, _ = real_app(tmp_path, llm)
    stack.use(app)
    page, _, _ = open_chat(browser, stack)
    ask_real(page, Q1, "TST", EARLY)
    wait_answers(page, 1)
    ask_real(page, Q2, "TST", LATE)
    wait_answers(page, 2)
    listed = messages(page)
    assert [kind for kind, _ in listed] == ["user", "answer", "user", "answer"]
    assert Q1 in listed[0][1] and Q2 in listed[2][1]
    assert FIRST_CLAIM in json.dumps(llm.params("answer")[-1]["messages"], ensure_ascii=False)
    page.context.close()


def test_T12e_progress_shows_writing_and_no_claim_before_answer(tmp_path, browser, stack):
    release = threading.Event()

    def slow(params):
        release.wait(timeout=20)
        return default_answer(params)

    app, _ = real_app(tmp_path, FakeLLM(answer_builder=slow))
    stack.use(app)
    page, _, _ = open_chat(browser, stack)
    try:
        ask_real(page, Q1, "TST", LATE)
        page.wait_for_function("document.querySelector('#progress') && "
                               "document.querySelector('#progress').innerText.includes('답 쓰는 중')", timeout=20000)
        assert FIRST_CLAIM not in page.evaluate("document.documentElement.outerHTML")
    finally:
        release.set()
    wait_answers(page, 1)
    assert FIRST_CLAIM in page.inner_text("#chat-log")
    page.context.close()


def test_IF01_chips_in_real_mode(tmp_path, browser, stack):
    llm = FakeLLM()
    app, clock = real_app(tmp_path, llm)
    stack.use(app)
    page, requests, _ = open_chat(browser, stack)
    page.locator("#chip-cutoff").wait_for()

    default = datetime.strptime(page.input_value("#chip-cutoff"), "%Y-%m-%d %H:%M").replace(tzinfo=KST)
    assert abs(default - datetime.now(KST)) <= timedelta(minutes=2)

    def error_after_send() -> str:
        page.click("#send")
        page.locator("#composer-error").wait_for(state="visible")
        return page.inner_text("#composer-error")

    page.fill("#chip-tickers", "")
    page.fill("#composer", Q1)
    assert "종목" in error_after_send()

    page.fill("#chip-tickers", "TST")
    page.fill("#composer", "")
    assert "질문" in error_after_send()

    page.fill("#composer", Q1)
    page.fill("#chip-cutoff", "2026/06/30 18:00")
    page.click("#send")
    page.wait_for_function("document.querySelector('#composer-error').innerText.includes('형식')")

    future = (datetime.fromtimestamp(clock.now(), KST) + timedelta(days=1)).strftime("%Y-%m-%d %H:%M")
    page.fill("#chip-cutoff", future)
    page.click("#send")
    page.wait_for_function("document.querySelector('#composer-error').innerText.includes('지금보다 늦')")

    assert [u for u in requests if "/turns" in u] == []
    assert llm.calls == []
    page.context.close()


def test_IF03_failure_notice_in_chat(tmp_path, browser, stack):
    llm = FakeLLM(failures={"answer": ["refusal", "refusal"]})
    app, _ = real_app(tmp_path, llm)
    stack.use(app)
    page, _, _ = open_chat(browser, stack)
    ask_real(page, Q1, "TST", LATE)
    page.wait_for_function("document.querySelector('#composer-error') && "
                           "document.querySelector('#composer-error').innerText.includes('실패')", timeout=20000)
    assert page.locator(".claim").count() == 0
    assert httpx.get(stack.base + "/api/analyses", timeout=30).json() == []
    page.context.close()


# ---------- FR-11 생성형 UI 표 (T-11a·T-11c·T-11d 화면, T-11e) ----------
# 기준의 출처 (docs/srs.md v1.1)
# - T-11a: "표 구성요소가 그려지고, 표의 값 칸마다 글자가 그 칸이 가리키는 계산 기록(결과 또는 입력값)의 표시값과 같음"
# - T-11c·T-11d: "화면에 생성형 UI가 없고, 주장 카드 수가 프로그램 없는 같은 답과 같고" (T-11d는 "브라우저 pageerror가 0건"도)
# - T-11e: "데모 모드에서 생성형 UI가 든 답을 그림 → Playwright 네트워크 기록에서 localhost가 아닌 요청이 0건 (T-09b와 같은 조건)"
# 요소 이름(.genui, [data-testid=calc-table], td[data-calc])은 설계 10.6의 약속이다.

GENUI_GOOD = 'root = Panel([t])\nt = CalcTable("TST 순이익 비교", ["지표", "FY2024", "FY2025"], [["순이익", "C1", "C2"]])'
GENUI_BAD = [
    'root = Panel([t])\nt = CalcTable("순이익", ["지표", "값"], [["순이익", 120]])',
    'root = Panel([t])\nt = CalcTable("순이익", ["지표", "값"], [["순이익", "C1"]',
    'root = Panel([t])\nt = BarChart("순이익", ["C1", "C2"])',
    'root = Panel([t])\nt = CalcTable("순이익", ["지표", "값"], [["순이익", "C999"]])',
]


def with_program(programs: list[str | None]):
    queue = list(programs)

    def build(params):
        blocks = default_answer(params)
        program = queue.pop(0) if queue else None
        if program is not None:
            blocks.append({"text": "\n<<<UI\n" + program + "\nUI>>>\n", "citations": []})
        return blocks
    return build


def test_T11a_calc_table_cells_match_calc_records(tmp_path, browser, stack):
    app, _ = real_app(tmp_path, FakeLLM(answer_builder=with_program([GENUI_GOOD])))
    stack.use(app)
    page, _, errors = open_chat(browser, stack)
    ask_real(page, Q1, "TST", LATE)
    wait_answers(page, 1)
    table = page.locator(".genui [data-testid=calc-table]")
    table.first.wait_for()
    cells = page.locator(".genui td[data-calc]")
    assert cells.count() >= 1
    for i in range(cells.count()):
        cell = cells.nth(i)
        record = httpx.get(f"{stack.base}/api/calcs/{cell.get_attribute('data-calc')}", timeout=30).json()
        assert cell.inner_text().strip() == record["display"]
    assert errors == []
    page.context.close()


def test_T11c_T11d_bad_programs_hidden_and_claims_unchanged(tmp_path, browser, stack):
    app, _ = real_app(tmp_path, FakeLLM(answer_builder=with_program([None, *GENUI_BAD])))
    stack.use(app)
    page, _, errors = open_chat(browser, stack)
    for n in range(1, len(GENUI_BAD) + 2):
        ask_real(page, Q1, "TST", LATE)
        wait_answers(page, n)
    answers = page.locator("#chat-log .msg-answer")
    counts = [answers.nth(i).locator(".claim").count() for i in range(answers.count())]
    assert counts[0] >= 1 and len(set(counts)) == 1
    assert page.locator(".genui").count() == 0
    assert errors == []
    page.context.close()


def test_T11e_demo_genui_answer_has_no_outside_requests(tmp_path, browser, stack):
    import shutil
    from pathlib import Path

    demo_copy = tmp_path / "demo"
    shutil.copytree(Path(__file__).resolve().parents[2] / "demo", demo_copy)
    fixture = Path(__file__).resolve().parent / "fixtures" / "genui_demo" / "q1__20261213-0254.json"
    shutil.copy(fixture, demo_copy / "recordings" / fixture.name)
    stack.use(create_app(load_settings({}, data_dir=tmp_path / "data", demo_dir=demo_copy)))
    page, requests, errors = open_chat(browser, stack)
    page.locator(".suggestion").first.wait_for()
    page.click(".suggestion[data-question-id=q1]")
    page.select_option("#chip-cutoff", "2026-12-13 02:54")
    page.click("#send")
    wait_answers(page, 1)
    page.locator(".genui [data-testid=calc-table]").first.wait_for()
    assert page.locator(".genui td[data-calc]").count() >= 1
    assert errors == []
    page.context.close()
    assert [u for u in requests if not is_local(u)] == []
    assert stack.guard_lines() == []
