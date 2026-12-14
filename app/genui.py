"""생성형 UI 블록 떼기와 서버 검사기 (FR-11, D-59, 설계 10.5).

답의 글에서 줄 `<<<UI` … `UI>>>` 구간을 떼어 주장으로 세지 않고, 그 안의 OpenUI Lang 프로그램을 아래 부분 문법으로만 읽는다.
하나라도 어기면 프로그램 전체를 빼고 까닭을 돌려준다. 값 칸은 계산 표(답 지시문에 준 표)의 행 번호 `C<n>`만이고, 화면에 그릴 값은
서버가 계산 기록에서 채운다(`calc_values`). 브라우저도 값을 계산하지 않는다.

    program   := statement (NEWLINE statement)*        첫 문장은 root = Panel([...])
    statement := NAME "=" call
    call      := COMPONENT "(" [arg ("," arg)*] ")"
    arg       := STRING | NAME | "[" [arg ("," arg)*] "]"
"""
from __future__ import annotations

import re
from dataclasses import dataclass, field

from app.claims import NUMBER
from app.llm import TextBlock

ALLOWED = ("Panel", "CalcTable")
ROW_REF = re.compile(r"^C([0-9]{1,6})$")
OPEN_LINE = re.compile(r"^[^\S\n]*<<<UI[^\S\n]*$", re.M)
CLOSE_LINE = re.compile(r"^[^\S\n]*UI>>>[^\S\n]*$", re.M)
TOKEN = re.compile(r'\s*(?:(?P<string>"(?:[^"\\\n]|\\["\\])*")|(?P<name>[A-Za-z_][A-Za-z0-9_]*)|(?P<punct>[=()\[\],])'
                   r'|(?P<number>\d[\d.]*)|(?P<op>[+\-*/%])|(?P<at>@)|(?P<other>\S))')


class Rejected(Exception):
    def __init__(self, reason: str) -> None:
        super().__init__(reason)
        self.reason = reason


@dataclass
class Extracted:
    blocks: list[TextBlock]
    program: str | None = None
    problem: str | None = None


@dataclass
class GenUI:
    program: str | None = None
    calc_values: dict = field(default_factory=dict)
    dropped: str | None = None


# ---------- 블록 떼기 ----------


def marker_spans(full: str) -> tuple[list[tuple[int, int]], list[str], str | None]:
    spans, programs, problem, pos = [], [], None, 0
    while True:
        start, close = OPEN_LINE.search(full, pos), CLOSE_LINE.search(full, pos)
        if start is None and close is None:
            break
        if start is None or (close is not None and close.start() < start.start()):
            spans.append((close.start(), close.end()))
            problem = "unbalanced_markers"
            pos = close.end()
            continue
        end = CLOSE_LINE.search(full, start.end())
        if end is None:
            spans.append((start.start(), len(full)))
            problem = "unbalanced_markers"
            break
        spans.append((start.start(), end.end()))
        programs.append(full[start.end():end.start()].strip())
        pos = end.end()
    if len(programs) > 1 and problem is None:
        problem = "multiple_blocks"
    return spans, programs, problem


def extract(blocks: list[TextBlock]) -> Extracted:
    """블록 구간을 답의 글에서 떼어 낸다. 블록 안의 글과 인용은 주장으로 세지 않는다 (IF-03 M2)."""
    full = "".join(b.text for b in blocks)
    spans, programs, problem = marker_spans(full)
    if not spans:
        return Extracted(blocks)
    kept, offset = [], 0
    for block in blocks:
        lo, hi = offset, offset + len(block.text)
        offset = hi
        pieces, cursor, touched = [], lo, False
        for s, e in spans:
            if e <= lo or s >= hi:
                continue
            touched = True
            if s > cursor:
                pieces.append(full[cursor:s])
            cursor = max(cursor, e)
        if cursor < hi:
            pieces.append(full[cursor:hi])
        text = "".join(pieces)
        if not touched:
            kept.append(block)
        elif text.strip():
            kept.append(TextBlock(text=text, citations=block.citations))
    program = programs[0] if (len(programs) == 1 and problem is None) else None
    return Extracted(kept, program, problem)


# ---------- 읽기 ----------


def tokenize(line: str) -> list[tuple[str, str]]:
    tokens, pos = [], 0
    while pos < len(line):
        m = TOKEN.match(line, pos)
        if not m or m.end() == pos:
            break
        pos = m.end()
        kind = m.lastgroup
        if kind == "number":
            raise Rejected("numeric_literal")
        if kind == "op":
            raise Rejected("operator")
        if kind == "at":
            raise Rejected("builtin_call")
        if kind == "other":
            raise Rejected("syntax_error")
        tokens.append((kind, m.group(kind)))
    if line[pos:].strip():
        raise Rejected("syntax_error")
    return tokens


