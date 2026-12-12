"""FR-05 수치 비교, IF-04 계산 모듈 — T-05a, T-05b, T-05c, T-05d.

기준의 출처 (docs/srs.md FR-05, IF-04, 설계 6절)
- 요구: "같은 단위·같은 기간끼리만 비교한다. 단위가 다르거나 값이 없거나 0으로 나누게 되면 계산하지 않고 사유와 함께 '보류'.
  기업 간 비교는 SEC frame 기준이고 frame이 없으면 보류. 한 기업의 기간 추이는 회계 기간(fy, fp) 기준" (Q-09)
- T-05a: "고정 스냅샷에서 지정한 기업·기간의 매출 → SEC XBRL 원래 값과 같음 (기준: 스냅샷의 val)"
  고정 자료: TST FY2025 매출(2025-02-01~2026-01-31) val = 1,000,000,000 (tests/oracle/fixtures/testco/companyfacts.json)
- T-05b: "증가율 = (이번 − 이전) ÷ |이전| → 계산값과 손으로 계산한 기대값을 각각 소수 넷째 자리에서 반올림한 결과가 같음
  (예: 0.12344 → 0.1234). 화면 표시는 소수 첫째 자리 %" (Q-18)
- T-05c: "이전 값 0, 단위 불일치, 값 없음(접수 시각을 찾지 못한 값 포함), 기간 불일치, 기업 간 비교에서 frame 없음 각각 →
  결과 없이 '보류'와 사유". 설계 6절: 접수 시각을 찾지 못한 값의 사유는 "접수 시각 미확인"
- T-05d: "저장된 계산 기록으로 다시 계산한 결과가 저장된 결과와 같음" (판정 규칙: judge.recompute)
"""
from __future__ import annotations

import math

import pytest

from app.calc import Value, cross_value, growth, ratio
from tests.oracle.judge import GROWTH_FORMULA, RATIO_FORMULA, recompute
from tests.support.fakes import company_payloads, real_harness

AVAILABLE = "2026-02-20T21:00:00Z"


def v(val, *, unit="USD", start="2025-02-01", end="2026-01-31", frame="CY2025", available_at=AVAILABLE,
      tag="Revenues", accn="0001234567-26-000010", fy=2025, fp="FY") -> Value:
    return Value(tag=tag, val=val, unit=unit, start=start, end=end, accn=accn, fy=fy, fp=fp,
                 frame=frame, available_at=available_at)


PREV = dict(start="2024-02-01", end="2025-01-31", frame="CY2024", fy=2024, accn="0001234567-25-000010",
            available_at="2025-02-21T21:00:00Z")


def held(record) -> bool:
    return record.status == "보류" and record.result is None and bool(record.reason)


@pytest.mark.parametrize("cur, prev, expected", [
    (1_000_000_000, 800_000_000, 0.25),
    (112_344, 100_000, 0.12344),
    (90, -100, 1.9),
    (80, 100, -0.2),
])
def test_T05b_growth_rounded_to_four_places(cur, prev, expected):
    record = growth(v(cur), v(prev, **PREV))
    assert record.status == "계산됨"
    assert record.formula == GROWTH_FORMULA
    assert round(record.result, 4) == round(expected, 4)
    assert record.display == f"{expected * 100:.1f}%"


def test_T05b_display_example_from_spec():
    record = growth(v(112_344), v(100_000, **PREV))
    assert record.display == "12.3%"


def test_T05c_previous_value_zero():
    assert held(growth(v(100), v(0, **PREV)))


def test_T05c_zero_denominator():
    assert held(ratio(v(10, tag="OperatingIncomeLoss"), v(0)))


def test_T05c_unit_mismatch():
    assert held(growth(v(100), v(80, unit="shares", **PREV)))
    assert held(ratio(v(10, tag="OperatingIncomeLoss"), v(100, unit="shares")))


def test_T05c_missing_value():
    assert held(growth(v(100), None))
    assert held(growth(None, v(80, **PREV)))
    assert held(ratio(None, v(100)))


def test_T05c_missing_acceptance_time():
    record = growth(v(100, available_at=None), v(80, **PREV))
    assert held(record)
    assert "접수 시각" in record.reason


def test_T05c_period_mismatch():
    quarter = dict(start="2025-11-01", end="2026-01-31", frame="CY2025Q4", fp="Q4")
    assert held(growth(v(100, **quarter), v(80, **PREV)))
    assert held(ratio(v(10, tag="OperatingIncomeLoss"), v(100, **PREV)))


def test_T05c_cross_company_without_frame():
    assert held(cross_value(v(100, frame=None)))
    assert cross_value(v(100)).status == "계산됨"


def test_T05c_ratio_ok():
    record = ratio(v(150_000_000, tag="OperatingIncomeLoss"), v(1_000_000_000))
    assert record.status == "계산됨"
    assert record.formula == RATIO_FORMULA
    assert math.isclose(record.result, 0.15)


def test_T05a_value_equals_xbrl_val(tmp_path):
    h = real_harness(tmp_path, company_payloads())
    assert h.register("TST").status_code == 200
    body = h.client.post("/api/comparisons", json={"tickers": ["TST"], "cutoff": "2026-12-01 09:00"}).json()
    records = [c for c in body["calcs"] if c["company"] == "TST" and c["metric"] == "매출" and c["formula"] == "XBRL 값"
               and c["inputs"][0]["start"] == "2025-02-01" and c["inputs"][0]["end"] == "2026-01-31"]
    assert records
    assert all(r["result"] == 1_000_000_000 for r in records)
    assert all(r["inputs"][0]["accn"] == "0001234567-26-000010" and r["inputs"][0]["tag"] for r in records)


def test_T05c_value_without_acceptance_time_is_not_used(tmp_path):
    h = real_harness(tmp_path, company_payloads())
    assert h.register("TST").status_code == 200
    body = h.client.post("/api/comparisons", json={"tickers": ["TST"], "cutoff": "2026-12-01 09:00"}).json()
    for calc in body["calcs"]:
        for item in calc["inputs"]:
            assert item["accn"] != "0009999999-26-000001"


def test_T05d_stored_records_recompute_to_stored_results(tmp_path):
    h = real_harness(tmp_path, company_payloads())
    assert h.register("TST").status_code == 200
    body = h.client.post("/api/comparisons", json={"tickers": ["TST"], "cutoff": "2026-12-01 09:00"}).json()
    assert body["calcs"]
    kinds = {c["formula"] for c in body["calcs"] if c["status"] == "계산됨"}
    assert {"XBRL 값", GROWTH_FORMULA, RATIO_FORMULA} <= kinds
    for calc in body["calcs"]:
        stored = h.client.get(f"/api/calcs/{calc['calc_id']}").json()
        assert stored["result"] == calc["result"]
        again = recompute(stored)
        if stored["status"] == "계산됨":
            assert math.isclose(again, stored["result"], rel_tol=1e-12)
            for item in stored["inputs"]:
                assert item["accn"] and item["tag"]
        else:
            assert stored["result"] is None and stored["reason"]
