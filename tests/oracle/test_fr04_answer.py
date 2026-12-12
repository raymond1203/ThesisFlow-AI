"""FR-04 출처가 연결된 답 — T-04a~T-04d(성질), T-04e, T-04f(서버 쪽), SRS 1.4 주장 정의.

기준의 출처 (docs/srs.md FR-04, 1.4)
- 요구: "화면에 내기 전에 검사해, 원문 구간에 그대로 없거나 기준 시각 뒤 문서를 가리키는 인용은 지우고, 인용이 남지 않은
  사실 주장은 '확인 필요'로 둔다. 계산 기록·입력값과 맞지 않는 수치는 '(수치 확인 필요)'로 바꾸고 그 주장을 '확인 필요'로 둔다.
  유형 표시가 없는 주장(1.4)은 사실 주장으로 보고 '확인 필요'로 둔다."
- 1.4: "주장 = 유형 표시 하나부터 다음 유형 표시 앞까지의 글. 첫 표시 앞의 글은 유형 표시가 없는 주장이다(공백뿐이면 주장이 아님)"
- T-04a~T-04d: tests/oracle/judge.py answer_violations (Q-14, Q-16)
- T-04e: "기준 시각 이전 구간이 하나도 검색되지 않는 질문 → 주장이 0개이고, '근거를 찾지 못함'과 검색한 문서 수·기준 시각이 보이고,
  답 생성 호출이 0번"
- T-04f: "인용을 누름 → 그 구간 본문과 문서 제목·공개 시각(KST)·원문 링크가 보임" (여기서는 서버가 주는 값, 화면은 test_screen.py)
- 설계 4절 2번: search_result의 source = 원문 링크 + "#p=<passageId>"
"""
from __future__ import annotations

from tests.oracle.judge import answer_violations, parse_utc, to_kst_minute
from tests.support.fakes import FakeLLM, block_text, company_payloads, real_harness, sent_search_results

CUTOFF = "2026-06-01 09:00"          # 10-K(2026-02-20)와 1분기 10-Q(2026-05-20)는 들어가고 2분기 10-Q(2026-08-26)는 빠짐
LATE = "2026-12-01 09:00"
QUESTION = "데이터센터 수요가 매출에 준 영향은?"


def ask(h, cutoff=CUTOFF, question=QUESTION):
    return h.client.post("/api/analyses", json={"tickers": ["TST"], "cutoff": cutoff, "question": question})


def late_passage(h) -> dict:
    body = h.client.get("/api/search", params={"q": "second quarter record", "tickers": "TST", "cutoff": LATE}).json()
    passage = next(p for p in body["passages"] if p["accession"] == "0001234567-26-000030")
    return h.passage(passage["passage_id"])


def claim_with(analysis: dict, fragment: str) -> dict:
    return next(c for c in analysis["claims"] if fragment in c["text"])


