"""오라클의 판정 규칙. 구현 코드와 따로 SRS 문장에서 옮겼다 (spec-oracle).

- 인용이 "그대로 들어 있음": FR-04 T-04c (Q-16)
- 답의 수치와 "같음": FR-04 T-04d (Q-14). M2부터 부호와 금액 단위 "달러"·"만" (D-51)
- 기준 시각: FR-03 (Q-08), KST 분 단위 입력을 그 분의 0초로
- 계산식: FR-05 (증가율 = (이번 − 이전) ÷ |이전|)
"""
from __future__ import annotations

import re
from dataclasses import dataclass
from datetime import datetime, timedelta, timezone
from typing import Callable

KST = timezone(timedelta(hours=9))


def normalize_ws(text: str) -> str:
    """T-04c: 연속 공백(공백·줄바꿈·탭)을 공백 하나로 바꾸고 앞뒤 공백을 지움. 대소문자·문장부호는 그대로."""
    return re.sub(r"\s+", " ", text).strip()


def parse_utc(value: str) -> datetime:
    return datetime.fromisoformat(value.replace("Z", "+00:00")).astimezone(timezone.utc)


def kst_minute_to_utc(value: str) -> datetime:
    """FR-03: 분 단위 KST 입력을 그 분의 0초로 해석."""
    return datetime.strptime(value, "%Y-%m-%d %H:%M").replace(tzinfo=KST).astimezone(timezone.utc)


def to_kst_minute(moment: datetime) -> str:
    return moment.astimezone(KST).strftime("%Y-%m-%d %H:%M")


AMOUNT_UNITS = {"million": 1e6, "billion": 1e9, "백만": 1e6, "억": 1e8, "조": 1e12, "만": 1e4}
_NUM = r"\d{1,3}(?:,\d{3})+(?:\.\d+)?|\d+(?:\.\d+)?"
_UNIT = r"million|billion|백만|억|조"
# D-51: 부호(−, -, +)를 "붙여 쓴" 수치. 하이픈은 글자·숫자 바로 뒤면 범위·양식 이름(10-K, 10-12%)의 일부로 보고 부호로 세지 않는다.
_SIGN = r"(?P<sign>[−+]|(?<![\w.,])-)?"
AMOUNT_RE = re.compile(
    rf"{_SIGN}(?:\$\s*(?P<sign_in>[−+-])?(?P<num>{_NUM})(?:\s*(?P<unit>{_UNIT}|만))?"
    rf"|(?P<num2>{_NUM})\s*(?P<unit2>{_UNIT})"
    rf"|(?<![A-Za-z\d.,])(?P<num3>{_NUM})\s*만"      # D-51 "만"(예: "1,234만 달러"). FY2025만처럼 연도 표기에 붙은 것은 제외
    rf"|(?P<num4>{_NUM})달러)",                    # D-51 "달러"(수 바로 뒤, 예: "60,922,000,000달러")
    re.IGNORECASE,
)
PERCENT_RE = re.compile(rf"{_SIGN}(?P<num>{_NUM})\s*%")


@dataclass(frozen=True)
class Mention:
    raw: str
    number: float
    decimals: int
    scale: float
    sign: int = 0      # 0 = 부호 없이 씀, 1 = "+", -1 = "−"·"-" (D-51)


def _sign(*marks: str | None) -> int:
    mark = next((m for m in marks if m), None)
    return 0 if mark is None else (1 if mark == "+" else -1)


def _mention(raw: str, num: str, scale: float, sign: int = 0) -> Mention:
    digits = num.replace(",", "")
    decimals = len(digits.split(".")[1]) if "." in digits else 0
    return Mention(raw=raw, number=float(digits), decimals=decimals, scale=scale, sign=sign)


def numbers_in(text: str) -> list[Mention]:
    """T-04d: 수치 = `$`나 금액 단위(million, billion, 백만, 억, 조, M2부터 "달러"·"만")가 붙은 금액, `%`가 붙은 비율.
    연도·분기 표기·양식 이름·날짜는 수치가 아님. 부호를 붙여 쓰면 부호도 함께 읽는다 (D-51)."""
    found: list[Mention] = []
    for m in AMOUNT_RE.finditer(text):
        sign = _sign(m.group("sign"), m.group("sign_in"))
        if m.group("num") is not None:
            unit = (m.group("unit") or "").lower()
            found.append(_mention(m.group(0), m.group("num"), AMOUNT_UNITS.get(unit, 1.0), sign))
        elif m.group("num2") is not None:
            found.append(_mention(m.group(0), m.group("num2"), AMOUNT_UNITS[m.group("unit2").lower()], sign))
        elif m.group("num3") is not None:
            found.append(_mention(m.group(0), m.group("num3"), AMOUNT_UNITS["만"], sign))
        else:
            found.append(_mention(m.group(0), m.group("num4"), 1.0, sign))
    for m in PERCENT_RE.finditer(text):
        found.append(_mention(m.group(0), m.group("num"), 0.01, _sign(m.group("sign"))))
    return found


