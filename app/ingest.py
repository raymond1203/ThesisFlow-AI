"""공시 등록 (FR-02, FR-10, IF-02). 실제 모드는 SEC에서, 데모 모드는 저장소의 스냅샷에서 같은 형태로 읽는다."""
from __future__ import annotations

import json
from dataclasses import dataclass, field
from datetime import timedelta
from pathlib import Path

from app.calc import ALL_TAGS
from app.sec import (
    TICKERS_URL, SecAccessError, SecClient, archive_url, companyfacts_url, submissions_page_url, submissions_url,
)
from app.text import Chunk, chunk_document
from app.timeutil import epoch_to_utc, sec_acceptance_to_utc, utc_iso

FILING_FIELDS = ("accessionNumber", "form", "filingDate", "reportDate", "acceptanceDateTime", "primaryDocument")
DEMO_TICKERS = ("NVDA", "AMD")
TICKERS_TTL = 3600.0


ARCHIVED = "보관됨"
ARCHIVED_REASON = "다시 등록할 때 수집 범위에서 빠졌지만 이전 분석이 인용해 남김 (검색에서 뺌)"


class RegisterError(Exception):
    def __init__(self, kind: str, message: str) -> None:
        super().__init__(message)
        self.kind = kind
        self.message = message


@dataclass
class DocData:
    accession: str
    form: str
    report_date: str
    acceptance_utc: str | None
    primary: str
    source_url: str
    title: str
    status: str = "등록됨"
    fail_reason: str | None = None
    chunks: list[Chunk] = field(default_factory=list)


@dataclass
class CompanyData:
    cik: int
    ticker: str
    name: str
    filings: list[dict]
    facts: dict
    docs: list[DocData]


def filing_rows(table: dict) -> list[dict]:
    count = len(table.get("accessionNumber", []))
    return [{name: (table.get(name) or [""] * count)[i] for name in FILING_FIELDS} for i in range(count)]


def choose_targets(filings: list[dict]) -> list[dict]:
    """M1: 원본 양식만, 최신 10-K 1건과 최신 10-Q 2건 (H-15, 설계 8절)."""
    ordered = sorted(filings, key=lambda f: f.get("acceptanceDateTime") or "", reverse=True)
    tenk = [f for f in ordered if f["form"] == "10-K"][:1]
    tenq = [f for f in ordered if f["form"] == "10-Q"][:2]
    return tenq + tenk


def metric_facts(companyfacts: dict) -> dict:
    gaap = (companyfacts.get("facts") or {}).get("us-gaap") or {}
    return {"us-gaap": {tag: gaap[tag] for tag in ALL_TAGS if tag in gaap}}


METADATA_NAMES = [("accessionNumber", "문서 ID(accessionNumber)"), ("form", "양식"), ("reportDate", "보고 기간(reportDate)"),
                  ("acceptanceDateTime", "이용 가능 시각(acceptanceDateTime)"), ("primaryDocument", "원문 링크(primaryDocument)")]


def missing_metadata(filing: dict, cik: int, ticker: str) -> list[str]:
    missing = [label for key, label in METADATA_NAMES if not (filing.get(key) or "").strip()]
    if filing.get("acceptanceDateTime") and sec_acceptance_to_utc(filing["acceptanceDateTime"]) is None:
        missing.append("이용 가능 시각(acceptanceDateTime)")
    if not cik:
        missing.append("CIK")
    if not ticker:
        missing.append("티커")
    return missing


def doc_shell(filing: dict, cik: int, ticker: str) -> DocData:
    return DocData(
        accession=filing["accessionNumber"], form=filing["form"], report_date=filing.get("reportDate") or "",
        acceptance_utc=sec_acceptance_to_utc(filing.get("acceptanceDateTime") or ""),
        primary=filing.get("primaryDocument") or "",
        source_url=archive_url(cik, filing["accessionNumber"], filing["primaryDocument"]) if filing.get("primaryDocument") else "",
        title=f"{ticker} {filing['form']} (보고 기간 {filing.get('reportDate') or '?'})",
    )


def fail(doc: DocData, reason: str) -> DocData:
    doc.status, doc.fail_reason, doc.chunks = "등록 실패", reason, []
    return doc


