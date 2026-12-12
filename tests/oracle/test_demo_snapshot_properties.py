"""데모 스냅샷 전체 표본 — T-03b(데모 부분), T-04a~T-04d, T-09d, T-05a(스냅샷 값), T-N07(데모).

기준의 출처 (docs/srs.md)
- T-03b: "표본(데모 고정 질문 전부 × 데모 기준 시각 3개)의 모든 실행에서 → 답·계산에 쓰인 모든 자료의 availableAt ≤ cutoffAt.
  데모 기준 시각 3개 = 그 질문이 다루는 기업(둘이면 최신 10-Q가 더 늦게 접수된 기업)의 최신 10-Q 접수 시각을 분 단위로 올린 시각의
  1분 전(그 10-Q가 빠짐), 그 올린 시각(그 10-Q가 들어감), 녹화를 시작한 시각(분 단위로 내림)" (D-40)
- T-04a~T-04d: judge.answer_violations
- T-09d: "재생된 답의 녹화 기준 시각이 고른 값과 같음"
- T-05a: "스냅샷에서 지정한 기업·기간의 매출 → SEC XBRL 원래 값과 같음 (기준: 스냅샷의 val)"
기준값은 저장소의 demo/ 스냅샷(SEC 응답에서 옮긴 값)과 녹화 파일에서 읽는다.
"""
from __future__ import annotations

import json
import math
from datetime import timedelta
from pathlib import Path

import pytest

from tests.oracle.judge import answer_violations, calc_input_violations, parse_utc, to_kst_minute
from tests.support.fakes import demo_client

ROOT = Path(__file__).resolve().parents[2]
DEMO = ROOT / "demo"


def load(path: Path):
    return json.loads(path.read_text(encoding="utf-8"))


def questions() -> list[dict]:
    return load(DEMO / "questions.json")


def recordings() -> list[dict]:
    return [load(p) for p in sorted((DEMO / "recordings").glob("*.json"))]


def snapshot(ticker: str) -> dict:
    return load(DEMO / "sec" / f"{ticker}.json")


def ceil_minute(moment):
    floor = moment.replace(second=0, microsecond=0)
    return floor if floor == moment else floor + timedelta(minutes=1)


def floor_minute(moment):
    return moment.replace(second=0, microsecond=0)


def expected_cutoffs(question: dict, recording_started_utc: str) -> list[str]:
    latest = max(
        parse_utc(f["acceptanceDateTime"])
        for ticker in question["tickers"]
        for f in snapshot(ticker)["filings"] if f["form"] == "10-Q"
    )
    up = ceil_minute(latest)
    return [to_kst_minute(up - timedelta(minutes=1)), to_kst_minute(up),
            to_kst_minute(floor_minute(parse_utc(recording_started_utc)))]


def test_demo_has_three_questions_and_nine_recordings():
    qs = questions()
    assert len(qs) == 3
    recs = recordings()
    assert sorted((r["question_id"], r["cutoff_kst"]) for r in recs) == sorted(
        (q["id"], c) for q in qs for c in q["cutoffs"])


@pytest.mark.parametrize("index", [0, 1, 2])
def test_T03b_demo_cutoffs_follow_the_rule(index):
    question = questions()[index]
    recs = [r for r in recordings() if r["question_id"] == question["id"]]
    started = {r["recording_started_at_utc"] for r in recs}
    assert len(started) == 1
    assert question["cutoffs"] == expected_cutoffs(question, started.pop())


def run_all(tmp_path):
    client = demo_client(tmp_path)
    for q in client.get("/api/demo/questions").json():
        for cutoff in q["cutoffs"]:
            response = client.post("/api/analyses", json={"tickers": q["tickers"], "cutoff": cutoff,
                                                           "question": q["question"], "question_id": q["id"]})
            yield client, q, cutoff, response


def test_T03b_T04abcd_T09d_every_demo_run(tmp_path):
    runs = 0
    for client, q, cutoff, response in run_all(tmp_path):
        runs += 1
        assert response.status_code == 200, response.text
        analysis = response.json()
        assert analysis["status"] == "ok"
        assert analysis["recorded_cutoff_kst"] == cutoff
        assert analysis["claims"]

        def lookup(pid):
            r = client.get(f"/api/passages/{pid}")
            return r.json() if r.status_code == 200 else None

        assert answer_violations(analysis, lookup) == []
        assert calc_input_violations(analysis) == []
    assert runs == 9


def test_T03b_latest_10q_excluded_one_minute_before_and_included_at_rounded_time(tmp_path):
    client = demo_client(tmp_path)
    for q in client.get("/api/demo/questions").json():
        counts = []
        for cutoff in q["cutoffs"][:2]:
            body = client.post("/api/analyses", json={"tickers": q["tickers"], "cutoff": cutoff,
                                                      "question": q["question"], "question_id": q["id"]}).json()
            counts.append(body["documents_searched"])
        assert counts[1] == counts[0] + 1


@pytest.mark.parametrize("ticker", ["NVDA", "AMD"])
def test_T05a_demo_values_equal_snapshot_xbrl_val(tmp_path, ticker):
    raw = snapshot(ticker)["facts"]
    index = {}
    for taxonomy in raw.values():
        for tag, concept in taxonomy.items():
            for unit, items in concept["units"].items():
                for item in items:
                    index[(tag, unit, item.get("start"), item["end"], item["accn"])] = item["val"]
    client = demo_client(tmp_path)
    cutoff = questions()[0]["cutoffs"][-1]
    body = client.post("/api/comparisons", json={"tickers": [ticker], "cutoff": cutoff}).json()
    values = [c for c in body["calcs"] if c["formula"] == "XBRL 값" and c["status"] == "계산됨"]
    assert any(c["metric"] == "매출" for c in values)
    for record in values:
        item = record["inputs"][0]
        key = (item["tag"], item["unit"], item["start"], item["end"], item["accn"])
        assert key in index
        assert math.isclose(record["result"], index[key])
