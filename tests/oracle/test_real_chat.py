"""실제 모드 채팅 시험 (SEC·Claude에 실제로 요청) — NFR-01 답 생성, FR-12 T-12a 실제판 (SRS v1.1, M2).

사람이 .env에 ANTHROPIC_API_KEY와 SEC_USER_AGENT를 넣은 뒤, THESISFLOW_REAL_TESTS=1 일 때만 돈다 (Q-20).
Claude 호출은 D-65가 허락한 14회(변환·답 생성·다시 요청 모두 셈)를 넘기지 않는다. 넘길 차례가 오면 호출하지 않고 실패한다.

기준의 출처 (docs/srs.md v1.1)
- NFR-01: "답 생성: 실제 모드에서 기업을 먼저 등록한 뒤, 채팅 요청을 보낸 때부터 검사를 마친 답을 받은 때까지 고정 질문 5회
  → PASS if 5회 모두 60초 이하이고 그 답들에서 T-04b·T-04c 위반 0건 (Q-13). Claude 호출은 D-65 한도(실제 모드 14회) 안"
- T-12a 실제판 (D-65): "실제 모드 한 대화에서 같은 종목으로 질문 두 개 → PASS if 두 번째 답 생성 요청에 첫 답의 주장 글이 들어
  있고(시험이 Claude 호출 인자를 기록), 두 답 모두 T-04b·T-04c 위반 0건 (I-04 Claude F-10)"
- 고정 질문은 데모 고정 질문 파일 `demo/questions.json`의 질문과 종목이다. 기준 시각은 보낼 때의 지금(KST, 분 단위).
- T-04b·T-04c 판정은 `judge.answer_violations`의 같은 이름 항목이다. 채팅 턴의 `answer`는 분석 기록과 같은 모양이다(설계 10.4).
"""
from __future__ import annotations

import json
import os
import time
from datetime import datetime
from pathlib import Path

import pytest
from fastapi.testclient import TestClient

from app.config import load_settings_from_env
from app.main import create_app
from tests.oracle.judge import KST, answer_violations

pytestmark = pytest.mark.skipif(os.environ.get("THESISFLOW_REAL_TESTS") != "1",
                                reason="실제 모드 시험은 THESISFLOW_REAL_TESTS=1 일 때만")

CALL_BUDGET = 14                                  # D-65
QUESTIONS = json.loads((Path(__file__).resolve().parents[2] / "demo" / "questions.json").read_text(encoding="utf-8"))
NFR01_RUNS = 5
LIMIT_SECONDS = 60.0
FOLLOWUP = "그 수요가 다음 분기에도 이어질 것이라고 공시가 보는가?"
JUDGED = ("T-04b", "T-04c")


class RecordingBudgetedLLM:
    """실제 Claude 클라이언트를 감싸 호출 인자를 기록하고, 한도에 닿으면 호출하지 않는다."""

    def __init__(self, inner, budget: int) -> None:
        self.inner = inner
        self.budget = budget
        self.calls: list[dict] = []

    def create(self, purpose: str, **params):
        if len(self.calls) >= self.budget:
            raise RuntimeError(f"Claude 호출 한도 {self.budget}회에 닿음 — 호출하지 않음")
        self.calls.append({"purpose": purpose, "params": params})
        return self.inner.create(purpose, **params)

    def params(self, purpose: str) -> list[dict]:
        return [c["params"] for c in self.calls if c["purpose"] == purpose]


@pytest.fixture(scope="module")
def real(tmp_path_factory):
    settings = load_settings_from_env(data_dir=tmp_path_factory.mktemp("real-chat"))
    if settings.mode != "real":
        pytest.skip(f"실제 모드 설정이 없음: {settings.missing}")
    from app.llm import AnthropicLLM
    llm = RecordingBudgetedLLM(AnthropicLLM(settings), CALL_BUDGET)
    client = TestClient(create_app(settings, llm=llm))
    for ticker in sorted({t for q in QUESTIONS for t in q["tickers"]}):
        r = client.post("/api/companies", json={"ticker": ticker}, timeout=600)
        assert r.status_code == 200, r.text
    return client, llm


def now_kst() -> str:
    return datetime.now(KST).strftime("%Y-%m-%d %H:%M")


def new_conversation(client) -> str:
    r = client.post("/api/chat/conversations")
    assert r.status_code == 200, r.text
    return r.json()["conversation_id"]


def ask(client, conversation_id: str, tickers: list[str], question: str) -> tuple[dict, float]:
    started = time.perf_counter()
    r = client.post(f"/api/chat/conversations/{conversation_id}/turns",
                    json={"tickers": tickers, "cutoff": now_kst(), "question": question}, timeout=600)
    elapsed = time.perf_counter() - started
    assert r.status_code == 200, r.text
    last = json.loads(r.text.splitlines()[-1])
    assert last["type"] == "answer", last
    return last["turn"], elapsed


def judged_violations(client, turn: dict) -> list[str]:
    def lookup(pid):
        r = client.get(f"/api/passages/{pid}")
        return r.json() if r.status_code == 200 else None

    return [v for v in answer_violations(turn["answer"], lookup) if v.startswith(JUDGED)]


def summary(turn: dict, elapsed: float) -> str:
    claims = turn["answer"]["claims"]
    return (f"{elapsed:.1f}초, 상태 {turn['status']}, 주장 {len(claims)}개, "
            f"인용 {sum(len(c['citations']) for c in claims)}개, 생성형 UI {turn['genui_dropped'] or ('있음' if turn['genui'] else '없음')}")


def test_NFR01_five_fixed_questions_each_within_sixty_seconds(real):
    client, llm = real
    results = []
    for i in range(NFR01_RUNS):
        q = QUESTIONS[i % len(QUESTIONS)]
        turn, elapsed = ask(client, new_conversation(client), q["tickers"], q["question"])
        print(f"NFR-01 {i + 1}/{NFR01_RUNS} {q['id']}: {summary(turn, elapsed)}")
        results.append((q["id"], turn, elapsed))
    for qid, turn, elapsed in results:
        assert turn["status"] == "ok", (qid, turn["status"], turn["message"])
        assert turn["answer"]["claims"], qid
        assert elapsed <= LIMIT_SECONDS, (qid, elapsed)
        assert judged_violations(client, turn) == [], qid
    assert len(llm.calls) <= CALL_BUDGET


def test_T12a_real_followup_sends_first_checked_claims(real):
    client, llm = real
    q = QUESTIONS[0]
    cid = new_conversation(client)
    first, t1 = ask(client, cid, q["tickers"], q["question"])
    print(f"T-12a 첫 질문: {summary(first, t1)}")
    answers_before = len(llm.params("answer"))
    second, t2 = ask(client, cid, q["tickers"], FOLLOWUP)
    print(f"T-12a 두 번째 질문: {summary(second, t2)}")
    assert first["status"] == "ok" and second["status"] == "ok", (first["message"], second["message"])
    first_claims = [c["text"] for c in first["answer"]["claims"] if c["text"]]
    assert first_claims
    later = llm.params("answer")[answers_before:]
    assert later
    sent = json.dumps(later[-1]["messages"], ensure_ascii=False)
    for text in first_claims:
        assert json.dumps(text, ensure_ascii=False)[1:-1] in sent, text
    assert judged_violations(client, first) == []
    assert judged_violations(client, second) == []
    assert len(llm.calls) <= CALL_BUDGET
