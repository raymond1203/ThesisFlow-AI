"""FR-12 채팅 API(서버 쪽), IF-01 채팅 입력 검사, IF-03 채팅 경로, NFR-07 T-N07 채팅판, 채팅 경로의 종목 등록(FR-10, FR-09).

기준의 출처 (docs/srs.md v1.1)
- FR-12 T-12a: "한 대화에 같은 종목으로 질문 두 개를 차례로 보냄(두 번째 기준 시각 ≥ 첫 번째) → PASS if 두 번째 답 생성 호출의
  메시지에 첫 질문 글과 첫 답의 검사 뒤 주장 글이 각각 부분 문자열로 들어 있고 … 두 번째 기준 시각이 첫 번째보다 이르거나
  종목이 다르면 → PASS if 첫 답의 주장 글이 두 번째 답 생성 호출에 들어 있지 않음"
- T-12c: "하나를 골라 보내면 녹화된 답이 대화에 재생되고 … 이어서 다른 제안을 골라 보내면 그 답이 같은 대화에 이어 붙음.
  제안 밖 자유 입력 → PASS if 안내만 나오고 재생·답 생성이 0건" (화면 쪽은 test_chat_screen.py)
- T-12d: "메시지가 4개인 대화에서 같은 브라우저로 페이지를 다시 엶 → PASS if 같은 4개 메시지가 같은 순서로 보임"
  (서버 쪽: 대화를 다시 읽으면 같은 턴이 같은 순서)
- T-12e (흐름): "줄이 searching, writing, checking, answer 순서이고 주장 글은 answer 줄에만 있음". 근거 0건은 설계 10.4
  ("근거 0건이면 searching 다음 바로 answer(상태 no_evidence)")와 FR-04의 "근거를 찾지 못함"
- IF-01 M2: "실제 모드의 채팅창에서 종목 칩이 빈 채 보냄 → 빠진 항목 이름 표시, 요청 0건. 기준 시각 칩에 형식 오류·미래 시각
  → 이유 표시, 요청 0건. 데모 모드의 기준 시각 칩은 고른 질문의 녹화 기준 시각 3개만 고를 수 있고"
- IF-03 M2: "채팅 경로에 거절·시간 초과·형식 오류를 각각 주입 → 다시 요청 1회 뒤 실패 안내, 저장된 답 0건. 저장된 채팅 답마다
  실제로 답한 모델 이름이 있음(T-N07)". 변환 호출의 실패 규칙(D-41)도 같음
- FR-10 T-10b: "목록에 없는 티커 → PASS if '찾을 수 없음', 등록되지 않음". T-09c: "데모 모드에서 NVDA·AMD가 아닌 티커 → PASS if
  '데모 모드에서는 NVDA·AMD만 쓸 수 있음'이 보이고 등록되지 않으며". 설계 10.4: 종목 등록은 흐름을 열기 전에 하고 M1과 같은
  상태 코드와 문구로 돌려준다
- 설계 10.3: 저장한 대화 ID로 읽은 대화가 없으면 404 (I-04 Claude F-8)

경로, NDJSON 줄의 `type`·`stage` 이름, 턴의 필드 이름(`turns`, `status`, `answer`, `claims`, `model`)은 설계 10.4의 약속이다.
"""
from __future__ import annotations

import json
from datetime import datetime, timedelta

import pytest

from tests.oracle.judge import KST
from tests.support.fakes import FakeLLM, clone_company, company_payloads, demo_client, real_harness

LATE = "2026-12-01 09:00"     # 테스트 기업의 문서 셋이 모두 들어감
EARLY = "2026-06-01 09:00"    # 10-K와 1분기 10-Q만 들어감 (test_fr04_answer.py와 같은 기준)
Q1 = "데이터센터 수요가 매출에 준 영향은?"
Q2 = "그 수요가 다음 분기에도 이어질까?"
FAIL_KINDS = ["refusal", "timeout", "empty", "max_tokens"]
DEMO_DONE = "2026-12-13 02:54"   # 데모 고정 질문 q1·q3의 녹화 기준 시각 가운데 하나 (demo/questions.json)


# ---------- 측정 도구 ----------


def new_conversation(client) -> str:
    r = client.post("/api/chat/conversations")
    assert r.status_code == 200, r.text
    return r.json()["conversation_id"]