def mention_matches(mention: Mention, allowed: list[float]) -> bool:
    """T-04d: 같음 = 그 값을 답이 쓴 자릿수와 단위로 반올림한 값과 같음
    (예: 60,922,000,000 ↔ "$60.9 billion", 0.12344 ↔ "12.3%").
    D-51: 부호를 붙여 쓴 수치는 값과 부호까지 같아야 하고, 부호 없이 쓴 수치는 크기만 비교한다
    (예: −0.123 ↔ "−12.3%"는 같음, "+12.3%"는 다름)."""
    for value in allowed:
        if mention.sign:
            shown = round(value / mention.scale, mention.decimals)
            if abs(shown - mention.sign * mention.number) < 1e-9:
                return True
        else:
            shown = round(abs(value) / mention.scale, mention.decimals)
            if abs(shown - mention.number) < 1e-9:
                return True
    return False


def allowed_values(analysis: dict) -> list[float]:
    """T-04d: 그 요청에 저장된 계산 기록의 결과와 그 입력값(기준 시각 이전 XBRL 값)."""
    values: list[float] = []
    for calc in analysis.get("calcs", []):
        if calc.get("result") is not None:
            values.append(float(calc["result"]))
        for item in calc.get("inputs", []):
            if item.get("val") is not None:
                values.append(float(item["val"]))
    return values


def answer_violations(analysis: dict, passage_lookup: Callable[[str], dict | None]) -> list[str]:
    """T-04a·T-04b·T-04c·T-04d 위반 목록. 빈 목록이면 PASS."""
    problems: list[str] = []
    cutoff = parse_utc(analysis["cutoff_utc"])
    allowed = allowed_values(analysis)
    for claim in analysis["claims"]:
        tag = f"주장 {claim['seq']}"
        if claim["kind"] not in {"사실", "해석", "가정"}:
            problems.append(f"T-04a {tag}: 유형 {claim['kind']!r}")
        if claim["kind"] == "사실" and not claim["citations"] and claim["status"] != "확인필요":
            problems.append(f"T-04b {tag}: 인용도 확인 필요 표시도 없음")
        for cit in claim["citations"]:
            passage = passage_lookup(cit["passage_id"])
            if passage is None:
                problems.append(f"T-04c {tag}: 저장되지 않은 구간 {cit['passage_id']}")
                continue
            if normalize_ws(cit["cited_text"]) not in normalize_ws(passage["text"]):
                problems.append(f"T-04c {tag}: 인용 문장이 구간 본문에 없음")
            if parse_utc(passage["available_at_utc"]) > cutoff:
                problems.append(f"T-04c {tag}: 기준 시각 뒤 문서 {passage['accession']}")
        for mention in numbers_in(claim["text"]):
            if not mention_matches(mention, allowed):
                problems.append(f"T-04d {tag}: 수치 {mention.raw!r}가 계산 기록·입력값과 맞지 않음")
    return problems


def calc_input_violations(analysis_or_comparison: dict) -> list[str]:
    """T-03b: 계산에 쓰인 모든 자료의 availableAt ≤ cutoffAt."""
    cutoff = parse_utc(analysis_or_comparison["cutoff_utc"])
    problems = []
    for calc in analysis_or_comparison.get("calcs", []):
        for item in calc.get("inputs", []):
            at = item.get("available_at_utc")
            if at is not None and parse_utc(at) > cutoff:
                problems.append(f"T-03b 계산 {calc.get('calc_id')}: 입력 {item.get('accn')}이 기준 시각 뒤")
    return problems


# FR-05 요구 문장의 계산식. 계산 기록을 다시 계산할 때(T-05d) 이 정의를 쓴다.
GROWTH_FORMULA = "(이번 − 이전) ÷ |이전|"
RATIO_FORMULA = "분자 ÷ 분모"
VALUE_FORMULA = "XBRL 값"


def recompute(record: dict) -> float | None:
    if record["status"] != "계산됨":
        return None
    vals = [float(i["val"]) for i in record["inputs"]]
    if record["formula"] == GROWTH_FORMULA:
        return (vals[0] - vals[1]) / abs(vals[1])
    if record["formula"] == RATIO_FORMULA:
        return vals[0] / vals[1]
    if record["formula"] == VALUE_FORMULA:
        return vals[0]
    raise AssertionError(f"알 수 없는 계산식: {record['formula']!r}")
