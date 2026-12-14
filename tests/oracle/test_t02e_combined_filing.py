"""FR-02 T-02e 합본 제출 (D-51 (3), SRS v1.1).

기준의 출처 (docs/srs.md FR-02 T-02e)
- "같은 문서 ID(`accessionNumber`)가 두 기업의 제출 목록에 함께 있는 합본 제출 → 두 기업을 차례로 등록 → PASS if 두 등록이
  모두 성공하고, 두 기업의 문서 목록에 각각 그 문서 ID가 있고, 각 기업으로 검색한 구간이 그 기업 CIK의 문서를 가리킴"
- 구간이 가리키는 문서의 기업은 검색 결과와 구간 조회(`/api/passages/{id}`)가 주는 종목으로 본다(설계 6절 API).
"""
from __future__ import annotations

import json

from tests.support.fakes import clone_company, company_payloads, real_harness

SHARED = "0001234567-26-000010"          # TST의 10-K. 자회사 TSB의 제출 목록에도 같은 문서 ID로 실린 합본 제출
LATE = "2026-12-01 09:00"
TST_CIK, TSB_CIK = 1234567, 7654321


def combined_payloads() -> tuple[dict, dict]:
    parent = company_payloads()
    child = clone_company(parent, cik=TSB_CIK, ticker="TSB", name="TestSub Inc.")
    child = json.loads(json.dumps(child).replace(f"{TSB_CIK:010d}-26-000010", SHARED))
    return parent, child


def shared_passages(h, ticker: str) -> list[dict]:
    body = h.client.get("/api/search", params={"q": "revenue", "tickers": ticker, "cutoff": LATE}).json()
    return [p for p in body["passages"] if p["accession"] == SHARED]


def test_T02e_combined_filing_registers_for_both_companies(tmp_path):
    parent, child = combined_payloads()
    assert SHARED in child["submissions"]["filings"]["recent"]["accessionNumber"]   # 전제: 정말 합본 제출
    h = real_harness(tmp_path, parent, child)

    assert h.register("TST").status_code == 200
    assert h.register("TSB").status_code == 200

    for cik in (TST_CIK, TSB_CIK):
        docs = h.client.get(f"/api/companies/{cik}/documents").json()
        assert SHARED in [d["accession"] for d in docs], cik

    found = {}
    for ticker in ("TST", "TSB"):
        passages = shared_passages(h, ticker)
        assert passages, ticker
        for p in passages:
            assert p["ticker"] == ticker
            assert h.passage(p["passage_id"])["ticker"] == ticker
        found[ticker] = {p["passage_id"] for p in passages}
    assert not found["TST"] & found["TSB"]
