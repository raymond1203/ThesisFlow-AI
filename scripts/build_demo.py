"""데모 스냅샷 만들기 (FR-09, 설계 9절 H-13, D-39).

  uv run python scripts/build_demo.py sec      # SEC에서 NVDA·AMD를 받아 demo/sec/*.json (Claude 호출 없음)
  uv run python scripts/build_demo.py plan     # 질문별 데모 기준 시각과 검색 결과 수 확인 (호출 없음)
  uv run python scripts/build_demo.py record   # 고정 질문 3개 × 기준 시각 3개 = Claude 답 생성 9회를 녹화

.env의 ANTHROPIC_API_KEY와 SEC_USER_AGENT가 있어야 한다. 녹화 한 차례는 9회(다시 요청 포함, M1 D-39, M2 D-68)를 넘기지 않는다.
이미 있는 녹화 파일은 건너뛰므로, 다시 녹화하려면 옛 파일을 먼저 치운다 (M2 재녹화 D-73·D-74).
"""
from __future__ import annotations

import json
import sys
import tempfile
from datetime import datetime, timedelta, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from app.answer import AnswerService, recording_name  # noqa: E402
from app.genui import recorded_table  # noqa: E402
from app.calc import CalcService  # noqa: E402
from app.clock import SystemClock  # noqa: E402
from app.config import load_settings_from_env  # noqa: E402
from app.db import Database  # noqa: E402
from app.ingest import DEMO_TICKERS, DemoSource, IngestService, RealSource, to_snapshot  # noqa: E402
from app.main import make_logger  # noqa: E402
from app.search import SearchService  # noqa: E402
from app.sec import SecClient  # noqa: E402
from app.timeutil import KST, kst_minute, parse_cutoff_kst, parse_utc, utc_iso  # noqa: E402

DEMO = ROOT / "demo"
RECORDING_BUDGET = 9   # 녹화 한 차례의 한도 (M1: D-39, M2 재녹화: D-50·D-68)
ROUND = "M2"           # M2 재녹화: M1 녹화 시작 시각을 기준 시각의 바탕으로 그대로 쓰고 답만 다시 녹화한다 (D-74)

QUESTIONS = [
    {"id": "q1", "tickers": ["NVDA"],
     "question": "NVIDIA 공시는 데이터센터 매출이 늘어난 까닭으로 무엇을 드는가?",
     "keywords": "data center revenue increase demand compute networking customers growth"},
    {"id": "q2", "tickers": ["NVDA", "AMD"],
     "question": "NVIDIA와 AMD의 매출 성장과 영업이익률을 공시 근거로 비교하면?",
     "keywords": "revenue growth gross margin operating income operating expenses increase"},
    {"id": "q3", "tickers": ["AMD"],
     "question": "AMD 공시가 밝히는 공급망·생산 관련 위험은 무엇인가?",
     "keywords": "supply chain manufacturing third-party foundry wafer capacity risk"},
]


class Budget:
    def __init__(self, inner, limit: int) -> None:
        self.inner, self.limit, self.used = inner, limit, 0

    def create(self, purpose: str, **params):
        if self.used >= self.limit:
            raise SystemExit(f"Claude 호출 한도 {self.limit}회에 닿아 멈춤 (D-39). 사람에게 물을 것")
        self.used += 1
        return self.inner.create(purpose, **params)


def ceil_minute(moment: datetime) -> datetime:
    floor = moment.replace(second=0, microsecond=0)
    return floor if floor == moment else floor + timedelta(minutes=1)


def cutoffs_for(question: dict, started_utc: datetime) -> list[str]:
    latest = max(parse_utc(f["acceptanceDateTime"])
                 for t in question["tickers"]
                 for f in json.loads((DEMO / "sec" / f"{t}.json").read_text(encoding="utf-8"))["filings"]
                 if f["form"] == "10-Q")
    up = ceil_minute(latest)
    return [kst_minute(up - timedelta(minutes=1)), kst_minute(up), kst_minute(started_utc.replace(second=0, microsecond=0))]


def build_sec() -> None:
    settings = load_settings_from_env()
    assert settings.sec_user_agent, "SEC_USER_AGENT가 .env에 없음"
    clock = SystemClock()
    sec = SecClient(settings.sec_user_agent, settings.data_dir / "logs" / "sec-requests.jsonl", clock)
    source = RealSource(sec, clock)
    (DEMO / "sec").mkdir(parents=True, exist_ok=True)
    for ticker in DEMO_TICKERS:
        data = source.fetch(ticker)
        snap = to_snapshot(data)
        snap["fetched_at_utc"] = utc_iso(datetime.now(timezone.utc))
        path = DEMO / "sec" / f"{ticker}.json"
        path.write_bytes(json.dumps(snap, ensure_ascii=False, indent=1).encode("utf-8"))
        docs = ", ".join(f"{d.form} {d.report_date} {d.status} {len(d.chunks)}구간" for d in data.docs)
        print(f"{ticker}: {path.stat().st_size // 1024} KB, {docs}")


