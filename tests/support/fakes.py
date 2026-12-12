"""시험용 측정 도구: 가짜 SEC, 가짜 Claude, 가짜 시계, 네트워크 차단, 고정 자료 싣기.

판정 규칙(기대 결과)은 여기 두지 않는다. 그것은 tests/oracle/judge.py와 각 오라클 파일에 있다.
"""
from __future__ import annotations

import copy
import json
import socket
import time
from dataclasses import dataclass, field
from pathlib import Path
from typing import Callable

import httpx
from fastapi.testclient import TestClient

from app.config import load_settings
from app.llm import Citation, LLMResponse, LLMTimeout, TextBlock
from app.main import create_app

FIXTURES = Path(__file__).resolve().parents[1] / "oracle" / "fixtures"

TEST_KEY = "test-anthropic-key-0000-not-real-7f3a"
TEST_UA = "Example Research Lab research-desk@example.com"

TICKERS_URL = "https://www.sec.gov/files/company_tickers.json"


def submissions_url(cik: int) -> str:
    return f"https://data.sec.gov/submissions/CIK{cik:010d}.json"


def companyfacts_url(cik: int) -> str:
    return f"https://data.sec.gov/api/xbrl/companyfacts/CIK{cik:010d}.json"


def archive_url(cik: int, accession: str, primary: str) -> str:
    return f"https://www.sec.gov/Archives/edgar/data/{cik}/{accession.replace('-', '')}/{primary}"


# ---------- 고정 자료 ----------


def company_payloads(name: str = "testco") -> dict:
    """tests/oracle/fixtures/<name>/ 를 고칠 수 있는 사본으로 읽는다."""
    base = FIXTURES / name
    payload = {
        "meta": json.loads((base / "meta.json").read_text(encoding="utf-8")),
        "submissions": json.loads((base / "submissions.json").read_text(encoding="utf-8")),
        "companyfacts": json.loads((base / "companyfacts.json").read_text(encoding="utf-8")),
        "html": {p.name: p.read_text(encoding="utf-8") for p in base.glob("*.htm")},
    }
    return copy.deepcopy(payload)


def filing_index(payload: dict, accession: str) -> int:
    return payload["submissions"]["filings"]["recent"]["accessionNumber"].index(accession)


def set_filing(payload: dict, accession: str, **fields) -> None:
    recent = payload["submissions"]["filings"]["recent"]
    i = filing_index(payload, accession)
    for key, value in fields.items():
        recent[key][i] = value


def add_filing(payload: dict, *, accession: str, form: str, filingDate: str, reportDate: str,
               acceptanceDateTime: str, primaryDocument: str, html: str | None = None) -> None:
    recent = payload["submissions"]["filings"]["recent"]
    row = dict(accessionNumber=accession, form=form, filingDate=filingDate, reportDate=reportDate,
               acceptanceDateTime=acceptanceDateTime, primaryDocument=primaryDocument)
    for key, value in row.items():
        recent[key].insert(0, value)
    if html is not None:
        payload["html"][primaryDocument] = html


def clone_company(payload: dict, *, cik: int, ticker: str, name: str) -> dict:
    """다른 CIK·티커를 가진 같은 내용의 기업 (요청 간격 시험용). SEC처럼 문서 ID(accession)도 기업마다 다르게 한다."""
    old_prefix = f"{payload['meta']['cik']:010d}-"
    other = json.loads(json.dumps(payload).replace(old_prefix, f"{cik:010d}-"))
    other["meta"].update(cik=cik, ticker=ticker, name=name)
    other["submissions"].update(cik=str(cik), name=name, tickers=[ticker])
    other["companyfacts"].update(cik=cik, entityName=name)
    return other


def html_doc(title: str, item: str, paragraphs: list[str]) -> str:
    body = "".join(f"<p>{p}</p>" for p in paragraphs)
    return f"<html><head><title>{title}</title></head><body><h2>{item}</h2>{body}</body></html>"


# ---------- 가짜 SEC ----------


