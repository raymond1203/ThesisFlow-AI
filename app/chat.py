"""대화 서비스 (FR-12, 설계 10.3·10.4): 대화·턴 저장, 이어 묻기 맥락 고르기, 턴을 화면이 쓰는 모양으로."""
from __future__ import annotations

import json
import uuid

from app.answer import AnswerFailed

CONTEXT_TURNS = 4   # 맥락에 넣는 앞 턴 수의 상한 (토큰 한도를 두려는 Agent의 선택, 설계 10.4)


def claim_line(claim: dict) -> str:
    mark = " (확인필요)" if claim.get("status") == "확인필요" else ""
    return f"[{claim['kind']}] {claim['text']}{mark}"


class ChatService:
    def __init__(self, core) -> None:
        self.core = core
        self.db = core.db

    def create(self) -> dict:
        conversation_id = uuid.uuid4().hex[:12]
        created_at = self.core.now_text()
        with self.db.tx() as c:
            c.execute("INSERT INTO conversations VALUES (?,?,?)", (conversation_id, created_at, self.core.settings.mode))
        return {"conversation_id": conversation_id, "created_at": created_at, "mode": self.core.settings.mode}

    def exists(self, conversation_id: str) -> bool:
        return self.db.one("SELECT 1 AS x FROM conversations WHERE conversation_id=?", (conversation_id,)) is not None

    def conversation(self, conversation_id: str) -> dict | None:
        row = self.db.one("SELECT * FROM conversations WHERE conversation_id=?", (conversation_id,))
        if not row:
            return None
        rows = self.db.all("SELECT * FROM turns WHERE conversation_id=? ORDER BY seq", (conversation_id,))
        return {**row, "turns": [self.turn_payload(r) for r in rows]}

    def context(self, conversation_id: str, tickers: list[str], cutoff_utc: str) -> list[dict]:
        """FR-12·T-12a: 상태 ok, 기준 시각 ≤ 지금 턴, 종목 집합이 같은 앞 턴만. 가장 최근 CONTEXT_TURNS개."""
        rows = self.db.all("SELECT * FROM turns WHERE conversation_id=? AND status='ok' ORDER BY seq", (conversation_id,))
        same = [r for r in rows if r["cutoff_utc"] <= cutoff_utc and set(r["tickers"].split(",")) == set(tickers)]
        messages = []
        for row in same[-CONTEXT_TURNS:]:
            claims = self.db.all("SELECT kind, text, status FROM claims WHERE analysis_id=? ORDER BY seq",
                                 (row["analysis_id"],))
            lines = [claim_line(c) for c in claims if c["text"]]
            if not lines:
                continue
            messages.append({"role": "user", "content": row["question"]})
            messages.append({"role": "assistant", "content": "\n".join(lines)})
        return messages

    def stream(self, conversation_id: str, prep):
        """NDJSON 줄로 낼 사건들 (설계 10.4): stage searching → writing → checking → answer, 실패하면 error.
        주장 글은 answer 줄에만 싣는다 (T-12e)."""
        core = self.core
        stage = "searching"
        try:
            yield {"type": "stage", "stage": stage}
            try:
                keywords, found = core.find(prep)
            except AnswerFailed as exc:
                yield self.fail(conversation_id, prep, stage, core.record_failure(prep.question, "검색어 변환", exc.reason))
                return
            if not found.passages:
                detail = {"keywords": keywords, "documents_searched": found.documents_searched}
                turn = self.record(conversation_id, prep, "no_evidence", message=core.no_evidence_message, detail=detail)
                yield {"type": "answer", "turn": turn}
                return
            stage = "writing"
            yield {"type": "stage", "stage": stage}
            history = [] if core.demo_mode else self.context(conversation_id, prep.tickers, prep.cutoff_utc)
            try:
                written = core.write(prep, found, history)
            except AnswerFailed as exc:
                yield self.fail(conversation_id, prep, stage, core.record_failure(prep.question, "답 생성", exc.reason))
                return
            stage = "checking"
            yield {"type": "stage", "stage": stage}
            checked = core.check(prep, keywords, found, written)
            yield {"type": "answer", "turn": self.record(conversation_id, prep, "ok", analysis_id=checked.analysis_id,
                                                         ui=checked.genui)}
        except Exception as exc:  # 흐름이 열린 뒤에는 상태 코드를 바꿀 수 없어 error 줄로 알린다
            core.log.exception("chat turn failed at %s", stage)
            message = getattr(exc, "message", None) or "처리 중 오류가 나서 답을 저장하지 않음"
            yield self.fail(conversation_id, prep, stage, message)

    def fail(self, conversation_id: str, prep, stage: str, message: str) -> dict:
        self.record(conversation_id, prep, "failed", message=message)
        return {"type": "error", "stage": stage, "message": message}

    def record(self, conversation_id: str, prep, status: str, *, analysis_id: str | None = None,
               message: str | None = None, detail: dict | None = None, ui=None) -> dict:
        turn_id = uuid.uuid4().hex[:12]
        program = ui.program if ui else None
        values = json.dumps(ui.calc_values, ensure_ascii=False) if program else None
        dropped = ui.dropped if ui else None
        with self.db.tx() as c:
            seq = c.execute("SELECT COALESCE(MAX(seq), 0) + 1 FROM turns WHERE conversation_id=?",
                            (conversation_id,)).fetchone()[0]
            c.execute("INSERT INTO turns (turn_id, conversation_id, seq, created_at, question, question_id, tickers, "
                      "cutoff_utc, cutoff_kst, status, analysis_id, message, detail, genui, calc_values, genui_dropped) "
                      "VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)",
                      (turn_id, conversation_id, seq, self.core.now_text(), prep.question, prep.question_id,
                       ",".join(prep.tickers), prep.cutoff_utc, prep.cutoff_kst, status, analysis_id, message,
                       json.dumps(detail, ensure_ascii=False) if detail else None, program, values, dropped))
        return self.turn_payload(self.db.one("SELECT * FROM turns WHERE turn_id=?", (turn_id,)))

    def turn_payload(self, row: dict) -> dict:
        return {"turn_id": row["turn_id"], "seq": row["seq"], "created_at": row["created_at"],
                "question": row["question"], "question_id": row["question_id"], "tickers": row["tickers"].split(","),
                "cutoff_kst": row["cutoff_kst"], "status": row["status"], "message": row["message"],
                "detail": json.loads(row["detail"]) if row["detail"] else None,
                "genui": row["genui"], "calc_values": json.loads(row["calc_values"]) if row["calc_values"] else None,
                "genui_dropped": row["genui_dropped"],
                "answer": self.core.load_analysis(row["analysis_id"]) if row["analysis_id"] else None}
