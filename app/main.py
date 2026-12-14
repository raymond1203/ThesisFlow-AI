"""웹 Controller (IF-01, 설계 4절·5.1·7.1): 입력 검사, 데모 제한, 분석 흐름, JSON 경로와 화면."""
from __future__ import annotations

import json
import logging
import uuid
from dataclasses import dataclass
from pathlib import Path

from fastapi import Body, FastAPI, Request
from fastapi.responses import HTMLResponse, JSONResponse, StreamingResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates

from app import calc as calc_module
from app.answer import Answer, AnswerFailed, AnswerService, DemoAnswers
from app.calc import CalcService
from app.chat import ChatService
from app import genui
from app.claims import split_claims, verify
from app.clock import SystemClock
from app.db import Database
from app.ingest import DEMO_TICKERS, DemoSource, IngestService, RealSource, RegisterError
from app.search import SearchService
from app.sec import SecClient
from app.timeutil import CutoffFormatError, epoch_to_utc, kst_display, kst_minute, parse_cutoff_kst, utc_iso

HERE = Path(__file__).resolve().parent
DEMO_ONLY = "데모 모드에서는 NVDA·AMD만 쓸 수 있음"
NO_EVIDENCE = "근거를 찾지 못함"
NO_CONVERSATION = "대화를 찾을 수 없음"
STATUS_BY_KIND = {"not_found": 404, "sec_access": 502, "demo_only": 400, "demo_missing": 503, "input": 400}


@dataclass
class Prepared:
    """검사를 마친 질문 하나 (M1 분석과 채팅 턴이 같이 쓴다)."""
    question: str
    question_id: str | None
    tickers: list[str]
    cutoff_utc: str
    cutoff_kst: str
    fixed: dict | None
    companies: list[dict]


@dataclass
class Written:
    records: list
    calcs: list[dict]
    answer: Answer


@dataclass
class Checked:
    analysis_id: str
    genui: genui.GenUI


class InputError(Exception):
    def __init__(self, message: str, missing: list[str] | None = None, status: int = 400) -> None:
        super().__init__(message)
        self.message, self.missing, self.status = message, missing or [], status


def make_logger(path: Path) -> logging.Logger:
    path.parent.mkdir(parents=True, exist_ok=True)
    logger = logging.getLogger(f"thesisflow.{uuid.uuid4().hex[:8]}")
    logger.setLevel(logging.INFO)
    logger.propagate = False
    handler = logging.FileHandler(path, encoding="utf-8")
    handler.setFormatter(logging.Formatter("%(asctime)s %(levelname)s %(message)s"))
    logger.addHandler(handler)
    return logger


def ticker_list(raw) -> list[str]:
    if isinstance(raw, str):
        raw = raw.split(",")
    seen, result = set(), []
    for item in raw or []:
        t = str(item).strip().upper()
        if t and t not in seen:
            seen.add(t)
            result.append(t)
    return result


