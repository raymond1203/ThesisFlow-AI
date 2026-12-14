"""Inspection I-03 1회차 지적의 회귀 시험. 판정 규칙(`tests/oracle/`)은 고치지 않고, 지적된 결함을 다시 내지 않는지 본다.

기준의 출처 (docs/srs.md)
- FR-04: "답을 주장 단위로 나누고, 사실 주장마다 그것을 뒷받침하는 공시 원문 구간을 인용으로 단다"
  → 한 글 블록의 인용이 다른 주장에 붙지 않는다 (I-03 Codex F-5)
- IF-02: "초당 10회 이하" → 여러 요청이 동시에 SEC를 불러도, 실제로 보낸 요청(가짜 SEC가 받은 시각)이 1초 안에 10개 이하 (I-03 Codex F-6).
  설계의 수단은 요청 사이 최소 간격 `MIN_INTERVAL`이라, 보낸 요청 사이 간격도 그보다 짧지 않은지 본다. 요청 기록의 시각은 실제로 보낸 시각이어야 한다 (2회차 Codex F-1)
- FR-04 T-04f: "인용을 누름 → 그 구간 본문과 문서 제목·공개 시각(KST)·원문 링크가 보임"
  → 재등록 뒤에도 이전 분석의 인용 구간이 열린다. 수집 범위(H-15) 밖이 된 문서는 검색에 나오지 않는다 (I-03 Claude F-6, Codex F-7)
- FR-09: "예시 기업(NVDA, AMD)과 미리 정한 질문으로 기준 시나리오를 끝까지 해 볼 수 있다"
  → 데모 모드에서 고정 질문의 글을 바꾸면 입력 오류이고 저장되지 않는다 (I-03 Claude F-7)
"""
from __future__ import annotations

import json
import threading
import time
from datetime import datetime

import httpx

from app.claims import split_claims, verify
from app.clock import SystemClock
from app.llm import Citation, TextBlock
from app.sec import MIN_INTERVAL, SecClient
from tests.support.fakes import (TEST_UA, FakeLLM, add_filing, block_text, company_payloads, demo_client,
                                 real_harness, sent_search_results)

SOURCE = "https://www.sec.gov/Archives/edgar/data/1234567/000123456726000020/tst-20260430.htm#p=0001234567-26-000020-p0001"
CUTOFF = "2026-06-01 09:00"
LATE = "2026-12-01 09:00"
Q1_10Q = "0001234567-26-000020"


def citation_counts(claims) -> dict[str, int]:
    return {c.text: len(c.citations) for c in claims}


def test_cited_block_after_a_marker_belongs_to_the_claim_it_writes(tmp_path):
    blocks = [TextBlock(text="[사실] A는 늘었다.", citations=[]),
              TextBlock(text="\n[사실] B는 줄었다.", citations=[Citation(cited_text="B fell.", source=SOURCE)])]
    assert citation_counts(split_claims(blocks)) == {"A는 늘었다.": 0, "B는 줄었다.": 1}


def test_cited_block_spanning_two_claims_is_attached_to_neither_and_counted(tmp_path):
    blocks = [TextBlock(text="[사실] A는 늘었다. [사실] B는 줄었다.",
                        citations=[Citation(cited_text="B fell.", source=SOURCE)])]
    claims = split_claims(blocks)
    assert citation_counts(claims) == {"A는 늘었다.": 0, "B는 줄었다.": 0}
    report = verify(claims, lambda _pid: None, "2026-12-01T00:00:00Z", [])
    assert report.removed_citations == 1
    assert all(c.status == "확인필요" for c in claims)


class OversleepingClock(SystemClock):
    """두 번째 대기만 0.5초 더 자는 실제 시계: 보낼 시각을 받은 뒤 늦게 보내는 요청을 만든다 (I-03 2회차 Codex F-1)."""

    def __init__(self) -> None:
        self.sleeps = 0
        self.lock = threading.Lock()

    def sleep(self, seconds: float) -> None:
        with self.lock:
            self.sleeps += 1
            extra = 0.5 if self.sleeps == 2 else 0.0
        super().sleep(seconds + extra)


def test_concurrent_sec_requests_stay_within_ten_per_second(tmp_path):
    received: list[float] = []
    received_lock = threading.Lock()

    def handler(request):
        with received_lock:
            received.append(time.time())
        return httpx.Response(200, json={})

    log = tmp_path / "sec-requests.jsonl"
    client = SecClient(TEST_UA, log, OversleepingClock(), transport=httpx.MockTransport(handler))

    def worker():
        for _ in range(6):
            client.get("https://data.sec.gov/submissions/CIK0001234567.json")

    threads = [threading.Thread(target=worker) for _ in range(4)]
    for t in threads:
        t.start()
    for t in threads:
        t.join()
    sent = sorted(received)
    assert len(sent) == 24
    assert max(sum(1 for t in sent if start <= t < start + 1.0) for start in sent) <= 10
    assert min(b - a for a, b in zip(sent, sent[1:])) >= MIN_INTERVAL - 0.01
    logged = sorted(datetime.fromisoformat(json.loads(line)["at"].replace("Z", "+00:00")).timestamp()
                    for line in log.read_text(encoding="utf-8").splitlines())
    assert all(abs(a - b) < 0.05 for a, b in zip(logged, sent))