def send(client, conversation_id: str, **body):
    return client.post(f"/api/chat/conversations/{conversation_id}/turns", json=body)


def events(response) -> list[dict]:
    return [json.loads(line) for line in response.text.splitlines() if line.strip()]


def final_turn(response) -> dict:
    last = events(response)[-1]
    assert last["type"] == "answer", last
    return last["turn"]


def message_texts(params: dict) -> str:
    """답 생성 호출의 messages에 든 글(문자열 content와 text 블록). 검색 결과 블록은 빼지 않고 text 부분만 모은다."""
    parts = []
    for message in params.get("messages", []):
        content = message.get("content")
        if isinstance(content, str):
            parts.append(content)
        elif isinstance(content, list):
            for block in content:
                if isinstance(block, dict) and block.get("type") == "text":
                    parts.append(block["text"])
    return "\n".join(parts)


def claim_texts(turn: dict) -> list[str]:
    return [c["text"] for c in turn["answer"]["claims"] if c["text"]]


def registered(tmp_path, *payloads, llm=None):
    payloads = payloads or (company_payloads(),)
    h = real_harness(tmp_path, *payloads, llm=llm)
    for p in payloads:
        assert h.register(p["meta"]["ticker"]).status_code == 200
    return h


def turns(client, conversation_id: str) -> list[dict]:
    r = client.get(f"/api/chat/conversations/{conversation_id}")
    assert r.status_code == 200, r.text
    return r.json()["turns"]


# ---------- T-12e 흐름 ----------


def test_T12e_stream_order_and_claims_only_in_answer_line(tmp_path):
    h = registered(tmp_path)
    cid = new_conversation(h.client)
    r = send(h.client, cid, tickers=["TST"], cutoff=LATE, question=Q1)
    assert r.status_code == 200
    assert "ndjson" in r.headers["content-type"]
    lines = events(r)
    assert [e["type"] for e in lines] == ["stage", "stage", "stage", "answer"]
    assert [e["stage"] for e in lines[:3]] == ["searching", "writing", "checking"]
    turn = lines[-1]["turn"]
    assert turn["status"] == "ok"
    texts = claim_texts(turn)
    assert texts
    for e in lines[:3]:
        assert not any(t in json.dumps(e, ensure_ascii=False) for t in texts)


def test_T12e_no_evidence_goes_from_searching_to_answer(tmp_path):
    h = registered(tmp_path, llm=FakeLLM(translation="zzqxv nonexistentterm"))
    cid = new_conversation(h.client)
    lines = events(send(h.client, cid, tickers=["TST"], cutoff=LATE, question=Q1))
    assert [e["type"] for e in lines] == ["stage", "answer"]
    assert lines[0]["stage"] == "searching"
    assert lines[1]["turn"]["status"] == "no_evidence"
    assert h.llm.count("answer") == 0


# ---------- T-12a 이어 묻기 맥락 ----------


def test_T12a_followup_includes_first_question_and_checked_claims(tmp_path):
    h = registered(tmp_path)
    cid = new_conversation(h.client)
    first = final_turn(send(h.client, cid, tickers=["TST"], cutoff=EARLY, question=Q1))
    assert first["status"] == "ok"
    second = final_turn(send(h.client, cid, tickers=["TST"], cutoff=EARLY, question=Q2))   # 같은 기준 시각(≥)
    assert second["status"] == "ok"
    sent = message_texts(h.llm.params("answer")[-1])
    assert Q1 in sent
    for text in claim_texts(first):
        assert text in sent


def test_T12a_later_cutoff_also_includes(tmp_path):
    h = registered(tmp_path)
    cid = new_conversation(h.client)
    first = final_turn(send(h.client, cid, tickers=["TST"], cutoff=EARLY, question=Q1))
    final_turn(send(h.client, cid, tickers=["TST"], cutoff=LATE, question=Q2))
    sent = message_texts(h.llm.params("answer")[-1])
    for text in claim_texts(first):
        assert text in sent


def test_T12a_earlier_cutoff_excludes_first_answer(tmp_path):
    h = registered(tmp_path)
    cid = new_conversation(h.client)
    first = final_turn(send(h.client, cid, tickers=["TST"], cutoff=LATE, question=Q1))
    second = final_turn(send(h.client, cid, tickers=["TST"], cutoff=EARLY, question=Q2))
    assert second["status"] == "ok"
    sent = message_texts(h.llm.params("answer")[-1])
    for text in claim_texts(first):
        assert text not in sent