class App:
    def __init__(self, settings, sec_transport=None, llm=None, clock=None) -> None:
        self.settings = settings
        self.clock = clock or SystemClock()
        logs = settings.data_dir / "logs"
        self.log = make_logger(logs / "app.log")
        self.demo = DemoAnswers(settings.demo_dir)
        if settings.mode == "demo":
            db_path = settings.data_dir / "thesisflow-demo.db"
            db_path.unlink(missing_ok=True)
            self.db = Database(db_path)
            self.ingest = IngestService(self.db, DemoSource(settings.demo_dir), self.clock, self.log)
            self.llm = None
            for ticker in DEMO_TICKERS:
                try:
                    self.ingest.register(ticker)
                except RegisterError as exc:
                    self.log.warning("demo snapshot not loaded: %s", exc.kind)
        else:
            self.db = Database(settings.data_dir / "thesisflow-v2.db")   # M2: 문서·구간 키가 바뀌어 M1 파일과 나눔 (D-51 (3))
            sec = SecClient(settings.sec_user_agent, logs / "sec-requests.jsonl", self.clock, transport=sec_transport)
            self.ingest = IngestService(self.db, RealSource(sec, self.clock), self.clock, self.log)
            if llm is None:
                from app.llm import AnthropicLLM
                llm = AnthropicLLM(settings, self.log)
            self.llm = llm
        self.search = SearchService(self.db)
        self.calcs = CalcService(self.db)
        self.answers = AnswerService(settings, self.llm, self.log)
        self.log.info("app started mode=%s", settings.mode)

    no_evidence_message = NO_EVIDENCE

    @property
    def demo_mode(self) -> bool:
        return self.settings.mode == "demo"

    def now_utc(self):
        return epoch_to_utc(self.clock.now())

    def now_text(self) -> str:
        return utc_iso(self.now_utc())

    def companies(self) -> list[dict]:
        return self.db.all("SELECT cik, ticker, name, registered_at FROM companies ORDER BY ticker")

    def documents(self, cik: int) -> list[dict]:
        docs = self.db.all(
            "SELECT d.*, (SELECT COUNT(*) FROM passages p WHERE p.cik = d.cik AND p.accession = d.accession) AS passage_count "
            "FROM documents d WHERE d.cik=? ORDER BY d.available_at_utc DESC", (cik,))
        for d in docs:
            d["available_at_kst"] = kst_display(d["available_at_utc"]) if d["available_at_utc"] else None
        return docs

    def passage(self, passage_id: str) -> dict | None:
        row = self.db.one(
            "SELECT p.passage_id, p.cik, p.accession, p.section, p.seq, p.text, d.ticker, d.form, d.title, d.report_date, "
            "d.available_at_utc, d.source_url FROM passages p JOIN documents d ON d.cik = p.cik AND d.accession = p.accession "
            "WHERE p.passage_id=?", (passage_id,))
        if row:
            row["available_at_kst"] = kst_display(row["available_at_utc"])
        return row

    def check_cutoff(self, raw) -> tuple[str, str]:
        text = (raw or "").strip()
        try:
            moment = parse_cutoff_kst(text)
        except CutoffFormatError:
            raise InputError(f"기준 시각 형식이 틀림: '{text}'. KST로 YYYY-MM-DD HH:MM 형식(예: 2026-06-30 18:00)으로 넣어 주세요")
        if moment > self.now_utc():
            raise InputError(f"기준 시각이 지금보다 늦음: {text} KST. 지금({kst_minute(self.now_utc())} KST) 이전으로 넣어 주세요")
        return utc_iso(moment), text

    def ensure_companies(self, tickers: list[str]) -> list[dict]:
        if self.demo_mode and any(t not in DEMO_TICKERS for t in tickers):
            raise RegisterError("demo_only", DEMO_ONLY)
        known = {c["ticker"]: c for c in self.companies()}
        result = []
        for t in tickers:
            if t not in known:
                self.ingest.register(t)
                known = {c["ticker"]: c for c in self.companies()}
            result.append(known[t])
        return result

    def comparison(self, body: dict) -> dict:
        tickers = ticker_list(body.get("tickers"))
        missing = [name for name, ok in (("종목", tickers), ("기준 시각", (body.get("cutoff") or "").strip())) if not ok]
        if missing:
            raise InputError("빠진 입력: " + ", ".join(missing), missing)
        cutoff_utc, cutoff_kst = self.check_cutoff(body.get("cutoff"))
        companies = self.ensure_companies(tickers)
        records = self.calcs.compare(companies, cutoff_utc)
        calc_module.store(self.db, records, cutoff_utc, utc_iso(self.now_utc()))
        return {"cutoff_kst": cutoff_kst, "cutoff_utc": cutoff_utc, "calcs": [r.to_dict() for r in records]}

    def prepare(self, body: dict) -> Prepared:
        """입력 검사와 종목 등록 (IF-01, FR-10). 실패는 예외로, 흐름을 열기 전에 알린다 (설계 10.4)."""
        question_id = (body.get("question_id") or "").strip() or None
        fixed = self.demo.question(question_id) if (self.demo_mode and question_id) else None
        question = (body.get("question") or "").strip() or (fixed["question"] if fixed else "")
        tickers = ticker_list(body.get("tickers")) or (fixed["tickers"] if fixed else [])
        missing = [name for name, ok in (("종목", tickers), ("기준 시각", (body.get("cutoff") or "").strip()),
                                         ("질문", question)) if not ok]
        if missing:
            raise InputError("빠진 입력: " + ", ".join(missing), missing)
        cutoff_utc, cutoff_kst = self.check_cutoff(body.get("cutoff"))
        if self.demo_mode:
            if any(t not in DEMO_TICKERS for t in tickers):
                raise InputError(DEMO_ONLY)
            if fixed is None:
                raise InputError("데모 모드에서는 고정 질문 3개 가운데서 고릅니다")
            if cutoff_kst not in fixed["cutoffs"]:
                raise InputError("데모 모드의 기준 시각은 그 질문을 녹화한 3개 가운데서 고릅니다: " + ", ".join(fixed["cutoffs"]))
            if question != fixed["question"]:
                raise InputError("데모 모드에서는 고정 질문의 글을 바꿀 수 없습니다: " + fixed["question"])
            tickers = fixed["tickers"]
        companies = self.ensure_companies(tickers)
        return Prepared(question, question_id, tickers, cutoff_utc, cutoff_kst, fixed, companies)

    def find(self, prep: Prepared) -> tuple[str, object]:
        """검색 단계: (실제) 검색어 변환 → 기준 시각 이전 구간 검색. 변환 실패는 AnswerFailed."""
        keywords = prep.fixed["keywords"] if self.demo_mode else self.answers.keywords(prep.question)
        return keywords, self.search.search(keywords, prep.tickers, prep.cutoff_utc)

    def write(self, prep: Prepared, found, history: list[dict] | None = None) -> Written:
        """답 쓰기 단계: 계산 → 답 생성(실제) 또는 녹화 재생(데모). 생성 실패는 AnswerFailed."""
        records = self.calcs.compare(prep.companies, prep.cutoff_utc)
        calcs = [r.to_dict() for r in records]
        if self.demo_mode:
            try:
                answer = self.demo.replay(prep.fixed["id"], prep.cutoff_kst)
            except FileNotFoundError:
                raise InputError("이 질문·기준 시각의 녹화가 없음", status=503)
        else:
            answer = self.answers.answer(prep.question, found.passages, calcs, history)
        return Written(records, calcs, answer)

    def check(self, prep: Prepared, keywords: str, found, written: Written) -> Checked:
        """검사 단계: 생성형 UI 블록 떼기·검사 → 주장 나누기 → 인용·수치 검사 → 저장 (설계 10.4·10.5)."""
        extracted = genui.extract(written.answer.blocks)
        ui = genui.review(extracted, written.calcs, written.answer.recorded_calc_table, demo=self.demo_mode)
        claims = split_claims(extracted.blocks)
        report = verify(claims, self.passage, prep.cutoff_utc, written.calcs)
        analysis_id = uuid.uuid4().hex[:12]
        now = self.now_text()
        with self.db.tx() as c:
            c.execute("INSERT INTO analysis_requests VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?)",
                      (analysis_id, now, self.settings.mode, ",".join(prep.tickers), prep.cutoff_utc, prep.cutoff_kst,
                       prep.question, prep.question_id, keywords, written.answer.model, found.documents_searched,
                       written.answer.recorded_cutoff_kst, json.dumps(report.to_dict(), ensure_ascii=False)))
            for claim in claims:
                claim_id = f"{analysis_id}-c{claim.seq}"
                c.execute("INSERT INTO claims VALUES (?,?,?,?,?,?)",
                          (claim_id, analysis_id, claim.seq, claim.kind, claim.text, claim.status))
                for i, cit in enumerate(claim.citations):
                    cited = self.passage(cit.passage_id)
                    c.execute("INSERT INTO citations VALUES (?,?,?,?,?,?)",
                              (f"{claim_id}-{i}", claim_id, cited["cik"], cited["accession"], cit.passage_id,
                               cit.cited_text))
        calc_module.store(self.db, written.records, prep.cutoff_utc, now, analysis_id)
        self.log.info("analysis %s stored claims=%d removed_citations=%d replaced_numbers=%d genui=%s",
                      analysis_id, len(claims), report.removed_citations, report.replaced_numbers,
                      "shown" if ui.program else (f"dropped:{ui.dropped}" if ui.dropped else "none"))
        return Checked(analysis_id, ui)

    def no_evidence(self, prep: Prepared, keywords: str, found) -> dict:
        return {"status": "no_evidence", "message": NO_EVIDENCE, "claims": [], "keywords": keywords,
                "documents_searched": found.documents_searched, "cutoff_kst": prep.cutoff_kst,
                "cutoff_utc": prep.cutoff_utc, "tickers": prep.tickers}

    def analyze(self, body: dict) -> tuple[int, dict]:
        """M1 `/api/analyses`: 단계 함수를 차례로 부른다. 응답 계약은 M1 그대로다."""
        prep = self.prepare(body)
        try:
            keywords, found = self.find(prep)
        except AnswerFailed as exc:
            return self.failed(prep.question, "검색어 변환", exc.reason)
        if not found.passages:
            return 200, self.no_evidence(prep, keywords, found)
        try:
            written = self.write(prep, found)
        except AnswerFailed as exc:
            return self.failed(prep.question, "답 생성", exc.reason)
        checked = self.check(prep, keywords, found, written)
        return 200, {"status": "ok", **self.load_analysis(checked.analysis_id)}

    def record_failure(self, question: str, stage: str, reason: str) -> str:
        """IF-03: 실패를 job_failures에 남기고 화면에 보일 문구를 돌려준다."""
        with self.db.tx() as c:
            c.execute("INSERT INTO job_failures (at, kind, target, reason) VALUES (?,?,?,?)",
                      (self.now_text(), f"llm:{stage}", question[:200], reason))
        self.log.warning("analysis failed at %s: %s", stage, reason)
        return f"{stage} 실패: {reason}. 1회 다시 요청했지만 실패해 답을 저장하지 않음"

    def failed(self, question: str, stage: str, reason: str) -> tuple[int, dict]:
        message = self.record_failure(question, stage, reason)
        return 502, {"status": "failed", "error": message, "stage": stage, "reason": reason}

    def load_analysis(self, analysis_id: str) -> dict | None:
        row = self.db.one("SELECT * FROM analysis_requests WHERE analysis_id=?", (analysis_id,))
        if not row:
            return None
        claims = self.db.all("SELECT * FROM claims WHERE analysis_id=? ORDER BY seq", (analysis_id,))
        for claim in claims:
            cites = self.db.all("SELECT * FROM citations WHERE claim_id=? ORDER BY citation_id", (claim["claim_id"],))
            claim["citations"] = []
            for cit in cites:
                p = self.passage(cit["passage_id"])
                claim["citations"].append({"passage_id": cit["passage_id"], "accession": cit["accession"],
                                           "cited_text": cit["cited_text"], "title": p["title"],
                                           "section": p["section"], "source_url": p["source_url"],
                                           "available_at_kst": p["available_at_kst"]})
        calcs = self.db.all("SELECT calc_id FROM calc_records WHERE analysis_id=? ORDER BY rowid", (analysis_id,))
        return {"analysis_id": analysis_id, "mode": row["mode"], "model": row["model"], "question": row["question"],
                "question_id": row["question_id"], "keywords": row["keywords"], "tickers": row["tickers"].split(","),
                "cutoff_kst": row["cutoff_kst"], "cutoff_utc": row["cutoff_utc"],
                "recorded_cutoff_kst": row["recorded_cutoff_kst"], "documents_searched": row["documents_searched"],
                "created_at": row["created_at"], "verifier": json.loads(row["verifier"]), "claims": claims,
                "calcs": [calc_module.load(self.db, c["calc_id"]) for c in calcs]}


