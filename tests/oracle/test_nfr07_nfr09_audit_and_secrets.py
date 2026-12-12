"""NFR-07 재현성(모델 이름) T-N07, NFR-09 Key·개인정보 비노출(실행 로그·화면).

기준의 출처 (docs/srs.md 3절, 설계 6절·7.2절)
- T-N07: "분석 요청마다 실제로 답한 모델 이름(데모는 녹화 때 모델 이름)이 저장되어 있음".
  설계 7.2: 저장하는 모델 이름은 실제로 답한 response.model
- NFR-09: "실행 로그에 Key 문자열 0건". 설계 6절: Key 값과 SEC_USER_AGENT 값은 어느 기록에도 쓰지 않는다
"""
from __future__ import annotations

import json
from pathlib import Path

from tests.support.fakes import FakeLLM, TEST_KEY, TEST_UA, company_payloads, demo_client, real_harness

ROOT = Path(__file__).resolve().parents[2]


def test_TN07_real_mode_stores_the_model_that_answered(tmp_path):
    llm = FakeLLM(model="claude-answering-model-for-test")
    h = real_harness(tmp_path, company_payloads(), llm=llm)
    assert h.register("TST").status_code == 200
    body = h.client.post("/api/analyses", json={"tickers": ["TST"], "cutoff": "2026-12-01 09:00",
                                                "question": "데이터센터 수요가 매출에 준 영향은?"}).json()
    stored = h.client.get(f"/api/analyses/{body['analysis_id']}").json()
    assert stored["model"] == "claude-answering-model-for-test"


def test_TN07_demo_mode_stores_the_recorded_model(tmp_path):
    client = demo_client(tmp_path)
    question = client.get("/api/demo/questions").json()[0]
    cutoff = question["cutoffs"][0]
    body = client.post("/api/analyses", json={"tickers": question["tickers"], "cutoff": cutoff,
                                              "question": question["question"], "question_id": question["id"]}).json()
    stored = client.get(f"/api/analyses/{body['analysis_id']}").json()
    recordings = [json.loads(p.read_text(encoding="utf-8")) for p in (ROOT / "demo" / "recordings").glob("*.json")]
    recorded = next(r for r in recordings if r["question_id"] == question["id"] and r["cutoff_kst"] == cutoff)
    assert stored["model"] == recorded["model"]
    assert stored["model"]


def test_NFR09_key_and_user_agent_never_logged_or_shown(tmp_path):
    llm = FakeLLM(failures={"answer": ["timeout", "timeout"]})
    h = real_harness(tmp_path, company_payloads(), llm=llm, key=TEST_KEY, ua=TEST_UA)
    assert h.register("TST").status_code == 200
    h.register("NOPE")
    h.client.post("/api/analyses", json={"tickers": ["TST"], "cutoff": "2026-12-01 09:00", "question": "매출은?"})
    pages = [h.client.get("/").text, h.client.get("/api/status").text]
    logs = list((tmp_path / "logs").glob("*"))
    assert logs
    texts = pages + [p.read_text(encoding="utf-8", errors="replace") for p in logs]
    for text in texts:
        assert TEST_KEY not in text
        assert TEST_UA not in text
