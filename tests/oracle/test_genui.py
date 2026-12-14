"""FR-11 생성형 UI 표 — 서버 쪽 (T-11a 값, T-11c, T-11d). 화면 쪽은 test_chat_screen.py.

기준의 출처 (docs/srs.md v1.1, 설계 10.5)
- T-11a: "수치 비교가 있는 답 → 표 구성요소가 그려지고, 표의 값 칸마다 글자가 그 칸이 가리키는 계산 기록(결과 또는 입력값)의 표시값과 같음"
  (서버 쪽: 답에 실린 `calc_values`의 각 칸이 가리키는 계산 기록의 표시값과 같음)
- T-11c (D-59): "서버가 화면으로 보낸 생성형 UI 프로그램마다 → 수치 리터럴·사칙연산 기호·내장 함수 호출(`@`)·T-04d의 수치 정의에
  맞는 문자열이 0개이고, 구성요소 이름이 허용 목록 안에 있음. 이 가운데 하나라도 든 프로그램을 가짜 Claude 응답에 넣으면 → 화면에
  생성형 UI가 없고, 주장 카드 수가 프로그램 없는 같은 답과 같고, 뺀 까닭이 기록됨"
- T-11d: "해석할 수 없는 프로그램(문법 오류, 허용 목록에 없는 구성요소, 그 요청의 계산 표에 없는 행 번호)을 가짜 Claude 응답에 넣음 →
  화면에 생성형 UI가 없고, 주장 카드 수가 프로그램 없는 같은 답과 같고"
- 설계 10.5: 블록은 줄 `<<<UI`와 줄 `UI>>>` 사이. 블록 안의 글은 주장으로 세지 않는다. 표시가 짝이 맞지 않으면 블록 없음으로 보고 까닭을
  남긴다. 허용 구성요소는 `Panel`, `CalcTable`. 값 칸은 계산 표의 행 번호 `C<n>`만.

턴의 필드 이름(`genui`, `calc_values`, `genui_dropped`)은 설계 10.4·10.5의 약속이다.
"""
from __future__ import annotations

import json
import re

import pytest

from tests.oracle.judge import numbers_in
from tests.support.fakes import FakeLLM, company_payloads, default_answer, real_harness

LATE = "2026-12-01 09:00"
QUESTION = "순이익이 어떻게 변했나?"
ALLOWED = {"Panel", "CalcTable"}

GOOD = 'root = Panel([t])\nt = CalcTable("TST 순이익 비교", ["지표", "FY2024", "FY2025"], [["순이익", "C1", "C2"]])'

FORBIDDEN = {   # T-11c
    "numeric_literal": 'root = Panel([t])\nt = CalcTable("순이익", ["지표", "값"], [["순이익", 120]])',
    "operator": 'root = Panel([t])\nt = CalcTable("순이익", ["지표", "값"], [["순이익", "C1" + "C2"]])',
    "builtin": 'root = Panel([t])\nt = CalcTable("순이익", ["지표", "값"], [["순이익", @Sum(["C1", "C2"])]])',
    "amount_in_label": 'root = Panel([t])\nt = CalcTable("순이익", ["지표", "값"], [["순이익 $80.0 million", "C1"]])',
    "percent_in_title": 'root = Panel([t])\nt = CalcTable("순이익 50.0% 증가", ["지표", "값"], [["순이익", "C1"]])',
}
UNREADABLE = {   # T-11d
    "syntax_error": 'root = Panel([t])\nt = CalcTable("순이익", ["지표", "값"], [["순이익", "C1"]',
    "unknown_component": 'root = Panel([t])\nt = BarChart("순이익", ["C1", "C2"])',
    "missing_row": 'root = Panel([t])\nt = CalcTable("순이익", ["지표", "값"], [["순이익", "C999"]])',
}


def builder(program: str | None, closed: bool = True):
    def build(params):
        blocks = default_answer(params)
        if program is not None:
            blocks.append({"text": "\n<<<UI\n" + program + ("\nUI>>>\n" if closed else "\n"), "citations": []})
        return blocks
    return build