@dataclass
class FakeSec:
    """고정 응답을 돌려주고, URL별 실패를 주입하고, 요청을 센다."""

    routes: dict[str, tuple[int, bytes]] = field(default_factory=dict)
    failures: dict[str, object] = field(default_factory=dict)  # url -> HTTP 상태(int) 또는 "timeout"
    calls: list[str] = field(default_factory=list)
    user_agents: list[str] = field(default_factory=list)

    def add_json(self, url: str, payload: object) -> None:
        self.routes[url] = (200, json.dumps(payload).encode("utf-8"))

    def add_text(self, url: str, text: str) -> None:
        self.routes[url] = (200, text.encode("utf-8"))

    def count(self, url: str) -> int:
        return self.calls.count(url)

    def handler(self, request: httpx.Request) -> httpx.Response:
        url = str(request.url)
        self.calls.append(url)
        self.user_agents.append(request.headers.get("user-agent", ""))
        fail = self.failures.get(url)
        if fail == "timeout":
            raise httpx.ReadTimeout("injected timeout", request=request)
        if isinstance(fail, int):
            return httpx.Response(fail, request=request)
        if url not in self.routes:
            return httpx.Response(404, request=request)
        status, body = self.routes[url]
        return httpx.Response(status, content=body, request=request)

    def transport(self) -> httpx.MockTransport:
        return httpx.MockTransport(self.handler)

    def install(self, *payloads: dict) -> None:
        """기업들을 싣는다. 티커 목록에는 실은 기업만 들어간다."""
        self.add_json(TICKERS_URL, {
            str(i): {"cik_str": p["meta"]["cik"], "ticker": p["meta"]["ticker"], "title": p["meta"]["name"]}
            for i, p in enumerate(payloads)
        })
        for p in payloads:
            cik = p["meta"]["cik"]
            self.add_json(submissions_url(cik), p["submissions"])
            self.add_json(companyfacts_url(cik), p["companyfacts"])
            recent = p["submissions"]["filings"]["recent"]
            for acc, primary in zip(recent["accessionNumber"], recent["primaryDocument"]):
                if primary in p["html"]:
                    self.add_text(archive_url(cik, acc, primary), p["html"][primary])


# ---------- 가짜 시계 ----------


class FakeClock:
    """지금 시각에서 시작해, sleep을 부르면 그만큼 시각이 간다. 실제로 기다리지 않는다."""

    def __init__(self, start: float | None = None) -> None:
        self.t = time.time() if start is None else start
        self.sleeps: list[float] = []

    def now(self) -> float:
        return self.t

    def sleep(self, seconds: float) -> None:
        self.sleeps.append(seconds)
        self.t += max(0.0, seconds)


# ---------- 가짜 Claude ----------


@dataclass
class FakeLLM:
    """`purpose`("translate" | "answer")별로 응답을 만든다.

    failures[purpose]: 앞에서부터 하나씩 꺼내 쓰는 주입 목록. 항목은 "refusal" | "timeout" | "empty" | "max_tokens".
    answer_builder(params) -> [{"text": str, "citations": [{"cited_text": str, "source": str}]}]
    """

    answer_builder: Callable[[dict], list[dict]] | None = None
    translation: str = "revenue data center demand"
    model: str = "claude-opus-5-5"
    failures: dict[str, list[str]] = field(default_factory=dict)
    calls: list[dict] = field(default_factory=list)

    def count(self, purpose: str) -> int:
        return sum(1 for c in self.calls if c["purpose"] == purpose)

    def params(self, purpose: str) -> list[dict]:
        return [c["params"] for c in self.calls if c["purpose"] == purpose]

    def create(self, purpose: str, **params) -> LLMResponse:
        self.calls.append({"purpose": purpose, "params": params})
        queue = self.failures.get(purpose) or []
        if queue:
            kind = queue.pop(0)
            if kind == "timeout":
                raise LLMTimeout("injected timeout")
            if kind == "refusal":
                return LLMResponse(stop_reason="refusal", model=self.model, blocks=[])
            if kind == "empty":
                return LLMResponse(stop_reason="end_turn", model=self.model, blocks=[])
            if kind == "max_tokens":
                return LLMResponse(stop_reason="max_tokens", model=self.model,
                                   blocks=[TextBlock(text="[사실] 잘린 답", citations=[])])
            raise AssertionError(f"모르는 주입: {kind}")
        if purpose == "translate":
            return LLMResponse(stop_reason="end_turn", model=self.model,
                               blocks=[TextBlock(text=self.translation, citations=[])])
        raw = self.answer_builder(params) if self.answer_builder else default_answer(params)
        blocks = [TextBlock(text=b["text"], citations=[Citation(cited_text=c["cited_text"], source=c["source"])
                                                      for c in b.get("citations", [])]) for b in raw]
        return LLMResponse(stop_reason="end_turn", model=self.model, blocks=blocks)


