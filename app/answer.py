"""답 생성 (FR-04, IF-03, 설계 4절): 영어 검색어 변환, search_result 블록으로 인용 받기, 데모는 녹화 재생."""
from __future__ import annotations

import json
from dataclasses import dataclass
from pathlib import Path

from app.genui import extract, numbered_rows
from app.llm import FALLBACK_BETA, LLMError, LLMResponse, LLMTimeout, TextBlock, Citation

ANSWER_SYSTEM = """당신은 미국 SEC 공시(10-K, 10-Q)를 읽는 투자 리서치 보조다. 제공된 검색 결과(공시 구간)와 계산 표만 근거로 한국어로 답한다.
규칙:
1. 답을 주장 4~8개로 쓴다. 각 주장은 새 줄에서 [사실], [해석], [가정] 가운데 하나로 시작한다. 서두나 맺음말 없이 첫 주장부터 쓴다.
2. [사실] 주장은 반드시 검색 결과를 인용한다. 공시에 없는 내용은 [사실]로 쓰지 않는다.
3. 금액·비율 수치는 계산 표에 있는 값만, 표에 적힌 표기 그대로 쓴다. 표에 없는 금액·비율은 쓰지 않는다. 연도·분기 표기는 써도 된다. 증감률·변화량은 부호를 붙여 쓴다(예: −12.3%).
4. 해석과 가정은 근거와 구분해 쓰고, 확실하지 않으면 그렇다고 쓴다.
5. 계산 표의 수치를 비교하는 답이면 주장들 뒤에 비교 표 블록을 하나 덧붙일 수 있다. 줄 <<<UI 와 줄 UI>>> 사이에 아래 형식으로만 쓴다.
   - 구성요소는 Panel과 CalcTable만 쓴다. 첫 줄은 root = Panel([표 이름들]), 나머지 줄은 표 이름 = CalcTable(제목, 열 이름 목록, 행 목록)이다.
   - 각 행의 첫 칸은 이름표 글이고, 나머지 칸에는 수를 쓰지 않고 계산 표의 행 번호("C1" 같은)만 큰따옴표로 쓴다.
   - 제목·열 이름·이름표에 금액·비율을 쓰지 않는다. 수, 연산자, @ 함수는 쓰지 않는다.
   예:
<<<UI
root = Panel([rev])
rev = CalcTable("매출 비교", ["지표", "FY2024", "FY2025"], [["매출", "C1", "C3"], ["매출 증가율", "C2", "C4"]])
UI>>>"""

TRANSLATE_SYSTEM = ("Convert the Korean investment research question into 5 to 10 English search keywords for SEC 10-K/10-Q "
                    "full-text search. Output only the keywords on one line, separated by spaces.")


class AnswerFailed(Exception):
    def __init__(self, stage: str, reason: str) -> None:
        super().__init__(f"{stage}: {reason}")
        self.stage = stage
        self.reason = reason


def response_problem(response: LLMResponse) -> str | None:
    if response.stop_reason == "refusal":
        return "거절(refusal)"
    if response.stop_reason == "max_tokens":
        return "형식 오류: 길이 한도로 잘림"
    if not "".join(b.text for b in extract(response.blocks).blocks).strip():
        return "형식 오류: 응답에 글이 없음 (생성형 UI 블록 밖)"
    return None


def call_with_retry(llm, purpose: str, params: dict, log) -> LLMResponse:
    """IF-03: 거절·시간 초과·형식 오류는 1회 다시 요청하고, 그래도 안 되면 실패."""
    last = ""
    for attempt in range(2):
        try:
            response = llm.create(purpose, **params)
        except LLMTimeout:
            last = "시간 초과"
        except LLMError as exc:
            last = f"호출 오류 ({exc})"
        else:
            problem = response_problem(response)
            if problem is None:
                return response
            last = problem
        log.warning("claude %s attempt %d failed: %s", purpose, attempt + 1, last)
    raise AnswerFailed(purpose, last)


