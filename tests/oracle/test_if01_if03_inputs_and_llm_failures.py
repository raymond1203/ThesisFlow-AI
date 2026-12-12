"""IF-01 입력 검사(서버 쪽), IF-03 생성 서비스 실패 처리.

기준의 출처 (docs/srs.md 4절)
- IF-01: "필수값이 빠지면 어느 값인지 표시. 기준 시각 형식이 틀리거나 지금보다 늦으면 그 이유를 표시하고 실행하지 않음"
  판정: "빈 입력 → 빠진 항목 이름 표시. 형식 오류·미래 시각 → 이유 표시, 분석 실행 0건"
  입력 항목 이름은 IF-01 문장의 "종목·질문·기준 시각"
- IF-03: "거절(stop_reason이 refusal), 시간 초과, 형식 오류(응답에 글이 없거나 길이 한도로 잘림)는 1회 다시 요청하고,
  그래도 안 되면 실패로 표시하고 답을 저장하지 않는다. 변환 호출이 끝내 실패하면 답 생성 호출을 하지 않는다 (D-41)"
  판정: "거절·시간 초과·형식 오류를 각각 주입 → 다시 요청 1회 뒤 실패 표시, 저장된 답 0건.
  영어 검색어 변환 호출에도 각각 주입 → 같은 호출이 2번 나간 뒤 실패 표시, 답 생성 호출 0번, 저장된 답 0건"
"""
from __future__ import annotations

from datetime import datetime, timedelta

import pytest

from tests.oracle.judge import KST
from tests.support.fakes import FakeLLM, company_payloads, real_harness

CUTOFF = "2026-12-01 09:00"
KINDS = ["refusal", "timeout", "empty", "max_tokens"]


def ask(h, **overrides):
    payload = {"tickers": ["TST"], "cutoff": CUTOFF, "question": "데이터센터 수요가 매출에 준 영향은?"}
    payload.update(overrides)
    return h.client.post("/api/analyses", json=payload)


def registered(tmp_path, llm=None):
    h = real_harness(tmp_path, company_payloads(), llm=llm)
    assert h.register("TST").status_code == 200
    return h


@pytest.mark.parametrize("field, name", [("tickers", "종목"), ("cutoff", "기준 시각"), ("question", "질문")])
def test_IF01_missing_field_is_named(tmp_path, field, name):
    h = registered(tmp_path)
    empty = [] if field == "tickers" else ""
    response = ask(h, **{field: empty})
    assert response.status_code >= 400
    assert name in response.text
    assert h.llm.calls == []
    assert h.analyses() == []


def test_IF01_all_missing_fields_are_named(tmp_path):
    h = registered(tmp_path)
    response = h.client.post("/api/analyses", json={})
    assert response.status_code >= 400
    for name in ["종목", "기준 시각", "질문"]:
        assert name in response.text
    assert h.llm.calls == []


@pytest.mark.parametrize("bad", ["2026/06/30 18:00", "2026-06-30", "2026-13-01 09:00", "내일 아침"])
def test_IF01_cutoff_format_error(tmp_path, bad):
    h = registered(tmp_path)
    response = ask(h, cutoff=bad)
    assert response.status_code >= 400
    assert "형식" in response.text
    assert h.llm.calls == []
    assert h.analyses() == []


def test_IF01_future_cutoff(tmp_path):
    h = registered(tmp_path)
    future = (datetime.fromtimestamp(h.clock.now(), KST) + timedelta(days=1)).strftime("%Y-%m-%d %H:%M")
    response = ask(h, cutoff=future)
    assert response.status_code >= 400
    assert "지금보다 늦" in response.text
    assert h.llm.calls == []
    assert h.analyses() == []


@pytest.mark.parametrize("kind", KINDS)
def test_IF03_answer_call_failure_retried_once_then_failed(tmp_path, kind):
    h = registered(tmp_path, FakeLLM(failures={"answer": [kind, kind]}))
    response = ask(h)
    assert response.status_code >= 400
    assert "실패" in response.text
    assert h.llm.count("answer") == 2
    assert h.analyses() == []


@pytest.mark.parametrize("kind", KINDS)
def test_IF03_answer_call_succeeds_on_retry(tmp_path, kind):
    h = registered(tmp_path, FakeLLM(failures={"answer": [kind]}))
    response = ask(h)
    assert response.status_code == 200
    assert response.json()["status"] == "ok"
    assert h.llm.count("answer") == 2
    assert len(h.analyses()) == 1


@pytest.mark.parametrize("kind", KINDS)
def test_IF03_translation_failure_stops_before_answer(tmp_path, kind):
    h = registered(tmp_path, FakeLLM(failures={"translate": [kind, kind]}))
    response = ask(h)
    assert response.status_code >= 400
    assert "실패" in response.text
    assert h.llm.count("translate") == 2
    assert h.llm.count("answer") == 0
    assert h.analyses() == []
