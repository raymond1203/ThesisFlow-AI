"""NFR-01 응답성 — 검색 쪽 (SRS v1.1, M2). 답 생성 쪽은 실제 모드 시험 test_real_chat.py.

기준의 출처 (docs/srs.md NFR-01)
- "검색: Claude 없이 `/api/search`를 데모 고정 질문의 검색어로 20회 → PASS if 20회 모두 3초 이하"
- 고정 질문의 검색어·종목·기준 시각은 데모 고정 질문 파일 `demo/questions.json`의 것을 쓴다(기준 시각은 질문마다 가장 늦은 것).
"""
from __future__ import annotations

import json
import time
from pathlib import Path

from tests.support.fakes import demo_client

QUESTIONS = Path(__file__).resolve().parents[2] / "demo" / "questions.json"
RUNS = 20
LIMIT_SECONDS = 3.0


def test_NFR01_search_twenty_times_each_within_three_seconds(tmp_path):
    client = demo_client(tmp_path)
    questions = json.loads(QUESTIONS.read_text(encoding="utf-8"))
    assert len(questions) == 3
    elapsed = []
    for i in range(RUNS):
        q = questions[i % len(questions)]
        started = time.perf_counter()
        r = client.get("/api/search", params={"q": q["keywords"], "tickers": ",".join(q["tickers"]),
                                              "cutoff": max(q["cutoffs"])})
        elapsed.append(time.perf_counter() - started)
        assert r.status_code == 200, r.text
        assert r.json()["passages"], q["id"]
    print(f"NFR-01 검색 {RUNS}회: 가장 긴 {max(elapsed):.3f}초, 평균 {sum(elapsed) / RUNS:.3f}초")
    assert all(t <= LIMIT_SECONDS for t in elapsed), elapsed