def sent_search_results(params: dict) -> list[dict]:
    """답 생성 호출에 실린 `search_result` 블록들 (설계 4절 2번)."""
    found = []
    for message in params.get("messages", []):
        content = message.get("content")
        if isinstance(content, list):
            found += [b for b in content if isinstance(b, dict) and b.get("type") == "search_result"]
    return found


def block_text(block: dict) -> str:
    return "".join(part["text"] for part in block["content"] if part.get("type") == "text")


def default_answer(params: dict) -> list[dict]:
    """보낸 첫 구간의 앞 문장을 인용하는 평범한 답."""
    blocks = sent_search_results(params)
    if not blocks:
        return [{"text": "[해석] 근거가 없음", "citations": []}]
    first = blocks[0]
    sentence = block_text(first).split(".")[0].strip()
    return [
        {"text": "[사실] ", "citations": []},
        {"text": "공시는 수요 증가를 언급한다.", "citations": [{"cited_text": sentence, "source": first["source"]}]},
        {"text": "\n[해석] 수요가 이어질 수 있다.", "citations": []},
    ]


# ---------- 네트워크 차단 (T-09b 측정 방법, Q-19) ----------


class NetworkBlocker:
    """localhost가 아닌 곳으로의 연결을 막고 시도를 센다."""

    LOCAL = {"127.0.0.1", "::1", "localhost", None}

    def __init__(self) -> None:
        self.attempts: list[object] = []

    def __enter__(self):
        self._connect = socket.socket.connect
        self._connect_ex = socket.socket.connect_ex
        self._getaddrinfo = socket.getaddrinfo
        blocker = self

        def is_local(address) -> bool:
            host = address[0] if isinstance(address, tuple) else address
            return host in blocker.LOCAL

        def connect(sock, address):
            if not is_local(address):
                blocker.attempts.append(address)
                raise OSError("network blocked by test")
            return blocker._connect(sock, address)

        def connect_ex(sock, address):
            if not is_local(address):
                blocker.attempts.append(address)
                return 111
            return blocker._connect_ex(sock, address)

        def getaddrinfo(host, *args, **kwargs):
            if host not in blocker.LOCAL:
                blocker.attempts.append(host)
                raise OSError("network blocked by test")
            return blocker._getaddrinfo(host, *args, **kwargs)

        socket.socket.connect = connect
        socket.socket.connect_ex = connect_ex
        socket.getaddrinfo = getaddrinfo
        return self

    def __exit__(self, *exc):
        socket.socket.connect = self._connect
        socket.socket.connect_ex = self._connect_ex
        socket.getaddrinfo = self._getaddrinfo
        return False


# ---------- 앱 만들기 ----------


def demo_client(tmp_path: Path, environ: dict | None = None) -> TestClient:
    settings = load_settings(environ or {}, data_dir=tmp_path)
    return TestClient(create_app(settings))


@dataclass
class RealHarness:
    client: TestClient
    sec: FakeSec
    llm: FakeLLM
    clock: FakeClock
    data_dir: Path

    def register(self, ticker: str):
        return self.client.post("/api/companies", json={"ticker": ticker})

    def analyses(self) -> list[dict]:
        return self.client.get("/api/analyses").json()

    def passage(self, passage_id: str) -> dict | None:
        r = self.client.get(f"/api/passages/{passage_id}")
        return r.json() if r.status_code == 200 else None


def real_harness(tmp_path: Path, *payloads: dict, llm: FakeLLM | None = None,
                 key: str = TEST_KEY, ua: str = TEST_UA) -> RealHarness:
    sec = FakeSec()
    sec.install(*(payloads or (company_payloads(),)))
    llm = llm or FakeLLM()
    clock = FakeClock()
    settings = load_settings({"ANTHROPIC_API_KEY": key, "SEC_USER_AGENT": ua}, data_dir=tmp_path)
    app = create_app(settings, sec_transport=sec.transport(), llm=llm, clock=clock)
    return RealHarness(client=TestClient(app), sec=sec, llm=llm, clock=clock, data_dir=tmp_path)
