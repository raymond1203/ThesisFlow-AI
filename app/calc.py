"""계산 모듈 (FR-05, IF-04, NFR-07): 같은 단위·같은 기간끼리만, 아니면 사유와 함께 보류. 계산 기록을 남긴다."""
from __future__ import annotations

import json
import uuid
from dataclasses import asdict, dataclass, field
from datetime import date

METRICS = {
    "매출": ["Revenues", "RevenueFromContractWithCustomerExcludingAssessedTax", "SalesRevenueNet",
            "RevenueFromContractWithCustomerIncludingAssessedTax"],
    "영업이익": ["OperatingIncomeLoss"],
    "순이익": ["NetIncomeLoss"],
    "설비투자": ["PaymentsToAcquirePropertyPlantAndEquipment", "PaymentsToAcquireProductiveAssets"],
}
ALL_TAGS = [tag for tags in METRICS.values() for tag in tags]
MARGINS = {"영업이익률": "영업이익", "순이익률": "순이익"}
QUARTERLY_METRICS = ("매출", "영업이익", "순이익")

GROWTH_FORMULA = "(이번 − 이전) ÷ |이전|"
RATIO_FORMULA = "분자 ÷ 분모"
VALUE_FORMULA = "XBRL 값"


@dataclass(frozen=True)
class Value:
    tag: str
    val: float | None
    unit: str
    start: str | None
    end: str
    accn: str
    fy: int | None
    fp: str | None
    frame: str | None
    available_at: str | None


@dataclass
class CalcRecord:
    metric: str
    formula: str
    unit: str
    inputs: list[dict]
    status: str
    result: float | None = None
    reason: str | None = None
    display: str | None = None
    company: str | None = None
    view: str | None = None
    period: str | None = None
    calc_id: str = field(default_factory=lambda: uuid.uuid4().hex[:12])

    def to_dict(self) -> dict:
        return asdict(self)


def input_of(v: Value) -> dict:
    return {"tag": v.tag, "val": v.val, "unit": v.unit, "start": v.start, "end": v.end, "accn": v.accn,
            "fy": v.fy, "fp": v.fp, "frame": v.frame, "available_at_utc": v.available_at}


def days(v: Value) -> int | None:
    if not v.start:
        return None
    return (date.fromisoformat(v.end) - date.fromisoformat(v.start)).days


def duration_class(v: Value) -> str:
    d = days(v)
    if d is None:
        return "시점"
    if 80 <= d <= 100:
        return "분기"
    if 350 <= d <= 380:
        return "연간"
    return f"{d}일"


def hold(metric: str, formula: str, unit: str, values: list[Value | None], reason: str) -> CalcRecord:
    usable = [input_of(v) for v in values if v is not None and v.available_at is not None]
    return CalcRecord(metric=metric, formula=formula, unit=unit, inputs=usable, status="보류", reason=reason)


def missing_reason(values: list[Value | None]) -> str | None:
    if any(v is None or v.val is None for v in values):
        return "값 없음"
    if any(v.available_at is None for v in values):
        return "값 없음: 접수 시각 미확인 (제출 목록에서 그 accn을 찾지 못함)"
    return None


def percent(x: float) -> str:
    return f"{x * 100:.1f}%"


def money(x: float, unit: str) -> str:
    if unit != "USD":
        return f"{x:,.0f} {unit}"
    sign = "-" if x < 0 else ""
    a = abs(x)
    if a >= 1e9:
        return f"{sign}${a / 1e9:,.1f} billion"
    if a >= 1e6:
        return f"{sign}${a / 1e6:,.1f} million"
    return f"{sign}${a:,.0f}"


def value_record(metric: str, v: Value | None) -> CalcRecord:
    reason = missing_reason([v])
    if reason:
        return hold(metric, VALUE_FORMULA, v.unit if v else "", [v], reason)
    return CalcRecord(metric=metric, formula=VALUE_FORMULA, unit=v.unit, inputs=[input_of(v)], status="계산됨",
                      result=v.val, display=money(v.val, v.unit))