def ask(tmp_path, program: str | None, closed: bool = True) -> tuple[dict, object]:
    h = real_harness(tmp_path, company_payloads(), llm=FakeLLM(answer_builder=builder(program, closed)))
    cid = h.client.post("/api/chat/conversations").json()["conversation_id"]
    r = h.client.post(f"/api/chat/conversations/{cid}/turns", json={"tickers": ["TST"], "cutoff": LATE, "question": QUESTION})
    lines = [json.loads(line) for line in r.text.splitlines() if line.strip()]
    assert lines[-1]["type"] == "answer", lines[-1]
    return lines[-1]["turn"], h


def claim_count(turn: dict) -> int:
    return len(turn["answer"]["claims"])


def outside_strings(program: str) -> str:
    return re.sub(r'"(?:[^"\\]|\\.)*"', '""', program)


def assert_safe_program(program: str) -> None:
    """T-11c의 성질: 화면으로 보낸 프로그램마다."""
    rest = outside_strings(program)
    assert not re.search(r"(?<![A-Za-z_])\d", rest), "수치 리터럴"
    assert not re.search(r"[+\-*/%]", rest), "사칙연산 기호"
    assert "@" not in program, "내장 함수 호출"
    assert numbers_in(program) == [], "T-04d 수치"
    assert set(re.findall(r"\b([A-Z][A-Za-z0-9]*)\s*\(", rest)) <= ALLOWED


def assert_dropped(tmp_path, program: str, closed: bool = True) -> None:
    baseline, _ = ask(tmp_path / "base", None)
    turn, _ = ask(tmp_path / "with", program, closed)
    assert turn["status"] == "ok"
    assert turn["genui"] is None
    assert turn["genui_dropped"]
    assert claim_count(turn) == claim_count(baseline)
    for claim in turn["answer"]["claims"]:
        assert "<<<UI" not in claim["text"] and "CalcTable" not in claim["text"] and "UI>>>" not in claim["text"]


def test_T11a_good_program_values_point_to_calc_records(tmp_path):
    baseline, _ = ask(tmp_path / "base", None)
    turn, h = ask(tmp_path / "with", GOOD)
    assert turn["genui"] is not None
    assert turn["genui_dropped"] is None
    assert claim_count(turn) == claim_count(baseline)
    assert_safe_program(turn["genui"])
    cells = set(re.findall(r'"(C\d+)"', turn["genui"]))
    assert cells and cells <= set(turn["calc_values"])
    for ref, value in turn["calc_values"].items():
        record = h.client.get(f"/api/calcs/{value['calc_id']}").json()
        assert value["display"] == record["display"]


def test_T11a_genui_survives_reopen(tmp_path):
    turn, h = ask(tmp_path, GOOD)
    listed = h.client.get(f"/api/chat/conversations/{conversation_id_of(h, turn)}").json()["turns"]
    assert listed[-1]["genui"] == turn["genui"]
    assert listed[-1]["calc_values"] == turn["calc_values"]


def conversation_id_of(h, turn: dict) -> str:
    row = h.client.app.state.core.db.one("SELECT conversation_id FROM turns WHERE turn_id=?", (turn["turn_id"],))
    return row["conversation_id"]


@pytest.mark.parametrize("name", sorted(FORBIDDEN))
def test_T11c_forbidden_program_is_dropped(tmp_path, name):
    assert_dropped(tmp_path, FORBIDDEN[name])


@pytest.mark.parametrize("name", sorted(UNREADABLE))
def test_T11d_unreadable_program_is_dropped(tmp_path, name):
    assert_dropped(tmp_path, UNREADABLE[name])


def test_T11d_unclosed_block_is_dropped(tmp_path):
    assert_dropped(tmp_path, GOOD, closed=False)


def test_T11c_dropped_reason_is_stored(tmp_path):
    turn, h = ask(tmp_path, FORBIDDEN["numeric_literal"])
    listed = h.client.get(f"/api/chat/conversations/{conversation_id_of(h, turn)}").json()["turns"]
    assert listed[-1]["genui"] is None
    assert listed[-1]["genui_dropped"] == turn["genui_dropped"]