def test_reregistration_keeps_passages_cited_by_an_earlier_analysis(tmp_path):
    def build(params):
        block = next(b for b in sent_search_results(params) if f"{Q1_10Q}-p" in b["source"].split("#p=", 1)[1])
        sentence = block_text(block).split(".")[0].strip()
        return [{"text": "[사실] "},
                {"text": "1분기 공시가 그렇게 적었다.", "citations": [{"cited_text": sentence, "source": block["source"]}]}]

    payload = company_payloads()
    h = real_harness(tmp_path, payload, llm=FakeLLM(answer_builder=build))
    assert h.register("TST").status_code == 200
    first = h.client.post("/api/analyses", json={"tickers": ["TST"], "cutoff": CUTOFF,
                                                 "question": "데이터센터 수요가 매출에 준 영향은?"}).json()
    assert first["claims"][0]["citations"], first

    add_filing(payload, accession="0001234567-26-000040", form="10-Q", filingDate="2026-11-20",
               reportDate="2026-10-31", acceptanceDateTime="2026-11-20T21:00:00.000Z",
               primaryDocument="tst-20261031.htm", html=payload["html"]["tst-20260731.htm"])
    h.sec.install(payload)
    assert h.register("TST").status_code == 200

    again = h.client.get(f"/api/analyses/{first['analysis_id']}")
    assert again.status_code == 200
    citation = again.json()["claims"][0]["citations"][0]
    assert citation["accession"] == Q1_10Q
    for item in ("title", "source_url", "available_at_kst"):
        assert citation[item]
    assert h.passage(citation["passage_id"])["text"]

    docs = h.client.get("/api/companies/1234567/documents").json()
    assert [d["status"] for d in docs if d["accession"] == Q1_10Q] != ["등록됨"]
    searched = h.client.get("/api/search", params={"q": "revenue data center demand", "tickers": "TST",
                                                   "cutoff": LATE}).json()
    assert all(p["accession"] != Q1_10Q for p in searched["passages"])


def test_demo_mode_rejects_changed_text_for_a_fixed_question(tmp_path):
    client = demo_client(tmp_path)
    fixed = client.get("/api/demo/questions").json()[0]
    body = {"question_id": fixed["id"], "tickers": fixed["tickers"], "cutoff": fixed["cutoffs"][0]}
    changed = client.post("/api/analyses", json={**body, "question": "AMD의 배당 정책은?"})
    assert changed.status_code == 400
    assert client.get("/api/analyses").json() == []
    same = client.post("/api/analyses", json={**body, "question": fixed["question"]})
    assert same.status_code == 200
    assert same.json()["question"] == fixed["question"]


def test_empty_cited_text_is_removed(tmp_path):
    """FR-04 T-04c "인용 문장이 그 구간 본문에 그대로 들어 있고": 빈 인용 문장은 무엇도 인용하지 않는다 (I-03 Claude F-3)."""
    blocks = [TextBlock(text="[사실] A는 늘었다.", citations=[Citation(cited_text=" \n", source=SOURCE)])]
    claims = split_claims(blocks)
    passage = {"text": "Revenue increased.", "available_at_utc": "2026-05-20T20:30:00Z"}
    report = verify(claims, lambda _pid: passage, "2026-12-01T00:00:00Z", [])
    assert report.removed_citations == 1
    assert claims[0].citations == [] and claims[0].status == "확인필요"


def test_citation_on_a_marker_only_block_is_counted_as_removed(tmp_path):
    """FR-04 검사기는 지운 인용을 센다(M1 결과의 "지운 인용 수"). 글 없이 표시·공백만 있는 블록의 인용도 말없이 사라지지 않는다 (I-03 2회차 Codex 참고)."""
    blocks = [TextBlock(text="[사실] ", citations=[Citation(cited_text="B fell.", source=SOURCE)]),
              TextBlock(text="B는 줄었다.", citations=[])]
    claims = split_claims(blocks)
    assert citation_counts(claims) == {"B는 줄었다.": 0}
    report = verify(claims, lambda _pid: None, "2026-12-01T00:00:00Z", [])
    assert report.removed_citations == 1


def test_citation_on_a_trailing_blank_block_is_counted_as_removed(tmp_path):
    """같은 규칙을 답 끝의 공백뿐인 블록에도 적용한다 (I-03 2회차 Claude F-3의 두 번째 사례)."""
    blocks = [TextBlock(text="[사실] 매출이 줄었다.", citations=[]),
              TextBlock(text=" ", citations=[Citation(cited_text="Revenue fell.", source=SOURCE)])]
    claims = split_claims(blocks)
    assert citation_counts(claims) == {"매출이 줄었다.": 0}
    report = verify(claims, lambda _pid: None, "2026-12-01T00:00:00Z", [])
    assert report.removed_citations == 1
