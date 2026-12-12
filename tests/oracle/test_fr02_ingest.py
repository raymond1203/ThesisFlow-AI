"""FR-02 공시 등록, FR-10 전 종목, IF-02 공시 연계 — T-02a, T-02b, T-02d, T-10b, IF-02 요청 간격.

기준의 출처 (docs/srs.md)
- FR-02 요구: 메타데이터 8항목 = 문서 ID(accessionNumber), CIK, 티커, 양식, 보고 기간(reportDate), 이용 가능 시각,
  원문 링크, 본문 구간 1개 이상 (Q-15). M1 본문 구간은 최신 10-K 1건과 최신 10-Q 2건 (H-15).
  다시 요청은 1초·2초·4초 뒤 최대 3번.
- T-02a: "저장된 메타데이터 8항목이 모두 비어 있지 않고 availableAt이 SEC acceptanceDateTime과 같음"
- T-02b: "등록 실패 조건 (1)(2)(3) 각각 → 상태가 '등록 실패', 사유에 해당 조건이 적혀 있고, 검색 결과에 나오지 않음"
- T-02d: "티커 목록·submissions·companyfacts에 403, 429, 503, 시간 초과를 각각 주입 → 같은 요청이 4번 나가고,
  'SEC 접근 실패'와 사유가 보이고, '찾을 수 없음'은 보이지 않고, 기업이 등록되지 않음.
  원문 요청 하나에 주입 → 4번 나간 뒤 그 문서만 '등록 실패'(사유: 받기 실패), 다른 문서는 등록됨" (D-40)
- T-10b: "목록에 없는 티커 → '찾을 수 없음', 등록되지 않음"
- IF-02: "요청 기록(설계 6절 data/logs/sec-requests.jsonl)의 간격이 초당 10회 이하"
"""
from __future__ import annotations

import json

import pytest

from tests.oracle.judge import parse_utc
from tests.support.fakes import (
    TICKERS_URL, archive_url, clone_company, company_payloads, companyfacts_url, real_harness,
    set_filing, submissions_url,
)

META_ITEMS = ["accession", "cik", "ticker", "form", "report_date", "available_at_utc", "source_url"]
FAILURES = [403, 429, 503, "timeout"]


def reason_shown(failure, text: str) -> bool:
    return ("시간 초과" in text) if failure == "timeout" else (str(failure) in text)


def documents(h, cik: int) -> list[dict]:
    return h.client.get(f"/api/companies/{cik}/documents").json()


def search_accessions(h, q: str, ticker: str = "TST") -> set[str]:
    body = h.client.get("/api/search", params={"q": q, "tickers": ticker, "cutoff": "2026-12-01 09:00"}).json()
    return {p["accession"] for p in body["passages"]}


def test_T02a_metadata_items_and_available_at(tmp_path):
    payload = company_payloads()
    h = real_harness(tmp_path, payload)
    assert h.register("TST").status_code == 200
    docs = documents(h, payload["meta"]["cik"])
    expected = {d["accession"]: d for d in payload["meta"]["documents"]}
    assert {d["accession"] for d in docs} == set(expected)
    for doc in docs:
        assert doc["status"] == "등록됨"
        for item in META_ITEMS:
            assert doc[item] not in (None, ""), item
        assert doc["passage_count"] >= 1
        assert parse_utc(doc["available_at_utc"]) == parse_utc(expected[doc["accession"]]["acceptanceDateTime"])


def test_T02b_1_download_failure(tmp_path):
    payload = company_payloads()
    h = real_harness(tmp_path, payload)
    bad = payload["meta"]["documents"][0]
    h.sec.failures[archive_url(payload["meta"]["cik"], bad["accession"], bad["primary"])] = 503
    assert h.register("TST").status_code == 200
    doc = {d["accession"]: d for d in documents(h, payload["meta"]["cik"])}[bad["accession"]]
    assert doc["status"] == "등록 실패"
    assert "받기 실패" in doc["fail_reason"]
    assert bad["accession"] not in search_accessions(h, "revenue")