class RealSource:
    def __init__(self, sec: SecClient, clock) -> None:
        self.sec = sec
        self.clock = clock
        self._tickers: tuple[float, dict] | None = None

    def _ticker_table(self) -> dict:
        if self._tickers and self.clock.now() - self._tickers[0] < TICKERS_TTL:
            return self._tickers[1]
        try:
            table = self.sec.get_json(TICKERS_URL)
        except SecAccessError as exc:
            raise RegisterError("sec_access", f"SEC 접근 실패: 티커 목록 ({exc.reason})") from exc
        self._tickers = (self.clock.now(), table)
        return table

    def fetch(self, ticker: str) -> CompanyData:
        entry = next((e for e in self._ticker_table().values() if str(e.get("ticker", "")).upper() == ticker), None)
        if entry is None:
            raise RegisterError("not_found", f"찾을 수 없음: SEC 티커 목록에 {ticker}가 없음")
        cik, name = int(entry["cik_str"]), entry.get("title") or ticker
        try:
            subs = self.sec.get_json(submissions_url(cik))
            filings = filing_rows(subs["filings"]["recent"])
            horizon = utc_iso(epoch_to_utc(self.clock.now()) - timedelta(days=5 * 366))[:10]
            for page in subs["filings"].get("files", []):
                if (page.get("filingTo") or "") >= horizon:
                    filings += filing_rows(self.sec.get_json(submissions_page_url(page["name"])))
        except SecAccessError as exc:
            raise RegisterError("sec_access", f"SEC 접근 실패: 제출 목록(submissions) ({exc.reason})") from exc
        try:
            facts = metric_facts(self.sec.get_json(companyfacts_url(cik)))
        except SecAccessError as exc:
            raise RegisterError("sec_access", f"SEC 접근 실패: 수치(companyfacts) ({exc.reason})") from exc
        docs = []
        for filing in choose_targets(filings):
            doc = doc_shell(filing, cik, ticker)
            missing = missing_metadata(filing, cik, ticker)
            if missing:
                docs.append(fail(doc, "메타데이터 빈 항목: " + ", ".join(missing)))
                continue
            try:
                html = self.sec.get(doc.source_url).text
            except SecAccessError as exc:
                docs.append(fail(doc, f"원문 받기 실패 ({exc.reason})"))
                continue
            doc.chunks = chunk_document(html)
            if not doc.chunks:
                fail(doc, "본문 구간이 0개 (원문에서 글을 찾지 못함)")
            docs.append(doc)
        return CompanyData(cik=cik, ticker=ticker, name=name, filings=filings, facts=facts, docs=docs)


class DemoSource:
    def __init__(self, demo_dir: Path) -> None:
        self.demo_dir = demo_dir

    def fetch(self, ticker: str) -> CompanyData:
        if ticker not in DEMO_TICKERS:
            raise RegisterError("demo_only", "데모 모드에서는 NVDA·AMD만 쓸 수 있음")
        path = self.demo_dir / "sec" / f"{ticker}.json"
        if not path.exists():
            raise RegisterError("demo_missing", f"데모 스냅샷이 없음: demo/sec/{ticker}.json")
        return from_snapshot(json.loads(path.read_text(encoding="utf-8")))


def to_snapshot(data: CompanyData) -> dict:
    used = {item["accn"] for concept in data.facts.get("us-gaap", {}).values()
            for items in concept.get("units", {}).values() for item in items}
    keep = [f for f in data.filings if f["form"] in ("10-K", "10-Q", "10-K/A", "10-Q/A") or f["accessionNumber"] in used]
    return {
        "cik": data.cik, "ticker": data.ticker, "name": data.name,
        "source": "SEC EDGAR submissions, companyfacts, Archives (미국 정부 공개 자료)",
        "filings": keep,
        "documents": [{
            "accession": d.accession, "form": d.form, "reportDate": d.report_date,
            "acceptance_utc": d.acceptance_utc, "primaryDocument": d.primary, "source_url": d.source_url,
            "title": d.title, "status": d.status, "fail_reason": d.fail_reason,
            "passages": [{"seq": i, "section": c.section, "text": c.text} for i, c in enumerate(d.chunks)],
        } for d in data.docs],
        "facts": data.facts,
    }


def from_snapshot(snap: dict) -> CompanyData:
    docs = [DocData(accession=d["accession"], form=d["form"], report_date=d["reportDate"],
                    acceptance_utc=d["acceptance_utc"], primary=d["primaryDocument"], source_url=d["source_url"],
                    title=d["title"], status=d["status"], fail_reason=d["fail_reason"],
                    chunks=[Chunk(section=p["section"], text=p["text"]) for p in d["passages"]])
            for d in snap["documents"]]
    return CompanyData(cik=snap["cik"], ticker=snap["ticker"], name=snap["name"], filings=snap["filings"],
                       facts=snap["facts"], docs=docs)


def passage_id(cik: int, accession: str, seq: int) -> str:
    """합본 제출은 같은 문서 ID를 여러 기업이 쓰므로 구간 ID에 CIK를 넣는다 (D-51 (3), T-02e)."""
    return f"{cik}-{accession}-p{seq:04d}"