def error(status: int, message: str, **extra) -> JSONResponse:
    return JSONResponse({"error": message, **extra}, status_code=status)


def create_app(settings, *, sec_transport=None, llm=None, clock=None) -> FastAPI:
    core = App(settings, sec_transport=sec_transport, llm=llm, clock=clock)
    chat = ChatService(core)
    api = FastAPI(title="ThesisFlow AI")
    api.state.core = core
    templates = Jinja2Templates(directory=str(HERE / "templates"))
    api.mount("/static", StaticFiles(directory=str(HERE / "static")), name="static")

    @api.exception_handler(InputError)
    def _input(_: Request, exc: InputError):
        return error(exc.status, exc.message, missing=exc.missing)

    @api.exception_handler(RegisterError)
    def _register(_: Request, exc: RegisterError):
        return error(STATUS_BY_KIND.get(exc.kind, 400), exc.message, kind=exc.kind)

    @api.get("/", response_class=HTMLResponse)
    def index(request: Request):
        return templates.TemplateResponse(request, "index.html", {
            "mode": settings.mode, "missing": settings.missing, "model": settings.model})

    @api.get("/api/status")
    def status():
        return {"mode": settings.mode, "missing": settings.missing, "model": settings.model}

    @api.get("/api/demo/questions")
    def demo_questions():
        if not core.demo_mode:
            return []
        return [{"id": q["id"], "question": q["question"], "tickers": q["tickers"], "cutoffs": q["cutoffs"]}
                for q in core.demo.questions()]

    @api.get("/api/companies")
    def companies():
        return core.companies()

    @api.post("/api/companies")
    def register(body: dict = Body(default={})):
        ticker = (body.get("ticker") or "").strip().upper()
        if core.demo_mode and ticker not in DEMO_TICKERS:
            raise RegisterError("demo_only", DEMO_ONLY)
        company = core.ingest.register(ticker)
        return {"company": company, "documents": core.documents(company["cik"])}

    @api.get("/api/companies/{cik}/documents")
    def documents(cik: int):
        return core.documents(cik)

    @api.get("/api/search")
    def search(q: str = "", tickers: str = "", cutoff: str = ""):
        names = ticker_list(tickers)
        if not names:
            raise InputError("빠진 입력: 종목", ["종목"])
        cutoff_utc, cutoff_kst = core.check_cutoff(cutoff)
        found = core.search.search(q, names, cutoff_utc)
        for p in found.passages:
            p["available_at_kst"] = kst_display(p["available_at_utc"])
        return {"passages": found.passages, "documents_searched": found.documents_searched,
                "searched_accessions": found.searched_accessions, "cutoff_kst": cutoff_kst, "cutoff_utc": cutoff_utc}

    @api.post("/api/analyses")
    def analyses(body: dict = Body(default={})):
        status_code, payload = core.analyze(body)
        return JSONResponse(payload, status_code=status_code)

    @api.get("/api/analyses")
    def list_analyses():
        return core.db.all("SELECT analysis_id, created_at, mode, tickers, cutoff_kst, question, model "
                           "FROM analysis_requests ORDER BY created_at DESC")

    @api.get("/api/analyses/{analysis_id}")
    def get_analysis(analysis_id: str):
        found = core.load_analysis(analysis_id)
        return found if found else error(404, "분석을 찾을 수 없음")

    @api.get("/api/passages/{passage_id}")
    def passage(passage_id: str):
        found = core.passage(passage_id)
        return found if found else error(404, "구간을 찾을 수 없음")

    @api.post("/api/comparisons")
    def comparisons(body: dict = Body(default={})):
        return core.comparison(body)

    @api.get("/api/calcs/{calc_id}")
    def get_calc(calc_id: str):
        found = calc_module.load(core.db, calc_id)
        return found if found else error(404, "계산 기록을 찾을 수 없음")

    @api.post("/api/chat/conversations")
    def new_conversation():
        return chat.create()

    @api.get("/api/chat/conversations/{conversation_id}")
    def get_conversation(conversation_id: str):
        found = chat.conversation(conversation_id)
        return found if found else error(404, NO_CONVERSATION, kind="conversation")

    @api.post("/api/chat/conversations/{conversation_id}/turns")
    def add_turn(conversation_id: str, body: dict = Body(default={})):
        if not chat.exists(conversation_id):
            return error(404, NO_CONVERSATION, kind="conversation")
        prep = core.prepare(body)
        lines = (json.dumps(event, ensure_ascii=False) + "\n" for event in chat.stream(conversation_id, prep))
        return StreamingResponse(lines, media_type="application/x-ndjson", headers={"Cache-Control": "no-store"})

    return api
