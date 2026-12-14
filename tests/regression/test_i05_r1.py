"""Inspection I-05 1회차 지적의 회귀 시험. 판정 규칙(`tests/oracle/`)은 고치지 않고, 지적된 결함을 다시 내지 않는지 본다.

기준의 출처 (docs/srs.md v1.1, docs/design.md 10절, docs/milestones/M2-plan.md 6.3)
- FR-12: "같은 대화에서 이어 물으면 …", "같은 브라우저에서 다시 열면 마지막 대화가 다시 보인다"
  설계 10.3: 대화 ID를 지우는 것은 그 대화가 없을 때(404)뿐이다
  → 실제 모드에서 없는 티커를 보내도 지금 대화와 그 메시지가 남는다 (I-05 Claude F-1)
- IF-03: "형식 오류(응답에 글이 없거나 …)는 1회 다시 요청", 생성형 UI 프로그램 글은 주장으로 세지 않는다 (M2)
  → 생성형 UI 블록만 온 응답은 글이 없는 응답이다 (I-05 Claude F-4)
- 설계 10.4: 흐름의 "마지막 한 줄이 `answer` 또는 `error`", 10.6: `#composer-error`는 실패 안내
  FR-09: 화면에 데모 모드인지(빠진 설정 이름) 실제 모드인지 표시
  → 흐름이 답 없이 끊기면 실패 안내가 나오고 질문 글이 남는다. 상태 조회가 실패하면 모드를 지어내 보이지 않는다 (I-05 Claude F-5)
- M2-K2 (a): "`api`: 네트워크를 막은 서버 시험에서 localhost 밖 연결 0건", SRS T-09b "M2: 채팅 경로도 같은 조건"
  → 데모 채팅 두 턴(제안 1 → 제안 2)을 네트워크를 막고 보내도 바깥 연결 시도 0건 (I-05 Claude F-6)
"""
from __future__ import annotations

import json

import httpx
import pytest

from tests.support.fakes import FakeLLM, NetworkBlocker, company_payloads, default_answer, demo_client, real_harness

LATE = "2026-12-01 09:00"
Q1 = "데이터센터 수요가 매출에 준 영향은?"
UI_ONLY = '<<<UI\nroot = Panel([t])\nt = CalcTable("TST 순이익", ["지표", "FY2025"], [["순이익", "C1"]])\nUI>>>'
FIRST_CLAIM = "공시는 수요 증가를 언급한다."      # tests/support/fakes.py default_answer의 사실 주장 글


def registered(tmp_path, llm=None):
    h = real_harness(tmp_path, company_payloads(), llm=llm)
    assert h.register("TST").status_code == 200
    return h


def new_conversation(client) -> str:
    r = client.post("/api/chat/conversations")
    assert r.status_code == 200, r.text
    return r.json()["conversation_id"]


def events(response) -> list[dict]:
    return [json.loads(line) for line in response.text.splitlines() if line.strip()]


def send(client, conversation_id: str, **body):
    return client.post(f"/api/chat/conversations/{conversation_id}/turns", json=body)


# ---------- F-1: 404의 두 뜻을 가른다 (서버) ----------


def test_F1_missing_conversation_and_unknown_ticker_404_are_told_apart(tmp_path):
    h = registered(tmp_path)
    missing = send(h.client, "nope", tickers=["TST"], cutoff=LATE, question=Q1)
    assert missing.status_code == 404
    assert missing.json()["kind"] == "conversation"
    assert h.client.get("/api/chat/conversations/nope").json()["kind"] == "conversation"

    cid = new_conversation(h.client)
    unknown = send(h.client, cid, tickers=["ZZZZQ"], cutoff=LATE, question=Q1)
    assert unknown.status_code == 404
    assert unknown.json()["kind"] != "conversation"
    assert h.client.get(f"/api/chat/conversations/{cid}").status_code == 200


# ---------- F-4: 생성형 UI 블록만 온 응답은 형식 오류 ----------


