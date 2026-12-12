"""FR-09 데모 모드 — T-09a, T-09b(서버), T-09c, T-09d (docs/srs.md 2절 FR-09, 1.3절).

기준의 출처
- T-09a: "ANTHROPIC_API_KEY나 SEC_USER_AGENT 없이 시작 → 앱이 뜨고 '데모 모드'와 빠진 설정 이름(둘 다 없으면 둘 다)이 표시됨"
- T-09b: "네트워크를 끊고 데모 시나리오 → 질문 → 출처 달린 답 → 수치 비교까지 오류 없이 끝나고 외부 요청 0건"
  측정: localhost가 아닌 곳으로의 연결을 막은 설정 (Q-19)
- T-09c: "NVDA·AMD가 아닌 티커 → '데모 모드에서는 NVDA·AMD만 쓸 수 있음'이 보이고 등록되지 않으며 외부 요청 0건"
- T-09d: "데모 질문 하나를 기준 시각 3개로 각각 실행 → 기준 시각 선택지가 녹화한 3개뿐이고, 재생된 답의 녹화 기준 시각이 고른 값과 같음"
"""
from __future__ import annotations

import pytest

from tests.support.fakes import NetworkBlocker, demo_client

KEY = "ANTHROPIC_API_KEY"
UA = "SEC_USER_AGENT"
DEMO_ONLY = "데모 모드에서는 NVDA·AMD만 쓸 수 있음"


@pytest.mark.parametrize(
    "environ, missing",
    [
        ({}, {KEY, UA}),
        ({UA: "Example Research research-desk@example.com"}, {KEY}),
        ({KEY: "test-anthropic-key-0000-not-real"}, {UA}),
    ],
)
def test_T09a_demo_mode_and_missing_settings_are_shown(tmp_path, environ, missing):
    client = demo_client(tmp_path, environ)
    status = client.get("/api/status").json()
    assert status["mode"] == "demo"
    assert set(status["missing"]) == missing
    page = client.get("/")
    assert page.status_code == 200
    assert "데모 모드" in page.text
    for name in missing:
        assert name in page.text


def test_T09c_other_ticker_is_refused_in_demo_mode(tmp_path):
    client = demo_client(tmp_path)
    with NetworkBlocker() as blocker:
        response = client.post("/api/companies", json={"ticker": "KO"})
        companies = client.get("/api/companies").json()
    assert response.status_code >= 400
    assert DEMO_ONLY in response.text
    assert all(c["ticker"] != "KO" for c in companies)
    assert blocker.attempts == []


def test_T09d_cutoff_choices_are_the_three_recordings(tmp_path):
    client = demo_client(tmp_path)
    questions = client.get("/api/demo/questions").json()
    assert len(questions) == 3
    for question in questions:
        assert len(question["cutoffs"]) == 3
        assert len(set(question["cutoffs"])) == 3
    question = questions[0]
    for cutoff in question["cutoffs"]:
        body = client.post("/api/analyses", json={
            "tickers": question["tickers"], "cutoff": cutoff,
            "question": question["question"], "question_id": question["id"],
        }).json()
        assert body["recorded_cutoff_kst"] == cutoff
    outside = client.post("/api/analyses", json={
        "tickers": question["tickers"], "cutoff": "2026-01-02 09:00",
        "question": question["question"], "question_id": question["id"],
    })
    assert outside.status_code >= 400


def test_T09b_demo_scenario_runs_with_network_blocked(tmp_path):
    with NetworkBlocker() as blocker:
        client = demo_client(tmp_path)
        assert client.get("/").status_code == 200
        question = client.get("/api/demo/questions").json()[0]
        for ticker in question["tickers"]:
            assert client.post("/api/companies", json={"ticker": ticker}).status_code == 200
        cutoff = question["cutoffs"][-1]
        answer = client.post("/api/analyses", json={
            "tickers": question["tickers"], "cutoff": cutoff,
            "question": question["question"], "question_id": question["id"],
        })
        assert answer.status_code == 200
        body = answer.json()
        assert body["status"] == "ok"
        assert any(claim["citations"] for claim in body["claims"])
        comparison = client.post("/api/comparisons", json={"tickers": question["tickers"], "cutoff": cutoff})
        assert comparison.status_code == 200
        assert comparison.json()["calcs"]
    assert blocker.attempts == []