def test_T02b_2_no_passages(tmp_path):
    payload = company_payloads()
    bad = payload["meta"]["documents"][1]
    payload["html"][bad["primary"]] = "<html><head><title>x</title></head><body>   </body></html>"
    h = real_harness(tmp_path, payload)
    assert h.register("TST").status_code == 200
    doc = {d["accession"]: d for d in documents(h, payload["meta"]["cik"])}[bad["accession"]]
    assert doc["status"] == "등록 실패"
    assert "구간" in doc["fail_reason"]
    assert bad["accession"] not in search_accessions(h, "revenue")


def test_T02b_3_empty_metadata_item(tmp_path):
    payload = company_payloads()
    bad = payload["meta"]["documents"][0]
    set_filing(payload, bad["accession"], reportDate="")
    h = real_harness(tmp_path, payload)
    assert h.register("TST").status_code == 200
    doc = {d["accession"]: d for d in documents(h, payload["meta"]["cik"])}[bad["accession"]]
    assert doc["status"] == "등록 실패"
    assert "메타데이터" in doc["fail_reason"]
    assert bad["accession"] not in search_accessions(h, "second quarter record")


@pytest.mark.parametrize("target", ["tickers", "submissions", "companyfacts"])
@pytest.mark.parametrize("failure", FAILURES)
def test_T02d_sec_access_failure(tmp_path, target, failure):
    payload = company_payloads()
    cik = payload["meta"]["cik"]
    url = {"tickers": TICKERS_URL, "submissions": submissions_url(cik), "companyfacts": companyfacts_url(cik)}[target]
    h = real_harness(tmp_path, payload)
    h.sec.failures[url] = failure
    response = h.register("TST")
    assert response.status_code >= 400
    assert h.sec.count(url) == 4
    assert "SEC 접근 실패" in response.text
    assert reason_shown(failure, response.text)
    assert "찾을 수 없음" not in response.text
    assert h.client.get("/api/companies").json() == []
    assert [s for s in h.clock.sleeps if s >= 1] == [1, 2, 4]


@pytest.mark.parametrize("failure", FAILURES)
def test_T02d_document_failure_only_that_document(tmp_path, failure):
    payload = company_payloads()
    cik = payload["meta"]["cik"]
    bad = payload["meta"]["documents"][2]
    url = archive_url(cik, bad["accession"], bad["primary"])
    h = real_harness(tmp_path, payload)
    h.sec.failures[url] = failure
    assert h.register("TST").status_code == 200
    assert h.sec.count(url) == 4
    docs = {d["accession"]: d for d in documents(h, cik)}
    assert docs[bad["accession"]]["status"] == "등록 실패"
    assert "받기 실패" in docs[bad["accession"]]["fail_reason"]
    others = [d for acc, d in docs.items() if acc != bad["accession"]]
    assert len(others) == 2
    assert all(d["status"] == "등록됨" for d in others)


def test_T10b_unknown_ticker(tmp_path):
    h = real_harness(tmp_path, company_payloads())
    response = h.register("NOPE")
    assert response.status_code >= 400
    assert "찾을 수 없음" in response.text
    assert "SEC 접근 실패" not in response.text
    assert h.client.get("/api/companies").json() == []


def test_IF02_request_rate_at_most_10_per_second(tmp_path):
    base = company_payloads()
    companies = [base] + [clone_company(base, cik=7654320 + i, ticker=f"TS{i}", name=f"Test {i}") for i in range(3)]
    h = real_harness(tmp_path, *companies)
    for p in companies:
        assert h.register(p["meta"]["ticker"]).status_code == 200
    log = h.data_dir / "logs" / "sec-requests.jsonl"
    times = sorted(parse_utc(json.loads(line)["at"]).timestamp() for line in log.read_text(encoding="utf-8").splitlines())
    assert len(times) >= 20
    for i, start in enumerate(times):
        in_window = [t for t in times[i:] if t - start < 1.0]
        assert len(in_window) <= 10


def test_IF02_user_agent_is_the_setting(tmp_path):
    h = real_harness(tmp_path, company_payloads(), ua="Example Research Lab research-desk@example.com")
    assert h.register("TST").status_code == 200
    assert h.sec.user_agents
    assert set(h.sec.user_agents) == {"Example Research Lab research-desk@example.com"}