def test_T12a_other_ticker_excludes_first_answer(tmp_path):
    base = company_payloads()
    other = clone_company(base, cik=7654321, ticker="TSB", name="TestCo B Inc.")
    h = registered(tmp_path, base, other)
    cid = new_conversation(h.client)
    first = final_turn(send(h.client, cid, tickers=["TST"], cutoff=LATE, question=Q1))
    second = final_turn(send(h.client, cid, tickers=["TSB"], cutoff=LATE, question=Q2))
    assert second["status"] == "ok"
    sent = message_texts(h.llm.params("answer")[-1])
    for text in claim_texts(first):
        assert text not in sent


# ---------- T-12d 대화 다시 읽기 ----------


def test_T12d_conversation_reads_back_same_turns_in_order(tmp_path):
    h = registered(tmp_path)
    cid = new_conversation(h.client)
    a = final_turn(send(h.client, cid, tickers=["TST"], cutoff=EARLY, question=Q1))
    b = final_turn(send(h.client, cid, tickers=["TST"], cutoff=LATE, question=Q2))
    for _ in range(2):
        listed = turns(h.client, cid)
        assert [t["question"] for t in listed] == [Q1, Q2]
        assert [claim_texts(t) for t in listed] == [claim_texts(a), claim_texts(b)]


def test_unknown_conversation_is_404(tmp_path):
    h = registered(tmp_path)
    assert h.client.get("/api/chat/conversations/nope").status_code == 404
    assert send(h.client, "nope", tickers=["TST"], cutoff=LATE, question=Q1).status_code == 404
    assert h.llm.calls == []


# ---------- T-12c 데모 모드 ----------


def test_T12c_demo_fixed_questions_append_in_one_conversation(tmp_path):
    client = demo_client(tmp_path)
    cid = new_conversation(client)
    first = final_turn(send(client, cid, question_id="q1", tickers=[], cutoff=DEMO_DONE))
    second = final_turn(send(client, cid, question_id="q3", tickers=[], cutoff=DEMO_DONE))
    assert first["status"] == "ok" and claim_texts(first)
    assert second["status"] == "ok" and claim_texts(second)
    assert [t["question_id"] for t in turns(client, cid)] == ["q1", "q3"]


def test_T12c_demo_free_input_only_guidance(tmp_path):
    client = demo_client(tmp_path)
    cid = new_conversation(client)
    r = send(client, cid, question="엔비디아 재고 위험은?", tickers=["NVDA"], cutoff=DEMO_DONE)
    assert r.status_code >= 400
    assert r.json()["error"]
    assert turns(client, cid) == []
    assert client.get("/api/analyses").json() == []


def test_IF01_demo_cutoff_must_be_recorded(tmp_path):
    client = demo_client(tmp_path)
    cid = new_conversation(client)
    r = send(client, cid, question_id="q1", tickers=[], cutoff="2026-12-01 09:00")
    assert r.status_code >= 400
    assert turns(client, cid) == []


def test_T09c_chat_demo_other_ticker(tmp_path):
    client = demo_client(tmp_path)
    cid = new_conversation(client)
    r = send(client, cid, question_id="q1", tickers=["KO"], cutoff=DEMO_DONE)
    assert r.status_code >= 400
    assert "데모 모드에서는 NVDA·AMD만 쓸 수 있음" in r.text
    assert "KO" not in [c["ticker"] for c in client.get("/api/companies").json()]
    assert turns(client, cid) == []


# ---------- IF-01 채팅 입력 검사 ----------


@pytest.mark.parametrize("field, name", [("tickers", "종목"), ("cutoff", "기준 시각"), ("question", "질문")])
def test_IF01_chat_missing_field_is_named(tmp_path, field, name):
    h = registered(tmp_path)
    cid = new_conversation(h.client)
    body = {"tickers": ["TST"], "cutoff": LATE, "question": Q1}
    body[field] = [] if field == "tickers" else ""
    r = send(h.client, cid, **body)
    assert r.status_code >= 400
    assert name in r.text
    assert h.llm.calls == []
    assert turns(h.client, cid) == []