def calc_table(calcs: list[dict]) -> str:
    """답 지시문의 계산 표. 행 번호 C<n>은 생성형 UI 표의 값 칸이 가리키는 번호다 (설계 10.5)."""
    lines = []
    for n, c in enumerate(numbered_rows(calcs), 1):
        source = ", ".join(sorted({f"{i['tag']} {i['accn']}" for i in c["inputs"]}))
        lines.append(f"- C{n} {c['company']} {c['metric']} {c['period']}: {c['display']}  (출처: {source})")
    return "\n".join(lines) or "(계산된 수치 없음)"


def search_result_blocks(passages: list[dict]) -> list[dict]:
    return [{
        "type": "search_result",
        "source": f"{p['source_url']}#p={p['passage_id']}",
        "title": f"{p['title']} · {p['section'] or '본문'}",
        "content": [{"type": "text", "text": p["text"]}],
        "citations": {"enabled": True},
    } for p in passages]


@dataclass
class Answer:
    blocks: list[TextBlock]
    model: str
    recorded_cutoff_kst: str | None = None
    recorded_calc_table: list[dict] | None = None


class AnswerService:
    def __init__(self, settings, llm, log) -> None:
        self.settings = settings
        self.llm = llm
        self.log = log

    def _common(self) -> dict:
        return {"model": self.settings.model, "thinking": {"type": "adaptive"},
                "betas": [FALLBACK_BETA], "fallbacks": "default"}

    def keywords(self, question: str) -> str:
        params = {**self._common(), "max_tokens": 8000, "output_config": {"effort": "low"},
                  "system": TRANSLATE_SYSTEM, "messages": [{"role": "user", "content": question}]}
        response = call_with_retry(self.llm, "translate", params, self.log)
        return " ".join(b.text for b in response.blocks).strip()

    def answer_params(self, question: str, passages: list[dict], calcs: list[dict],
                      history: list[dict] | None = None) -> dict:
        """history: 이어 묻기 맥락(설계 10.4). user·assistant 메시지 쌍들이고, 이번 질문 앞에 둔다."""
        content = search_result_blocks(passages) + [
            {"type": "text", "text": f"계산 표 (수치는 이 표에서만, 표기 그대로):\n{calc_table(calcs)}\n\n질문: {question}"}]
        messages = list(history or []) + [{"role": "user", "content": content}]
        return {**self._common(), "max_tokens": 16000, "output_config": {"effort": "medium"},
                "system": ANSWER_SYSTEM, "messages": messages}

    def answer(self, question: str, passages: list[dict], calcs: list[dict],
               history: list[dict] | None = None) -> Answer:
        params = self.answer_params(question, passages, calcs, history)
        response = call_with_retry(self.llm, "answer", params, self.log)
        return Answer(blocks=response.blocks, model=response.model)


def recording_name(question_id: str, cutoff_kst: str) -> str:
    return f"{question_id}__{cutoff_kst.replace('-', '').replace(' ', '-').replace(':', '')}.json"


class DemoAnswers:
    def __init__(self, demo_dir: Path) -> None:
        self.demo_dir = demo_dir

    def questions(self) -> list[dict]:
        path = self.demo_dir / "questions.json"
        return json.loads(path.read_text(encoding="utf-8")) if path.exists() else []

    def question(self, question_id: str) -> dict | None:
        return next((q for q in self.questions() if q["id"] == question_id), None)

    def replay(self, question_id: str, cutoff_kst: str) -> Answer:
        path = self.demo_dir / "recordings" / recording_name(question_id, cutoff_kst)
        data = json.loads(path.read_text(encoding="utf-8"))
        blocks = [TextBlock(text=b["text"], citations=[Citation(**c) for c in b.get("citations", [])])
                  for b in data["blocks"]]
        return Answer(blocks=blocks, model=data["model"], recorded_cutoff_kst=data["cutoff_kst"],
                      recorded_calc_table=data.get("calc_table"))