class IngestService:
    def __init__(self, db, source, clock, logger) -> None:
        self.db = db
        self.source = source
        self.clock = clock
        self.log = logger

    def register(self, ticker: str) -> dict:
        ticker = (ticker or "").strip().upper()
        if not ticker:
            raise RegisterError("input", "종목(티커)을 넣어 주세요")
        try:
            data = self.source.fetch(ticker)
        except RegisterError as exc:
            self.log.warning("register %s failed: %s", ticker, exc.kind)
            self._record_failure("register", ticker, exc.message)
            raise
        self._store(data)
        ok = sum(1 for d in data.docs if d.status == "등록됨")
        self.log.info("registered %s cik=%s documents=%d registered=%d", ticker, data.cik, len(data.docs), ok)
        return {"cik": data.cik, "ticker": data.ticker, "name": data.name}

    def _record_failure(self, kind: str, target: str, reason: str) -> None:
        with self.db.tx() as c:
            c.execute("INSERT INTO job_failures (at, kind, target, reason) VALUES (?,?,?,?)",
                      (utc_iso(epoch_to_utc(self.clock.now())), kind, target, reason))

    def _store(self, data: CompanyData) -> None:
        acceptance = {f["accessionNumber"]: sec_acceptance_to_utc(f.get("acceptanceDateTime") or "") for f in data.filings}
        now = utc_iso(epoch_to_utc(self.clock.now()))
        targeted = {d.accession for d in data.docs}
        with self.db.tx() as c:
            old = [r[0] for r in c.execute("SELECT accession FROM documents WHERE cik=?", (data.cik,)).fetchall()]
            cited = {r[0] for r in c.execute("SELECT DISTINCT accession FROM citations WHERE cik=?",
                                             (data.cik,)).fetchall()}
            archived = [acc for acc in old if acc in cited and acc not in targeted]
            for acc in old:
                c.execute("DELETE FROM passages_fts WHERE passage_id IN "
                          "(SELECT passage_id FROM passages WHERE cik=? AND accession=?)", (data.cik, acc))
                if acc not in archived:
                    c.execute("DELETE FROM passages WHERE cik=? AND accession=?", (data.cik, acc))
                    c.execute("DELETE FROM documents WHERE cik=? AND accession=?", (data.cik, acc))
            c.executemany("UPDATE documents SET status=?, fail_reason=? WHERE cik=? AND accession=?",
                          [(ARCHIVED, ARCHIVED_REASON, data.cik, acc) for acc in archived])
            for table in ("facts", "filings", "companies"):
                c.execute(f"DELETE FROM {table} WHERE cik=?", (data.cik,))
            c.execute("DELETE FROM companies WHERE ticker=?", (data.ticker,))
            c.execute("INSERT INTO companies (cik, ticker, name, registered_at) VALUES (?,?,?,?)",
                      (data.cik, data.ticker, data.name, now))
            c.executemany(
                "INSERT OR REPLACE INTO filings VALUES (?,?,?,?,?,?,?)",
                [(data.cik, f["accessionNumber"], f["form"], f.get("filingDate"), f.get("reportDate"),
                  acceptance.get(f["accessionNumber"]), f.get("primaryDocument")) for f in data.filings])
            rows = []
            for tag, concept in data.facts.get("us-gaap", {}).items():
                for unit, items in concept.get("units", {}).items():
                    for it in items:
                        rows.append((data.cik, tag, unit, it.get("start"), it["end"], it.get("val"), it["accn"],
                                     it.get("fy"), it.get("fp"), it.get("form"), it.get("frame"), acceptance.get(it["accn"])))
            c.executemany("INSERT INTO facts VALUES (?,?,?,?,?,?,?,?,?,?,?,?)", rows)
            for d in data.docs:
                c.execute("INSERT OR REPLACE INTO documents VALUES (?,?,?,?,?,?,?,?,?,?)",
                          (d.accession, data.cik, data.ticker, d.form, d.report_date, d.acceptance_utc, d.source_url,
                           d.title, d.status, d.fail_reason))
                if d.status != "등록됨":
                    continue
                for seq, chunk in enumerate(d.chunks):
                    pid = passage_id(data.cik, d.accession, seq)
                    c.execute("INSERT INTO passages VALUES (?,?,?,?,?,?)",
                              (pid, data.cik, d.accession, chunk.section, seq, chunk.text))
                    c.execute("INSERT INTO passages_fts (text, passage_id) VALUES (?,?)", (chunk.text, pid))
