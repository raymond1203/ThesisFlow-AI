"""답을 주장으로 나누고(SRS 1.4, D-40, D-41) 화면에 내기 전에 검사한다 (FR-04 검사기, 설계 4절 Verifier)."""
from __future__ import annotations

import re
from dataclasses import dataclass, field

from app.llm import TextBlock

MARKER = re.compile(r"\[(사실|해석|가정)\]")
NUMBER_FIX = "(수치 확인 필요)"
AMOUNT_UNITS = {"million": 1e6, "billion": 1e9, "백만": 1e6, "억": 1e8, "조": 1e12}
_NUM = r"\d{1,3}(?:,\d{3})+(?:\.\d+)?|\d+(?:\.\d+)?"
_UNIT = r"million|billion|백만|억|조"
NUMBER = re.compile(rf"\$\s*(?P<a>{_NUM})(?:\s*(?P<au>{_UNIT}))?|(?P<b>{_NUM})\s*(?P<bu>{_UNIT})|(?P<p>{_NUM})\s*%",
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
        owner = next((c for c, (_, lo, _, hi) in zip(claims, spans) if lo <= start < hi), None)
        if owner is None:
            continue
        owner.citations += [DraftCitation(cited_text=c.cited_text, source=c.source, passage_id=passage_of(c.source))
                            for c in block.citations]
    return [c for c in claims if c.text]


def normalize_ws(text: str) -> str:
    return re.sub(r"\s+", " ", text or "").strip()


def number_matches(match: re.Match, allowed: list[float]) -> bool:
    if match.group("a") is not None:
        raw, scale = match.group("a"), AMOUNT_UNITS.get((match.group("au") or "").lower(), 1.0)
    elif match.group("b") is not None:
        raw, scale = match.group("b"), AMOUNT_UNITS[match.group("bu").lower()]
    else:
        raw, scale = match.group("p"), 0.01
    digits = raw.replace(",", "")
    decimals = len(digits.split(".")[1]) if "." in digits else 0
    number = float(digits)
    return any(abs(round(abs(v) / scale, decimals) - number) < 1e-9 for v in allowed)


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
        kept = []
        for cit in claim.citations:
            passage = lookup(cit.passage_id) if cit.passage_id else None
            if passage is None:
                report.removed_citations += 1
                report.notes.append(f"주장 {claim.seq}: 저장된 구간을 가리키지 않는 인용을 지움")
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
