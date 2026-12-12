"""FR-03 분석 기준 시각 필터 — T-03a, T-03c, 그리고 Q-08의 초 단위 예.

기준의 출처 (docs/srs.md FR-03)
- 요구: "검색·인용·계산에는 availableAt ≤ cutoffAt인 자료만 쓴다. 경계 시각과 같은 자료는 포함, 그보다 늦은 자료는 뺀다.
  같은 기간의 같은 수치가 여러 제출에 있으면 기준 시각 이전 제출 가운데 가장 늦은 것을 쓴다.
  기준 시각은 분 단위 KST로 입력하고 그 분의 0초로 해석한다(예: 18:00 → 18:00:00 KST, 18:00:30 공개 자료는 제외)" (Q-08)
- T-03a: "기준 2026-06-30 18:00 KST → 18:00:00 KST에 공개된 자료는 결과에 있고 18:01 공개 자료와 그 뒤 정정본은 없음"
- T-03c: "같은 기간 수치가 기준 전·후 두 제출에 있음 → 기준 전 제출의 값이 쓰임"
  고정 자료: FY2024 매출(2024-02-01~2025-01-31)은 0001234567-25-000010(2025-02-21 21:00Z 접수)에 800,000,000,
  0001234567-26-000010(2026-02-20 21:00Z 접수)에 810,000,000 (tests/oracle/fixtures/testco/companyfacts.json)
"""
from __future__ import annotations

from tests.oracle.judge import calc_input_violations
from tests.support.fakes import add_filing, company_payloads, html_doc, real_harness, set_filing

Q1 = "0001234567-26-000020"   # 첫 문단: "First quarter revenue grew ..."
Q2 = "0001234567-26-000030"   # 첫 문단: "Second quarter revenue reached a record ..."
Q1_AMEND = "0001234567-26-000040"


def boundary_payload(q2_acceptance: str) -> dict:
    payload = company_payloads()
    set_filing(payload, Q1, acceptanceDateTime="2026-06-30T09:00:00.000Z")   # 18:00:00 KST
    set_filing(payload, Q2, acceptanceDateTime=q2_acceptance)
    add_filing(payload, accession=Q1_AMEND, form="10-Q/A", filingDate="2026-07-10", reportDate="2026-04-30",
               acceptanceDateTime="2026-07-10T20:00:00.000Z", primaryDocument="tst-20260430a.htm",
               html=html_doc("TestCo 10-Q/A", "Item 2. Management's Discussion and Analysis",
                             ["Amended quarter revenue discussion for the first quarter."]))
    return payload


def searched(h, q: str, cutoff: str) -> set[str]:
    response = h.client.get("/api/search", params={"q": q, "tickers": "TST", "cutoff": cutoff})
    assert response.status_code == 200
    return {p["accession"] for p in response.json()["passages"]}


def test_T03a_boundary_minute_included_next_minute_and_amendment_excluded(tmp_path):
    h = real_harness(tmp_path, boundary_payload("2026-06-30T09:01:00.000Z"))   # 18:01 KST
    assert h.register("TST").status_code == 200
    found = searched(h, "quarter", "2026-06-30 18:00")
    assert Q1 in found
    assert Q2 not in found
    assert Q1_AMEND not in found


def test_Q08_seconds_after_the_minute_are_excluded(tmp_path):
    h = real_harness(tmp_path, boundary_payload("2026-06-30T09:00:30.000Z"))   # 18:00:30 KST
    assert h.register("TST").status_code == 200
    found = searched(h, "quarter", "2026-06-30 18:00")
    assert Q1 in found
    assert Q2 not in found


def fy2024_revenue(comparison: dict) -> list[dict]:
    return [c for c in comparison["calcs"]
            if c["company"] == "TST" and c["metric"] == "매출" and c["formula"] == "XBRL 값"
            and c["inputs"] and c["inputs"][0]["end"] == "2025-01-31" and c["inputs"][0]["start"] == "2024-02-01"]


def test_T03c_same_period_value_uses_latest_filing_before_cutoff(tmp_path):
    h = real_harness(tmp_path, company_payloads())
    assert h.register("TST").status_code == 200

    before = h.client.post("/api/comparisons", json={"tickers": ["TST"], "cutoff": "2025-12-01 09:00"}).json()
    records = fy2024_revenue(before)
    assert records and all(r["result"] == 800000000 for r in records)
    assert calc_input_violations(before) == []

    after = h.client.post("/api/comparisons", json={"tickers": ["TST"], "cutoff": "2026-03-01 09:00"}).json()
    records = fy2024_revenue(after)
    assert records and all(r["result"] == 810000000 for r in records)
    assert calc_input_violations(after) == []