def test_F4_ui_block_only_answer_is_retried_then_failed(tmp_path):
    h = registered(tmp_path, llm=FakeLLM(answer_builder=lambda params: [{"text": UI_ONLY, "citations": []}]))
    cid = new_conversation(h.client)
    lines = events(send(h.client, cid, tickers=["TST"], cutoff=LATE, question=Q1))
    assert lines[-1]["type"] == "error"
    assert h.llm.count("answer") == 2
    assert h.client.get("/api/analyses").json() == []


def test_F4_ui_block_only_then_normal_answer_succeeds_on_retry(tmp_path):
    answers = iter([[{"text": UI_ONLY, "citations": []}], None])

    def builder(params):
        return next(answers) or default_answer(params)

    h = registered(tmp_path, llm=FakeLLM(answer_builder=builder))
    cid = new_conversation(h.client)
    last = events(send(h.client, cid, tickers=["TST"], cutoff=LATE, question=Q1))[-1]
    assert last["type"] == "answer" and last["turn"]["status"] == "ok"
    assert last["turn"]["answer"]["claims"]
    assert h.llm.count("answer") == 2


# ---------- F-6: 데모 채팅 두 턴, 네트워크를 막은 서버 시험 ----------


def test_F6_demo_chat_two_turns_with_network_blocked(tmp_path):
    with NetworkBlocker() as blocker:
        client = demo_client(tmp_path)
        questions = client.get("/api/demo/questions").json()
        cid = new_conversation(client)
        for q in questions[:2]:
            lines = events(send(client, cid, question=q["question"], question_id=q["id"], tickers=[],
                                cutoff=sorted(q["cutoffs"])[-1]))
            assert [e["stage"] for e in lines if e["type"] == "stage"] == ["searching", "writing", "checking"]
            assert lines[-1]["type"] == "answer" and lines[-1]["turn"]["status"] == "ok"
        assert len(client.get(f"/api/chat/conversations/{cid}").json()["turns"]) == 2
    assert blocker.attempts == []


# ---------- 화면 (F-1, F-5) ----------
# 화면 시험은 tests/oracle/test_chat_screen.py와 같은 준비(Chrome, frontend 빌드)를 쓴다. 없으면 까닭을 적고 건너뛴다.

from tests.support.web import build_problem, web_stack  # noqa: E402

PROBLEM = build_problem()
screen = pytest.mark.skipif(PROBLEM is not None, reason=f"채팅창 빌드 없음: {PROBLEM}")


@pytest.fixture(scope="module")
def browser():
    playwright_api = pytest.importorskip("playwright.sync_api")
    with playwright_api.sync_playwright() as p:
        try:
            b = p.chromium.launch(channel="chrome", headless=True)
        except Exception as exc:  # Chrome이 없는 환경
            pytest.skip(f"Chrome을 띄울 수 없음: {exc}")
        yield b
        b.close()


@pytest.fixture(scope="module")
def stack(tmp_path_factory):
    if PROBLEM is not None:
        pytest.skip(f"채팅창 빌드 없음: {PROBLEM}")
    with web_stack(tmp_path_factory.mktemp("web-i05")) as s:
        yield s


def real_app(tmp_path):
    from app.config import load_settings
    from app.main import create_app
    from tests.support.fakes import FakeClock, FakeSec, TEST_KEY, TEST_UA

    sec = FakeSec()
    sec.install(company_payloads())
    settings = load_settings({"ANTHROPIC_API_KEY": TEST_KEY, "SEC_USER_AGENT": TEST_UA}, data_dir=tmp_path)
    return create_app(settings, sec_transport=sec.transport(), llm=FakeLLM(), clock=FakeClock())


def open_chat(browser, stack):
    page = browser.new_context().new_page()
    page.goto(stack.base)
    page.wait_for_function("document.querySelector('#mode-banner') && "
                           "(document.querySelector('#mode-banner').innerText.trim() || "
                           "!document.querySelector('#composer-error').hidden)")
    return page


def ask(page, question: str, tickers: str) -> None:
    page.fill("#chip-tickers", tickers)
    page.fill("#chip-cutoff", LATE)
    page.fill("#composer", question)
    page.click("#send")


def message_count(page) -> int:
    return page.locator("#chat-log .msg-user, #chat-log .msg-answer").count()