def growth(cur: Value | None, prev: Value | None, metric: str = "증가율") -> CalcRecord:
    reason = missing_reason([cur, prev])
    if reason:
        return hold(metric, GROWTH_FORMULA, "비율", [cur, prev], reason)
    if cur.unit != prev.unit:
        return hold(metric, GROWTH_FORMULA, "비율", [cur, prev], f"단위 불일치 ({cur.unit} ≠ {prev.unit})")
    if duration_class(cur) != duration_class(prev):
        return hold(metric, GROWTH_FORMULA, "비율", [cur, prev],
                    f"기간 불일치 ({duration_class(cur)} ≠ {duration_class(prev)})")
    if prev.val == 0:
        return hold(metric, GROWTH_FORMULA, "비율", [cur, prev], "이전 값이 0 (0으로 나눔)")
    result = (cur.val - prev.val) / abs(prev.val)
    return CalcRecord(metric=metric, formula=GROWTH_FORMULA, unit="비율", inputs=[input_of(cur), input_of(prev)],
                      status="계산됨", result=result, display=percent(result))


def ratio(numerator: Value | None, denominator: Value | None, metric: str = "비율") -> CalcRecord:
    reason = missing_reason([numerator, denominator])
    if reason:
        return hold(metric, RATIO_FORMULA, "비율", [numerator, denominator], reason)
    if numerator.unit != denominator.unit:
        return hold(metric, RATIO_FORMULA, "비율", [numerator, denominator],
                    f"단위 불일치 ({numerator.unit} ≠ {denominator.unit})")
    if (numerator.start, numerator.end) != (denominator.start, denominator.end):
        return hold(metric, RATIO_FORMULA, "비율", [numerator, denominator], "기간 불일치 (분자와 분모의 기간이 다름)")
    if denominator.val == 0:
        return hold(metric, RATIO_FORMULA, "비율", [numerator, denominator], "분모가 0 (0으로 나눔)")
    result = numerator.val / denominator.val
    return CalcRecord(metric=metric, formula=RATIO_FORMULA, unit="비율",
                      inputs=[input_of(numerator), input_of(denominator)], status="계산됨", result=result,
                      display=percent(result))


def cross_value(v: Value | None, metric: str = "값") -> CalcRecord:
    record = value_record(metric, v)
    if record.status == "계산됨" and not v.frame:
        return hold(metric, VALUE_FORMULA, v.unit, [v], "frame 없음 (기업 간 비교는 SEC frame 기준)")
    return record