@pytest.mark.parametrize("bad", ["2026/06/30 18:00", "2026-06-30", "내일 아침"])
def test_IF01_chat_cutoff_format_error(tmp_path, bad):
    h = registered(tmp_path)
    cid = new_conversation(h.client)
    r = send(h.client, cid, tickers=["TST"], cutoff=bad, question=Q1)
    assert r.status_code >= 400
    assert "형식" in r.text
    assert h.llm.calls == []
    assert turns(h.client, cid) == []


def test_IF01_chat_future_cutoff(tmp_path):
    h = registered(tmp_path)
    cid = new_conversation(h.client)
    future = (datetime.fromtimestamp(h.clock.now(), KST) + timedelta(days=1)).strftime("%Y-%m-%d %H:%M")
    r = send(h.client, cid, tickers=["TST"], cutoff=future, question=Q1)
    assert r.status_code >= 400
    assert "지금보다 늦" in r.text
    assert h.llm.calls == []
    assert turns(h.client, cid) == []


# ---------- 채팅 경로의 종목 등록 (FR-10) ----------


def test_FR10_chat_unknown_ticker_not_found_before_stream(tmp_path):
    h = registered(tmp_path)
    cid = new_conversation(h.client)
    r = send(h.client, cid, tickers=["ZZZZQ"], cutoff=LATE, question=Q1)
    assert r.status_code == 404
    assert "찾을 수 없음" in r.text
    assert "ZZZZQ" not in [c["ticker"] for c in h.client.get("/api/companies").json()]
    assert h.llm.calls == []
    assert turns(h.client, cid) == []


def test_FR10_chat_registers_new_ticker_then_answers(tmp_path):
    h = real_harness(tmp_path, company_payloads())          # 등록하지 않은 채로 질문
    cid = new_conversation(h.client)
    turn = final_turn(send(h.client, cid, tickers=["TST"], cutoff=LATE, question=Q1))
    assert turn["status"] == "ok"
    assert "TST" in [c["ticker"] for c in h.client.get("/api/companies").json()]


# ---------- IF-03 채팅 경로 ----------


@pytest.mark.parametrize("kind", FAIL_KINDS)
def test_IF03_chat_answer_failure_retried_once_then_failed(tmp_path, kind):
    h = registered(tmp_path, llm=FakeLLM(failures={"answer": [kind, kind]}))
    cid = new_conversation(h.client)
    lines = events(send(h.client, cid, tickers=["TST"], cutoff=LATE, question=Q1))
    assert lines[-1]["type"] == "error"
    assert "실패" in lines[-1]["message"]
    assert h.llm.count("answer") == 2
    assert h.client.get("/api/analyses").json() == []
    assert all(t["answer"] is None for t in turns(h.client, cid))


@pytest.mark.parametrize("kind", FAIL_KINDS)
def test_IF03_chat_translation_failure_stops_before_answer(tmp_path, kind):
    h = registered(tmp_path, llm=FakeLLM(failures={"translate": [kind, kind]}))
    cid = new_conversation(h.client)
    lines = events(send(h.client, cid, tickers=["TST"], cutoff=LATE, question=Q1))
    assert lines[-1]["type"] == "error"
    assert h.llm.count("translate") == 2
    assert h.llm.count("answer") == 0
    assert h.client.get("/api/analyses").json() == []


@pytest.mark.parametrize("kind", FAIL_KINDS)
def test_IF03_chat_answer_succeeds_on_retry(tmp_path, kind):
    h = registered(tmp_path, llm=FakeLLM(failures={"answer": [kind]}))
    cid = new_conversation(h.client)
    turn = final_turn(send(h.client, cid, tickers=["TST"], cutoff=LATE, question=Q1))
    assert turn["status"] == "ok"
    assert h.llm.count("answer") == 2


def test_TN07_chat_answer_stores_model_that_answered(tmp_path):
    h = registered(tmp_path, llm=FakeLLM(model="claude-model-that-answered"))
    cid = new_conversation(h.client)
    turn = final_turn(send(h.client, cid, tickers=["TST"], cutoff=LATE, question=Q1))
    assert turn["answer"]["model"] == "claude-model-that-answered"
    stored = h.client.get(f"/api/analyses/{turn['answer']['analysis_id']}").json()
    assert stored["model"] == "claude-model-that-answered"
