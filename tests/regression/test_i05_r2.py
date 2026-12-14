"""Inspection I-05 2회차 지적의 회귀 시험. 판정 규칙(`tests/oracle/`)은 고치지 않고, 지적된 결함을 다시 내지 않는지 본다.

기준의 출처 (docs/srs.md v1.1, docs/design.md 10.5)
- 설계 10.5: 블록은 줄 `<<<UI`와 줄 `UI>>>` 사이. "표시는 한 줄을 다 차지할 때(앞뒤 공백만 허용)만 표시로 보고"
  → 줄 끝이 CRLF이거나 표식 앞에 줄바꿈이 아닌 다른 공백(NBSP)이 있어도 표식이다 (I-05 2회차 Claude F-1)
- IF-03: "프로그램 글은 주장으로 세지 않는다", 판정 "생성형 UI 프로그램이 든 가짜 응답 → 주장 수가 프로그램을 뺀 같은 응답과 같음",
  "형식 오류(응답에 글이 없거나 …)는 1회 다시 요청"
  → CRLF로 쓴 블록도 주장 수를 바꾸지 않고, CRLF 블록만 온 응답은 다시 요청 1회 뒤 실패다
"""
from __future__ import annotations

import pytest

from tests.regression.test_i05_r1 import LATE, Q1, events, new_conversation, registered, send
from tests.support.fakes import FakeLLM, default_answer

PROGRAM_LINES = ['root = Panel([t])', 't = CalcTable("TST 순이익 비교", ["지표", "FY2024", "FY2025"], [["순이익", "C1", "C2"]])']
LINE_ENDINGS = {"crlf": ("\r\n", ""), "nbsp_before_marker": ("\n", " ")}


def block(newline: str, indent: str) -> str:
    return (newline + indent + "<<<UI" + newline + newline.join(PROGRAM_LINES)
            + newline + indent + "UI>>>" + newline)


def chat_turn(tmp_path, builder):
    h = registered(tmp_path, llm=FakeLLM(answer_builder=builder))
    cid = new_conversation(h.client)
    return events(send(h.client, cid, tickers=["TST"], cutoff=LATE, question=Q1)), h


@pytest.mark.parametrize("kind", sorted(LINE_ENDINGS))
def test_R2_F1_block_with_crlf_or_nbsp_is_still_a_block(tmp_path, kind):
    newline, indent = LINE_ENDINGS[kind]
    baseline, _ = chat_turn(tmp_path / "base", None)
    lines, _ = chat_turn(tmp_path / "with", lambda params: default_answer(params)
                         + [{"text": block(newline, indent), "citations": []}])
    assert lines[-1]["type"] == "answer", lines[-1]
    turn = lines[-1]["turn"]
    assert turn["status"] == "ok"
    claims = turn["answer"]["claims"]
    assert len(claims) == len(baseline[-1]["turn"]["answer"]["claims"])
    for claim in claims:
        assert "UI>>>" not in claim["text"] and "<<<UI" not in claim["text"] and "CalcTable" not in claim["text"]
    assert turn["genui"] is not None and turn["genui_dropped"] is None


@pytest.mark.parametrize("kind", sorted(LINE_ENDINGS))
def test_R2_F1_crlf_or_nbsp_block_only_answer_is_retried_then_failed(tmp_path, kind):
    newline, indent = LINE_ENDINGS[kind]
    lines, h = chat_turn(tmp_path, lambda params: [{"text": block(newline, indent).strip("\r\n"), "citations": []}])
    assert lines[-1]["type"] == "error"
    assert h.llm.count("answer") == 2
    assert h.client.get("/api/analyses").json() == []
