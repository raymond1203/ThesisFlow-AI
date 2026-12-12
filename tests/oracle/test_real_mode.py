"""실제 모드 시험 (SEC·Claude에 실제로 요청) — T-10a, T-02a(실제 자료), T-03b·T-04a~T-04d(실제 모드 3회), T-N07.

사람이 .env에 ANTHROPIC_API_KEY와 SEC_USER_AGENT를 넣은 뒤, THESISFLOW_REAL_TESTS=1 일 때만 돈다 (Q-20).
Claude 호출은 D-43이 허락한 10회(변환·답 생성·다시 요청 모두 셈)를 넘기지 않는다. 넘길 차례가 오면 호출하지 않고 실패한다.

기준의 출처 (docs/srs.md)
- T-10a: "SEC 티커 목록에 있는 반도체 외 업종 티커(KO) → 등록 성공"
- T-02a: "메타데이터 8항목이 모두 비어 있지 않고 availableAt이 SEC acceptanceDateTime과 같음" (기준: SEC submissions 응답)
- T-03b: "실제 모드 질문 3개 × 기준 시각 1개의 모든 실행에서 답·계산에 쓰인 모든 자료의 availableAt ≤ cutoffAt"
- T-N07: "분석 요청마다 실제로 답한 모델 이름이 저장되어 있음"
"""
from __future__ import annotations

import os
from datetime import datetime

import httpx
import pytest
from fastapi.testclient import TestClient

from app.config import load_settings_from_env
from app.main import create_app
from tests.oracle.judge import KST, answer_violations, calc_input_violations, parse_utc

pytestmark = pytest.mark.skipif(os.environ.get("THESISFLOW_REAL_TESTS") != "1",
                                reason="실제 모드 시험은 THESISFLOW_REAL_TESTS=1 일 때만")

CALL_BUDGET = int(os.environ.get("THESISFLOW_CALL_BUDGET", "10"))
QUESTIONS = [
    (["KO"], "최근 환율 변동이 매출에 어떤 영향을 줬다고 공시에 적혀 있나?"),
    (["NVDA"], "데이터센터 매출이 늘어난 까닭으로 공시가 드는 것은?"),
    (["AMD"], "최근 설비투자와 공급망 위험에 대해 공시는 무엇을 말하나?"),
]


class BudgetedLLM:
    def __init__(self, inner, budget: int) -> None:
        self.inner = inner
        self.budget = budget
        self.used = 0

    def create(self, purpose: str, **params):
        if self.used >= self.budget:
            raise RuntimeError(f"Claude 호출 한도 {self.budget}회에 닿음 — 호출하지 않음")
        self.used += 1
        return self.inner.create(purpose, **params)


@pytest.fixture(scope="module")
def real(tmp_path_factory):
    settings = load_settings_from_env(data_dir=tmp_path_factory.mktemp("real"))
    if settings.mode != "real":
        pytest.skip(f"실제 모드 설정이 없음: {settings.missing}")
    from app.llm import AnthropicLLM
    llm = BudgetedLLM(AnthropicLLM(settings), CALL_BUDGET)
    client = TestClient(create_app(settings, llm=llm))
    return settings, client, llm


def test_T10a_T02a_register_KO(real):
    settings, client, _ = real
    response = client.post("/api/companies", json={"ticker": "KO"}, timeout=600)
    assert response.status_code == 200, response.text
    company = response.json()["company"]
    docs = client.get(f"/api/companies/{company['cik']}/documents").json()
    registered = [d for d in docs if d["status"] == "등록됨"]
    assert registered
    sec = httpx.get(f"https://data.sec.gov/submissions/CIK{int(company['cik']):010d}.json",
                    headers={"User-Agent": settings.sec_user_agent}, timeout=30).json()
    acceptance = dict(zip(sec["filings"]["recent"]["accessionNumber"], sec["filings"]["recent"]["acceptanceDateTime"]))
    for doc in registered:
        for item in ["accession", "cik", "ticker", "form", "report_date", "available_at_utc", "source_url"]:
            assert doc[item] not in (None, ""), item
        assert doc["passage_count"] >= 1
        assert parse_utc(doc["available_at_utc"]) == parse_utc(acceptance[doc["accession"]])


@pytest.mark.parametrize("tickers, question", QUESTIONS)
def test_T03b_T04abcd_TN07_real_runs(real, tickers, question):
    settings, client, llm = real
    for ticker in tickers:
        assert client.post("/api/companies", json={"ticker": ticker}, timeout=600).status_code == 200
    cutoff = datetime.now(KST).strftime("%Y-%m-%d %H:%M")
    response = client.post("/api/analyses", json={"tickers": tickers, "cutoff": cutoff, "question": question},
                           timeout=600)
    assert response.status_code == 200, response.text
    analysis = response.json()
    assert analysis["status"] == "ok"

    def lookup(pid):
        r = client.get(f"/api/passages/{pid}")
        return r.json() if r.status_code == 200 else None

    assert answer_violations(analysis, lookup) == []
    assert calc_input_violations(analysis) == []
    stored = client.get(f"/api/analyses/{analysis['analysis_id']}").json()
    assert stored["model"]
    assert llm.used <= CALL_BUDGET