def demo_services(llm=None):
    settings = load_settings_from_env()
    tmp = Path(tempfile.mkdtemp())
    log = make_logger(settings.data_dir / "logs" / "app.log")
    db = Database(tmp / "demo-build.db")
    ingest = IngestService(db, DemoSource(DEMO), SystemClock(), log)
    for ticker in DEMO_TICKERS:
        ingest.register(ticker)
    companies = {c["ticker"]: c for c in db.all("SELECT * FROM companies")}
    return settings, SearchService(db), CalcService(db), AnswerService(settings, llm, log), companies


def plan(started_utc: datetime) -> list[dict]:
    _, search, calcs, _, companies = demo_services()
    planned = []
    for q in QUESTIONS:
        q = {**q, "cutoffs": cutoffs_for(q, started_utc)}
        for cutoff in q["cutoffs"]:
            cutoff_utc = utc_iso(parse_cutoff_kst(cutoff))
            found = search.search(q["keywords"], q["tickers"], cutoff_utc)
            records = calcs.compare([companies[t] for t in q["tickers"]], cutoff_utc)
            print(f"{q['id']} {cutoff} KST: 문서 {found.documents_searched}건, 구간 {len(found.passages)}개, "
                  f"계산됨 {sum(r.status == '계산됨' for r in records)}개")
        planned.append(q)
    return planned


SESSION = ROOT / "data" / "demo-recording-session.json"


def record() -> None:
    """녹화 시작 시각을 data/에 남겨, 중간에 멈추면 같은 기준 시각으로 남은 녹화만 이어서 한다."""
    if SESSION.exists():
        started = parse_utc(json.loads(SESSION.read_text(encoding="utf-8"))["recording_started_at_utc"])
        print(f"기준 시각의 바탕(녹화 시작 시각): {utc_iso(started)}")
    else:
        started = datetime.now(timezone.utc)
        SESSION.parent.mkdir(parents=True, exist_ok=True)
        SESSION.write_bytes(json.dumps({"recording_started_at_utc": utc_iso(started)}).encode("utf-8"))
    session = json.loads(SESSION.read_text(encoding="utf-8"))
    round_started = session.setdefault(f"round_started_{ROUND}", utc_iso(datetime.now(timezone.utc)))
    SESSION.write_bytes(json.dumps(session).encode("utf-8"))
    planned = plan(started)
    (DEMO / "questions.json").write_bytes(json.dumps(planned, ensure_ascii=False, indent=1).encode("utf-8"))
    settings = load_settings_from_env()
    assert settings.mode == "real", f"실제 모드 설정이 없음: {settings.missing}"
    from app.llm import AnthropicLLM

    log = make_logger(settings.data_dir / "logs" / "app.log")
    llm = Budget(AnthropicLLM(settings, log, timeout=300.0), RECORDING_BUDGET - recorded_calls())
    settings, search, calcs, answers, companies = demo_services(llm)
    (DEMO / "recordings").mkdir(parents=True, exist_ok=True)
    for q in planned:
        for cutoff in q["cutoffs"]:
            path = DEMO / "recordings" / recording_name(q["id"], cutoff)
            if path.exists():
                print(f"있음 {path.name}")
                continue
            cutoff_utc = utc_iso(parse_cutoff_kst(cutoff))
            found = search.search(q["keywords"], q["tickers"], cutoff_utc)
            records = [r.to_dict() for r in calcs.compare([companies[t] for t in q["tickers"]], cutoff_utc)]
            try:
                answer = answers.answer(q["question"], found.passages, records)
            finally:
                add_recorded_calls(llm.used)
                llm.limit -= llm.used
                llm.used = 0
            data = {
                "question_id": q["id"], "question": q["question"], "tickers": q["tickers"], "keywords": q["keywords"],
                "cutoff_kst": cutoff, "cutoff_utc": cutoff_utc, "model": answer.model,
                "recording_started_at_utc": utc_iso(started), "recorded_at_utc": utc_iso(datetime.now(timezone.utc)),
                "round": ROUND, "round_started_at_utc": round_started,
                "passages_sent": [p["passage_id"] for p in found.passages],
                "calc_table": recorded_table(records),
                "blocks": [{"text": b.text, "citations": [{"cited_text": c.cited_text, "source": c.source}
                                                          for c in b.citations]} for b in answer.blocks],
            }
            path.write_bytes(json.dumps(data, ensure_ascii=False, indent=1).encode("utf-8"))
            print(f"녹화 {path.name}: 블록 {len(answer.blocks)}개, 모델 {answer.model}, 누적 호출 {recorded_calls()}회")
    print(f"끝. {ROUND} 녹화 Claude 호출 누적 {recorded_calls()}회 / 한도 {RECORDING_BUDGET}회")


def recorded_calls() -> int:
    return json.loads(SESSION.read_text(encoding="utf-8")).get(f"calls_{ROUND}", 0) if SESSION.exists() else 0


def add_recorded_calls(n: int) -> None:
    data = json.loads(SESSION.read_text(encoding="utf-8"))
    data[f"calls_{ROUND}"] = data.get(f"calls_{ROUND}", 0) + n
    SESSION.write_bytes(json.dumps(data).encode("utf-8"))


if __name__ == "__main__":
    step = sys.argv[1] if len(sys.argv) > 1 else ""
    if step == "sec":
        build_sec()
    elif step == "plan":
        plan(datetime.now(timezone.utc))
    elif step == "record":
        record()
    else:
        print(__doc__)