class CalcService:
    """기준 시각 이전 수치만 골라 비교표를 만든다 (FR-03, FR-05)."""

    def __init__(self, db) -> None:
        self.db = db

    def _values(self, cik: int, cutoff_utc: str) -> dict[str, list[Value]]:
        rows = self.db.all("SELECT * FROM facts WHERE cik=? AND unit='USD'", (cik,))
        report_dates = {r["accession"]: r["report_date"] for r in
                        self.db.all("SELECT accession, report_date FROM filings WHERE cik=?", (cik,))}
        by_metric: dict[str, list[Value]] = {}
        for metric, tags in METRICS.items():
            best: list[Value] = []
            for tag in tags:
                groups: dict[tuple, list[dict]] = {}
                for r in rows:
                    if r["tag"] == tag and r["available_at_utc"] and r["available_at_utc"] <= cutoff_utc:
                        groups.setdefault((r["start"], r["end"]), []).append(r)
                if not groups:
                    continue
                picked = [self._pick(g, report_dates) for g in groups.values()]
                if not best or max(v.end for v in picked) > max(v.end for v in best):
                    best = picked
            by_metric[metric] = best
        return by_metric

    @staticmethod
    def _pick(group: list[dict], report_dates: dict) -> Value:
        latest = max(group, key=lambda r: (r["available_at_utc"], r["accn"]))
        frame = latest["frame"] or next((r["frame"] for r in group if r["frame"]), None)
        own = next((r for r in group if report_dates.get(r["accn"]) == r["end"]), None)
        fy, fp = (own["fy"], own["fp"]) if own else (None, None)
        return Value(tag=latest["tag"], val=latest["val"], unit=latest["unit"], start=latest["start"], end=latest["end"],
                     accn=latest["accn"], fy=fy, fp=fp, frame=frame, available_at=latest["available_at_utc"])

    def compare(self, companies: list[dict], cutoff_utc: str) -> list[CalcRecord]:
        records: list[CalcRecord] = []
        annual_by_company = {}
        for company in companies:
            ticker = company["ticker"]
            values = self._values(company["cik"], cutoff_utc)
            annual = {m: sorted([v for v in vs if duration_class(v) == "연간"], key=lambda v: v.end)
                      for m, vs in values.items()}
            annual_by_company[ticker] = annual
            years = sorted({v.end for v in annual["매출"]})[-3:] or sorted(
                {v.end for vs in annual.values() for v in vs})[-3:]
            for metric in METRICS:
                by_end = {v.end: v for v in annual[metric]}
                for i, end in enumerate(years):
                    cur = by_end.get(end)
                    records.append(self._tag(value_record(metric, cur), ticker, "추이", label(cur, end)))
                    if i > 0:
                        prev = by_end.get(years[i - 1])
                        records.append(self._tag(growth(cur, prev, f"{metric} 증가율"), ticker, "추이", label(cur, end)))
                    elif cur is not None:
                        prev = year_before(annual[metric], cur)
                        if prev is not None:
                            records.append(self._tag(growth(cur, prev, f"{metric} 증가율"), ticker, "추이", label(cur, end)))
            for margin, metric in MARGINS.items():
                rev = {v.end: v for v in annual["매출"]}
                num = {v.end: v for v in annual[metric]}
                for end in years:
                    records.append(self._tag(ratio(num.get(end), rev.get(end), margin), ticker, "추이",
                                             label(rev.get(end), end)))
            for metric in QUARTERLY_METRICS:
                quarters = sorted([v for v in values[metric] if duration_class(v) == "분기"], key=lambda v: v.end)
                for cur in quarters[-2:]:
                    records.append(self._tag(value_record(metric, cur), ticker, "분기", label(cur, cur.end)))
                    prev = year_before(quarters, cur)
                    if prev is not None:
                        records.append(self._tag(growth(cur, prev, f"{metric} 전년 같은 분기 대비"), ticker, "분기",
                                                 label(cur, cur.end)))
        if len(companies) > 1:
            for metric in METRICS:
                for company in companies:
                    for v in annual_by_company[company["ticker"]][metric][-2:]:
                        records.append(self._tag(cross_value(v, metric), company["ticker"], "기업 간",
                                                 v.frame or "(frame 없음)"))
        return records

    @staticmethod
    def _tag(record: CalcRecord, company: str, view: str, period: str) -> CalcRecord:
        record.company, record.view, record.period = company, view, period
        return record


def label(v: Value | None, end: str) -> str:
    if v is not None and v.fy and v.fp:
        return f"FY{v.fy}" if v.fp == "FY" else f"FY{v.fy} {v.fp}"
    return f"{end} 끝"


def year_before(values: list[Value], cur: Value) -> Value | None:
    target = date.fromisoformat(cur.end)
    for v in values:
        gap = (target - date.fromisoformat(v.end)).days
        if 350 <= gap <= 380 and duration_class(v) == duration_class(cur):
            return v
    return None


def store(db, records: list[CalcRecord], cutoff_utc: str, created_at: str, analysis_id: str | None = None) -> None:
    with db.tx() as c:
        c.executemany(
            "INSERT INTO calc_records VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)",
            [(r.calc_id, analysis_id, created_at, cutoff_utc, r.company, r.view, r.metric, r.period,
              json.dumps(r.inputs, ensure_ascii=False), r.formula, r.unit, r.result, r.status, r.reason, r.display)
             for r in records])


def load(db, calc_id: str) -> dict | None:
    row = db.one("SELECT * FROM calc_records WHERE calc_id=?", (calc_id,))
    if row:
        row["inputs"] = json.loads(row["inputs"])
    return row