class Parser:
    def __init__(self, tokens: list[tuple[str, str]]) -> None:
        self.tokens, self.i = tokens, 0

    def peek(self) -> tuple[str, str] | None:
        return self.tokens[self.i] if self.i < len(self.tokens) else None

    def take(self, kind: str, value: str | None = None) -> str:
        tok = self.peek()
        if tok is None or tok[0] != kind or (value is not None and tok[1] != value):
            raise Rejected("syntax_error")
        self.i += 1
        return tok[1]

    def statement(self) -> tuple[str, str, list]:
        name = self.take("name")
        self.take("punct", "=")
        component = self.take("name")
        args = self.args("(", ")")
        if self.peek() is not None:
            raise Rejected("syntax_error")
        return name, component, args

    def args(self, open_: str, close: str) -> list:
        self.take("punct", open_)
        items = []
        if self.peek() == ("punct", close):
            self.i += 1
            return items
        while True:
            items.append(self.arg())
            tok = self.peek()
            if tok == ("punct", ","):
                self.i += 1
                continue
            self.take("punct", close)
            return items

    def arg(self):
        tok = self.peek()
        if tok is None:
            raise Rejected("syntax_error")
        if tok[0] == "string":
            self.i += 1
            return ("str", tok[1][1:-1].replace('\\"', '"').replace("\\\\", "\\"))
        if tok[0] == "name":
            self.i += 1
            if self.peek() == ("punct", "("):
                raise Rejected("nested_call")
            return ("ref", tok[1])
        if tok == ("punct", "["):
            return ("list", self.args("[", "]"))
        raise Rejected("syntax_error")


def parse(program: str) -> list[tuple[str, str, list]]:
    lines = [line for line in program.splitlines() if line.strip()]
    if not lines:
        raise Rejected("empty_program")
    return [Parser(tokenize(line)).statement() for line in lines]


# ---------- 검사 ----------


def plain_text(arg, what: str) -> str:
    if arg[0] != "str":
        raise Rejected(f"{what}_not_text")
    if NUMBER.search(arg[1]):
        raise Rejected("number_in_text")
    return arg[1]


def text_list(arg, what: str) -> list[str]:
    if arg[0] != "list":
        raise Rejected(f"{what}_not_list")
    return [plain_text(a, what) for a in arg[1]]


def check_program(program: str, rows: list[dict]) -> dict:
    """프로그램을 검사하고, 통과하면 값 칸이 가리키는 계산 기록을 돌려준다 (`C<n>` → calc_id·표시값·상태)."""
    statements = parse(program)
    defined = {}
    for name, component, args in statements:
        if component not in ALLOWED:
            raise Rejected("unknown_component")
        if name in defined:
            raise Rejected("duplicate_name")
        defined[name] = (component, args)
    root_name, root_component, root_args = statements[0]
    if root_name != "root" or root_component != "Panel":
        raise Rejected("root_not_panel")
    refs: set[str] = set()
    for name, (component, args) in defined.items():
        if component == "Panel":
            if len(args) != 1 or args[0][0] != "list" or not args[0][1]:
                raise Rejected("panel_children")
            for child in args[0][1]:
                if child[0] != "ref" or child[1] not in defined:
                    raise Rejected("undefined_name")
                if defined[child[1]][0] != "CalcTable":
                    raise Rejected("panel_children")
            continue
        if len(args) != 3:
            raise Rejected("calctable_args")
        plain_text(args[0], "title")
        text_list(args[1], "columns")
        if args[2][0] != "list" or not args[2][1]:
            raise Rejected("rows_not_list")
        for row in args[2][1]:
            if row[0] != "list" or len(row[1]) < 2:
                raise Rejected("row_shape")
            plain_text(row[1][0], "label")
            for cell in row[1][1:]:
                if cell[0] != "str":
                    raise Rejected("cell_not_row_number")
                m = ROW_REF.match(cell[1])
                if not m:
                    raise Rejected("cell_not_row_number")
                if not 1 <= int(m.group(1)) <= len(rows):
                    raise Rejected("missing_row")
                refs.add(cell[1])
    used_names = {child[1] for _, (c, a) in defined.items() if c == "Panel" for child in a[0][1]}
    if any(c == "CalcTable" and n not in used_names for n, (c, _) in defined.items()):
        raise Rejected("unused_table")
    return {ref: {"calc_id": rows[int(ref[1:]) - 1]["calc_id"], "display": rows[int(ref[1:]) - 1]["display"],
                  "status": rows[int(ref[1:]) - 1]["status"]} for ref in sorted(refs, key=lambda r: int(r[1:]))}


def numbered_rows(calcs: list[dict]) -> list[dict]:
    """답 지시문의 계산 표와 같은 순서·같은 행(상태 "계산됨"만). `C<n>`은 이 목록의 n번째."""
    return [c for c in calcs if c["status"] == "계산됨"]


def recorded_table(calcs: list[dict]) -> list[dict]:
    """녹화 파일에 함께 남기는 계산 표 (설계 10.5): 재생할 때 지금 계산 표와 견준다."""
    return [{"row": f"C{i}", "company": r["company"], "metric": r["metric"], "period": r["period"],
             "display": r["display"]} for i, r in enumerate(numbered_rows(calcs), 1)]


def row_key(row: dict) -> tuple:
    return (row["company"], row["metric"], row["period"], row["display"])


def review(extracted: Extracted, calcs: list[dict], recorded_table: list[dict] | None = None,
           demo: bool = False) -> GenUI:
    if extracted.problem:
        return GenUI(dropped=extracted.problem)
    if extracted.program is None:
        return GenUI()
    rows = numbered_rows(calcs)
    if demo:
        if recorded_table is None:
            return GenUI(dropped="calc_table_missing")
        if [row_key(r) for r in recorded_table] != [row_key(r) for r in rows]:
            return GenUI(dropped="calc_table_changed")
    try:
        values = check_program(extracted.program, rows)
    except Rejected as exc:
        return GenUI(dropped=exc.reason)
    return GenUI(program=extracted.program, calc_values=values)