def test_T04abcd_verifier_fixes_bad_citations_numbers_and_untyped_text(tmp_path):
    late = {}

    def build(params):
        first = sent_search_results(params)[0]
        sentence = block_text(first).split(".")[0].strip()
        spaced = sentence.replace(" ", "\n\t  ", 2)
        late_sentence = late["text"].split(".")[0].strip()
        return [
            {"text": "Overview without a type marker. "},
            {"text": "[사실] "},
            {"text": "Revenue grew.", "citations": [{"cited_text": spaced, "source": first["source"]}]},
            {"text": "\n[사실] "},
            {"text": "Widgets doubled.", "citations": [{"cited_text": "This sentence is not in any filing.",
                                                        "source": first["source"]}]},
            {"text": "\n[사실] Revenue was $9.9 billion in fiscal 2025."},
            {"text": "\n[사실] Revenue was $1.0 billion in fiscal 2025."},
            {"text": "\n[사실] "},
            {"text": "A later filing says so.", "citations": [{"cited_text": late_sentence,
                                                               "source": f"{late['source_url']}#p={late['passage_id']}"}]},
            {"text": "\n[해석] Demand may continue."},
            {"text": "\n[가정] Supply constraints ease."},
        ]

    h = real_harness(tmp_path, company_payloads(), llm=FakeLLM(answer_builder=build))
    assert h.register("TST").status_code == 200
    late.update(late_passage(h))

    response = ask(h)
    assert response.status_code == 200
    analysis = response.json()
    assert analysis["status"] == "ok"
    assert answer_violations(analysis, h.passage) == []

    kinds = [c["kind"] for c in analysis["claims"]]
    assert kinds == ["사실", "사실", "사실", "사실", "사실", "사실", "해석", "가정"]

    untyped = claim_with(analysis, "Overview without a type marker")
    assert untyped["status"] == "확인필요"

    kept = claim_with(analysis, "Revenue grew.")
    assert len(kept["citations"]) == 1
    assert kept["status"] == "근거있음"

    invented = claim_with(analysis, "Widgets doubled.")
    assert invented["citations"] == []
    assert invented["status"] == "확인필요"

    bad_number = claim_with(analysis, "in fiscal 2025")
    assert "$9.9 billion" not in " ".join(c["text"] for c in analysis["claims"])
    assert "(수치 확인 필요)" in bad_number["text"]
    assert bad_number["status"] == "확인필요"

    assert "$1.0 billion" in " ".join(c["text"] for c in analysis["claims"])

    after_cutoff = claim_with(analysis, "A later filing says so.")
    assert after_cutoff["citations"] == []
    assert after_cutoff["status"] == "확인필요"


def test_SRS14_whitespace_before_first_marker_is_not_a_claim(tmp_path):
    llm = FakeLLM(answer_builder=lambda params: [{"text": " \n\t "}, {"text": "[해석] Demand may continue."}])
    h = real_harness(tmp_path, company_payloads(), llm=llm)
    assert h.register("TST").status_code == 200
    analysis = ask(h).json()
    assert [c["kind"] for c in analysis["claims"]] == ["해석"]


def test_T04c_sent_excerpts_are_before_cutoff(tmp_path):
    h = real_harness(tmp_path, company_payloads())
    assert h.register("TST").status_code == 200
    assert ask(h).status_code == 200
    cutoff = parse_utc("2026-06-01T00:00:00Z")
    sent = sent_search_results(h.llm.params("answer")[0])
    assert sent
    for block in sent:
        passage = h.passage(block["source"].split("#p=")[1])
        assert passage is not None
        assert parse_utc(passage["available_at_utc"]) <= cutoff


def test_T04e_cutoff_before_all_filings_gives_no_evidence(tmp_path):
    h = real_harness(tmp_path, company_payloads())
    assert h.register("TST").status_code == 200
    response = ask(h, cutoff="2020-01-02 09:00")
    body = response.json()
    assert body["claims"] == []
    assert "근거를 찾지 못함" in response.text
    assert body["documents_searched"] == 0
    assert body["cutoff_kst"] == "2020-01-02 09:00"
    assert h.llm.count("answer") == 0


def test_T04e_no_matching_passage_gives_no_evidence(tmp_path):
    h = real_harness(tmp_path, company_payloads(), llm=FakeLLM(translation="zzqx vvqk"))
    assert h.register("TST").status_code == 200
    response = ask(h, cutoff=LATE)
    body = response.json()
    assert body["claims"] == []
    assert "근거를 찾지 못함" in response.text
    assert body["documents_searched"] == 3
    assert body["cutoff_kst"] == LATE
    assert h.llm.count("answer") == 0


def test_T04f_citation_leads_to_passage_title_time_and_link(tmp_path):
    payload = company_payloads()
    h = real_harness(tmp_path, payload)
    assert h.register("TST").status_code == 200
    analysis = ask(h).json()
    citations = [cit for claim in analysis["claims"] for cit in claim["citations"]]
    assert citations
    acceptance = {d["accession"]: d["acceptanceDateTime"] for d in payload["meta"]["documents"]}
    for cit in citations:
        passage = h.passage(cit["passage_id"])
        assert passage["text"]
        assert passage["title"]
        assert passage["source_url"].startswith("https://www.sec.gov/Archives/edgar/data/")
        assert passage["available_at_kst"].startswith(to_kst_minute(parse_utc(acceptance[passage["accession"]])))