@screen
def test_F1_unknown_ticker_keeps_conversation_on_screen(tmp_path, browser, stack):
    stack.use(real_app(tmp_path))
    page = open_chat(browser, stack)
    ask(page, Q1, "TST")
    page.wait_for_function("document.querySelectorAll('#chat-log .msg-answer').length >= 1", timeout=20000)
    saved = page.evaluate("localStorage.getItem('thesisflow.conversation')")

    ask(page, Q1, "ZZZZQ")
    page.wait_for_function("document.querySelector('#composer-error').innerText.includes('찾을 수 없음')", timeout=20000)
    assert message_count(page) == 2
    assert page.evaluate("localStorage.getItem('thesisflow.conversation')") == saved

    page.reload()
    page.wait_for_function("document.querySelectorAll('#chat-log .msg-answer').length >= 1", timeout=20000)
    assert message_count(page) == 2
    assert FIRST_CLAIM in page.inner_text("#chat-log")
    page.context.close()


class CutStream:
    """턴 요청에는 진행 줄 하나만 보내고 흐름을 끝내는 `api`. 그 밖의 요청은 뒤의 앱으로 넘긴다."""

    def __init__(self, app) -> None:
        self.app = app

    async def __call__(self, scope, receive, send):
        if scope["type"] == "http" and scope["method"] == "POST" and scope["path"].endswith("/turns"):
            await send({"type": "http.response.start", "status": 200,
                        "headers": [(b"content-type", b"application/x-ndjson")]})
            await send({"type": "http.response.body", "body": b'{"type":"stage","stage":"searching"}\n'})
            return
        await self.app(scope, receive, send)


# 설계 10.6: `#composer-error`는 실패 안내. 안내 문구는 정하지 않았으므로 보이고 비어 있지 않은지만 본다 (I-05 2회차 Claude 참고 2)
FAILURE_SHOWN = "(() => { const e = document.querySelector('#composer-error'); return !!e && e.offsetParent !== null && e.innerText.trim().length > 0; })()"


@screen
def test_F5_cut_stream_shows_failure_and_keeps_question(tmp_path, browser, stack):
    stack.use(CutStream(real_app(tmp_path)))
    page = open_chat(browser, stack)
    ask(page, Q1, "TST")
    page.wait_for_function(FAILURE_SHOWN, timeout=20000)
    assert page.input_value("#composer") == Q1
    assert page.locator("#chat-log .msg-answer").count() == 0
    page.context.close()


async def status_down(scope, receive, send):
    """`/api/status`를 포함해 모든 요청에 503을 주는 `api` (다시 뜨는 중인 처리 서버)."""
    if scope["type"] != "http":
        return
    await send({"type": "http.response.start", "status": 503, "headers": [(b"content-type", b"application/json")]})
    await send({"type": "http.response.body", "body": b'{"error": "starting"}'})


@screen
def test_F5_status_failure_does_not_show_a_mode(browser, stack):
    stack.use(status_down)
    page = open_chat(browser, stack)
    page.wait_for_function(FAILURE_SHOWN, timeout=20000)
    banner = page.inner_text("#mode-banner")
    assert "실제 모드" not in banner and "데모 모드" not in banner
    page.context.close()
    assert httpx.get(stack.base + "/api/status", timeout=30).status_code == 503


# ---------- Codex 지적 (I-05-R1-codex) ----------
# 기준의 출처
# - FR-11 T-11d·설계 10.5: 해석할 수 없는 프로그램·계산 표에 없는 행 번호 → 생성형 UI만 빼고 주장 카드 수는 같음 (Codex F-1)
# - 설계 10.5: 블록은 "줄 `<<<UI`와 줄 `UI>>>` 사이" → 글 가운데의 같은 글자는 표식이 아니라 답의 글 (Codex F-2)
# - FR-02 T-02e·M2-K9: 합본 제출을 낸 두 기업 → 각 기업의 인용 구간이 그 기업 CIK를 가리킴. 설계 10.3: 재등록 보관은 그 기업
#   (cik)의 문서만 (Codex F-3)

from tests.oracle.test_t02e_combined_filing import SHARED, TSB_CIK, TST_CIK, combined_payloads  # noqa: E402
from tests.support.fakes import add_filing, block_text, sent_search_results  # noqa: E402


