"""FR-04 T-04d의 M2 규칙 (D-51 (1)(2)): 수치의 부호와 금액 단위 "달러"·"만".

기준의 출처 (docs/srs.md v1.1 FR-04 T-04d, D-51)
- "M2부터 (D-51): 금액 단위에 "달러"(수 바로 뒤, 예: "60,922,000,000달러")와 "만"(예: "1,234만 달러")을 더한다.
  부호(−, -, +)를 붙여 쓴 수치는 값과 부호까지 같아야 하고, 부호 없이 쓴 수치는 크기만 비교한다
  (예: −0.123 ↔ "−12.3%"는 같음, "+12.3%"는 다름)."
- FR-04: "계산 기록·입력값과 맞지 않는 수치는 '(수치 확인 필요)'로 바꾸고 그 주장을 '확인 필요'로 둔다."
- D-51: 답 지시문에 "증감률·변화량은 부호를 붙여 쓴다(예: −12.3%)"를 더한다.
- 같음의 단위 환산은 T-04d 문장의 금액 단위(만 = 10,000, 달러 = 1)를 따른다.
"""
from __future__ import annotations

import pytest

from tests.oracle.judge import allowed_values, answer_violations, mention_matches, numbers_in
from tests.support.fakes import FakeLLM, company_payloads, default_answer, real_harness

LATE = "2026-12-01 09:00"


# ---------- 판정 규칙이 명세의 예를 그대로 가르는지 ----------

@pytest.mark.parametrize("text, value, same", [
    ("−12.3%", -0.123, True),          # 명세의 예: 같음
    ("+12.3%", -0.123, False),         # 명세의 예: 다름
    ("-12.3%", -0.123, True),          # 하이픈도 부호
    ("12.3%", -0.123, True),           # 부호 없이 쓰면 크기만
    ("−12.3%", 0.123, False),
    ("+12.3%", 0.123, True),
    ("60,922,000,000달러", 60_922_000_000, True),     # 명세의 예
    ("60,922,000,001달러", 60_922_000_000, False),
    ("1,234만 달러", 12_340_000, True),               # 명세의 예
    ("1,235만 달러", 12_340_000, False),
    ("−$1.2 billion", -1_200_000_000, True),
    ("−$1.2 billion", 1_200_000_000, False),
])
def test_T04d_judge_reads_sign_and_units(text, value, same):
    mentions = numbers_in(text)
    assert len(mentions) == 1, mentions
    assert mention_matches(mentions[0], [value]) is same


@pytest.mark.parametrize("text", ["10-K", "10-Q 3분기", "FY2025만 보면", "Q3", "2026-01-25", "10-12월"])
def test_T04d_judge_ignores_forms_years_quarters_dates(text):
    assert numbers_in(text) == []


# ---------- 검사기가 같은 규칙으로 고치는지 (FR-04) ----------

CLAIMS = {
    "plus_ok": "\n[해석] case plus_ok: TST 순이익 증가율은 +50.0%였다.",
    "minus_bad": "\n[해석] case minus_bad: TST 순이익 증가율은 −50.0%였다.",
    "hyphen_bad": "\n[해석] case hyphen_bad: TST 순이익 증감률은 -50.0%로 적혀 있다.",
    "unsigned_ok": "\n[해석] case unsigned_ok: TST 순이익은 50.0% 늘었다.",
    "dollar_ok": "\n[해석] case dollar_ok: TST FY2024 순이익은 80,000,000달러였다.",
    "dollar_bad": "\n[해석] case dollar_bad: TST FY2024 순이익은 81,000,000달러로 보인다.",
    "man_ok": "\n[해석] case man_ok: TST FY2024 순이익은 8,000만 달러 수준이다.",
    "man_bad": "\n[해석] case man_bad: TST FY2024 순이익은 8,100만 달러 정도다.",
}


def ask(tmp_path):
    def build(params):
        return default_answer(params) + [{"text": text, "citations": []} for text in CLAIMS.values()]

    llm = FakeLLM(answer_builder=build)
    h = real_harness(tmp_path, company_payloads(), llm=llm)
    assert h.register("TST").status_code == 200
    r = h.client.post("/api/analyses", json={"tickers": ["TST"], "cutoff": LATE, "question": "순이익은 어떻게 변했나?"})
    assert r.status_code == 200
    return r.json(), h, llm


def claim_of(analysis: dict, key: str) -> dict:
    return next(c for c in analysis["claims"] if c["text"].startswith(f"case {key}:"))


def test_T04d_verifier_applies_sign_and_units(tmp_path):
    analysis, h, _ = ask(tmp_path)
    allowed = allowed_values(analysis)
    # 전제: 기준값이 되는 계산 기록이 있고, 바뀌어야 할 수치와 같은 값은 없음
    assert any(abs(v - 0.5) < 1e-12 for v in allowed) and 80_000_000 in allowed
    assert not any(abs(v + 0.5) < 1e-9 for v in allowed) and 81_000_000 not in allowed

    texts = {key: claim_of(analysis, key) for key in CLAIMS}
    for key in ("plus_ok", "unsigned_ok", "dollar_ok", "man_ok"):
        assert "(수치 확인 필요)" not in texts[key]["text"], key
        assert texts[key]["status"] != "확인필요", key
    assert "+50.0%" in texts["plus_ok"]["text"]
    assert "80,000,000달러" in texts["dollar_ok"]["text"]
    assert "8,000만 달러" in texts["man_ok"]["text"]
    for key, gone in (("minus_bad", "50.0%"), ("hyphen_bad", "50.0%"), ("dollar_bad", "81,000,000"), ("man_bad", "8,100만")):
        assert "(수치 확인 필요)" in texts[key]["text"], key
        assert gone not in texts[key]["text"], key
        assert texts[key]["status"] == "확인필요", key
    assert answer_violations(analysis, h.passage) == []


def test_D51_answer_prompt_asks_for_signed_changes(tmp_path):
    _, _, llm = ask(tmp_path)
    system = llm.params("answer")[0]["system"]
    assert "증감률·변화량은 부호를 붙여 쓴다(예: −12.3%)" in system
