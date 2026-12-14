"""답을 주장으로 나누고(SRS 1.4, D-40, D-41) 화면에 내기 전에 검사한다 (FR-04 검사기, 설계 4절 Verifier)."""
from __future__ import annotations

import re
from dataclasses import dataclass, field

from app.llm import TextBlock

MARKER = re.compile(r"\[(사실|해석|가정)\]")
NUMBER_FIX = "(수치 확인 필요)"
AMOUNT_UNITS = {"million": 1e6, "billion": 1e9, "백만": 1e6, "억": 1e8, "조": 1e12, "만": 1e4}
_NUM = r"\d{1,3}(?:,\d{3})+(?:\.\d+)?|\d+(?:\.\d+)?"
_UNIT = r"million|billion|백만|억|조"
# 검사기 4절의 수치 찾기 (T-04d). D-51: 붙여 쓴 부호(−, -, +)와 금액 단위 "만"·"달러"(수 바로 뒤).
# 하이픈은 글자·숫자 바로 뒤면 범위·양식 이름(10-K, 10-12%)의 일부라 부호로 세지 않는다.
NUMBER = re.compile(
    rf"(?P<s>[−+]|(?<![\w.,])-)?"
    rf"(?:\$\s*(?P<s2>[−+-])?(?P<a>{_NUM})(?:\s*(?P<au>{_UNIT}|만))?"
    rf"|(?P<b>{_NUM})\s*(?P<bu>{_UNIT})"
    rf"|(?<![A-Za-z\d.,])(?P<m>{_NUM})\s*만"
    rf"|(?P<d>{_NUM})달러"
    rf"|(?P<p>{_NUM})\s*%)",
    re.IGNORECASE)


@dataclass
class DraftCitation:
    cited_text: str
    source: str
    passage_id: str | None = None


@dataclass
class Claim:
    seq: int
    kind: str
    text: str
    typed: bool
    citations: list[DraftCitation] = field(default_factory=list)
    status: str | None = None
    unassigned_citations: int = 0


def passage_of(source: str) -> str | None:
    return source.split("#p=", 1)[1] if "#p=" in (source or "") else None


def split_claims(blocks: list[TextBlock]) -> list[Claim]:
    full, starts = "", []
    for block in blocks:
        starts.append(len(full))
        full += block.text
    markers = list(MARKER.finditer(full))
    spans: list[tuple[str | None, int, int, int]] = []
    first = markers[0].start() if markers else len(full)
    if full[:first].strip():
        spans.append((None, 0, 0, first))
    for i, m in enumerate(markers):
        end = markers[i + 1].start() if i + 1 < len(markers) else len(full)
        spans.append((m.group(1), m.start(), m.end(), end))
    claims = [Claim(seq=i + 1, kind=kind or "사실", text=full[body:end].strip(), typed=kind is not None)
              for i, (kind, _, body, end) in enumerate(spans)]
    for block, start in zip(blocks, starts):
        if not block.citations:
            continue
        owners = written_claims(block.text, start, spans)
        if not owners:
            nearest = next((i for i, (_, _, _, hi) in enumerate(spans) if start < hi and claims[i].text), None)
            if nearest is not None:
                claims[nearest].unassigned_citations += len(block.citations)
            continue
        owner = claims[owners[0]]
        if len(owners) > 1:
            owner.unassigned_citations += len(block.citations)
            continue
        owner.citations += [DraftCitation(cited_text=c.cited_text, source=c.source, passage_id=passage_of(c.source))
                            for c in block.citations]
    return [c for c in claims if c.text]


def written_claims(text: str, start: int, spans: list[tuple[str | None, int, int, int]]) -> list[int]:
    """블록 글(표시와 공백 빼고)이 들어간 주장의 번호들. 둘 이상이면 그 블록의 인용은 어느 주장 것인지 알 수 없다 (FR-04)."""
    markers = [(m.start(), m.end()) for m in MARKER.finditer(text)]
    owners: list[int] = []
    for k, ch in enumerate(text):
        if ch.isspace() or any(lo <= k < hi for lo, hi in markers):
            continue
        index = next(i for i, (_, lo, _, hi) in enumerate(spans) if lo <= start + k < hi)
        if index not in owners:
            owners.append(index)
    return owners