def answer_with(extra_blocks: list[dict]):
    def build(params):
        return default_answer(params) + extra_blocks
    return build


def chat_turn(tmp_path, builder) -> dict:
    h = registered(tmp_path, llm=FakeLLM(answer_builder=builder))
    cid = new_conversation(h.client)
    last = events(send(h.client, cid, tickers=["TST"], cutoff=LATE, question=Q1))[-1]
    assert last["type"] == "answer", last
    return last["turn"]


def test_codex_F1_huge_row_number_drops_only_the_ui(tmp_path):
    baseline = chat_turn(tmp_path / "base", None)
    program = 'root = Panel([t])\nt = CalcTable("TST", ["지표", "값"], [["순이익", "C' + "9" * 4301 + '"]])'
    turn = chat_turn(tmp_path / "with", answer_with([{"text": "\n<<<UI\n" + program + "\nUI>>>\n", "citations": []}]))
    assert turn["status"] == "ok"
    assert turn["genui"] is None and turn["genui_dropped"]
    assert len(turn["answer"]["claims"]) == len(baseline["answer"]["claims"])


def test_codex_F2_marker_text_inside_a_sentence_is_answer_text(tmp_path):
    inline = "\n[가정] 표 표식 <<<UI 같은 글자가 문장 가운데 있어도 답의 글이다."
    turn = chat_turn(tmp_path, answer_with([{"text": inline, "citations": []}]))
    texts = [c["text"] for c in turn["answer"]["claims"]]
    assert any("<<<UI" in t for t in texts)
    assert len(texts) == 3
    assert turn["genui_dropped"] is None


def test_codex_F3_combined_filing_citations_point_to_each_cik_and_survive_the_other_reregistration(tmp_path):
    def build(params):
        block = next(b for b in sent_search_results(params) if f"-{SHARED}-p" in b["source"].split("#p=", 1)[1])
        return [{"text": "[사실] "},
                {"text": "합본 연차 보고서가 그렇게 적었다.",
                 "citations": [{"cited_text": block_text(block).split(".")[0].strip(), "source": block["source"]}]}]

    parent, child = combined_payloads()
    h = real_harness(tmp_path, parent, child, llm=FakeLLM(answer_builder=build))
    cited = {}
    for ticker, cik in (("TST", TST_CIK), ("TSB", TSB_CIK)):
        assert h.register(ticker).status_code == 200
        body = h.client.post("/api/analyses", json={"tickers": [ticker], "cutoff": LATE, "question": Q1}).json()
        citation = body["claims"][0]["citations"][0]
        assert citation["passage_id"].startswith(f"{cik}-{SHARED}-p")
        opened = h.passage(citation["passage_id"])
        assert opened["cik"] == cik and opened["ticker"] == ticker
        cited[ticker] = (body["analysis_id"], citation["passage_id"])

    add_filing(parent, accession="0001234567-26-000050", form="10-K", filingDate="2026-11-25", reportDate="2026-10-31",
               acceptanceDateTime="2026-11-25T21:00:00.000Z", primaryDocument="tst-20261031k.htm",
               html=parent["html"]["tst-20260131.htm"])
    h.sec.install(parent, child)
    assert h.register("TST").status_code == 200

    status = {cik: {d["accession"]: d["status"] for d in h.client.get(f"/api/companies/{cik}/documents").json()}
              for cik in (TST_CIK, TSB_CIK)}
    assert status[TST_CIK].get(SHARED) != "등록됨"
    assert status[TSB_CIK][SHARED] == "등록됨"
    for ticker, cik in (("TST", TST_CIK), ("TSB", TSB_CIK)):
        analysis_id, passage_id = cited[ticker]
        again = h.client.get(f"/api/analyses/{analysis_id}").json()
        assert again["claims"][0]["citations"][0]["passage_id"] == passage_id
        assert h.passage(passage_id)["cik"] == cik and h.passage(passage_id)["text"]
    tsb = h.client.get("/api/search", params={"q": "revenue", "tickers": "TSB", "cutoff": LATE}).json()
    assert any(p["accession"] == SHARED for p in tsb["passages"])