def normalize_ws(text: str) -> str:
    return re.sub(r"\s+", " ", text or "").strip()


def number_matches(match: re.Match, allowed: list[float]) -> bool:
    """T-04d: 답이 쓴 자릿수와 단위로 반올림해 같으면 같다. 부호를 붙여 썼으면 부호까지, 아니면 크기만 (D-51)."""
    if match.group("a") is not None:
        raw, scale = match.group("a"), AMOUNT_UNITS.get((match.group("au") or "").lower(), 1.0)
    elif match.group("b") is not None:
        raw, scale = match.group("b"), AMOUNT_UNITS[match.group("bu").lower()]
    elif match.group("m") is not None:
        raw, scale = match.group("m"), AMOUNT_UNITS["만"]
    elif match.group("d") is not None:
        raw, scale = match.group("d"), 1.0
    else:
        raw, scale = match.group("p"), 0.01
    digits = raw.replace(",", "")
    decimals = len(digits.split(".")[1]) if "." in digits else 0
    number = float(digits)
    mark = match.group("s") or match.group("s2")
    if mark is None:
        return any(abs(round(abs(v) / scale, decimals) - number) < 1e-9 for v in allowed)
    signed = number if mark == "+" else -number
    return any(abs(round(v / scale, decimals) - signed) < 1e-9 for v in allowed)


@dataclass
class VerifierReport:
    removed_citations: int = 0
    replaced_numbers: int = 0
    untyped_claims: int = 0
    unverified_facts: int = 0
    notes: list[str] = field(default_factory=list)

    def to_dict(self) -> dict:
        return {"removed_citations": self.removed_citations, "replaced_numbers": self.replaced_numbers,
                "untyped_claims": self.untyped_claims, "unverified_facts": self.unverified_facts, "notes": self.notes}


def allowed_numbers(calcs: list[dict]) -> list[float]:
    values = []
    for calc in calcs:
        if calc.get("result") is not None:
            values.append(float(calc["result"]))
        values += [float(i["val"]) for i in calc.get("inputs", []) if i.get("val") is not None]
    return values


def verify(claims: list[Claim], lookup, cutoff_utc: str, calcs: list[dict]) -> VerifierReport:
    report = VerifierReport()
    allowed = allowed_numbers(calcs)
    for claim in claims:
        if claim.unassigned_citations:
            report.removed_citations += claim.unassigned_citations
            report.notes.append(f"주장 {claim.seq}: 주장 여러 개에 걸친 글의 인용 {claim.unassigned_citations}개를 어느 주장에도 붙이지 않음")
        kept = []
        for cit in claim.citations:
            passage = lookup(cit.passage_id) if cit.passage_id else None
            if passage is None:
                report.removed_citations += 1
                report.notes.append(f"주장 {claim.seq}: 저장된 구간을 가리키지 않는 인용을 지움")
            elif not normalize_ws(cit.cited_text):
                report.removed_citations += 1
                report.notes.append(f"주장 {claim.seq}: 인용 문장이 빈 인용을 지움")
            elif normalize_ws(cit.cited_text) not in normalize_ws(passage["text"]):
                report.removed_citations += 1
                report.notes.append(f"주장 {claim.seq}: 원문 구간에 그대로 없는 인용을 지움")
            elif passage["available_at_utc"] > cutoff_utc:
                report.removed_citations += 1
                report.notes.append(f"주장 {claim.seq}: 기준 시각 뒤 문서를 가리키는 인용을 지움")
            else:
                kept.append(cit)
        claim.citations = kept
        replaced = 0

        def fix(match: re.Match) -> str:
            nonlocal replaced
            if number_matches(match, allowed):
                return match.group(0)
            replaced += 1
            return NUMBER_FIX

        claim.text = NUMBER.sub(fix, claim.text)
        if replaced:
            report.replaced_numbers += replaced
            report.notes.append(f"주장 {claim.seq}: 계산 기록과 맞지 않는 수치 {replaced}개를 바꿈")
        if not claim.typed:
            report.untyped_claims += 1
        if claim.kind == "사실":
            claim.status = "확인필요" if (not claim.typed or not kept or replaced) else "근거있음"
            if claim.status == "확인필요":
                report.unverified_facts += 1
        else:
            claim.status = "확인필요" if replaced else ("근거있음" if kept else None)
    return report
