"""SEC EDGAR 연계 (IF-02, FR-02): 초당 10회 이하, 403·429·5xx·시간 초과는 1·2·4초 뒤 최대 3번 다시 요청, 요청 기록."""
from __future__ import annotations

import json
import threading
from pathlib import Path
from urllib.parse import urlparse

import httpx

from app.timeutil import epoch_to_utc

TICKERS_URL = "https://www.sec.gov/files/company_tickers.json"
RETRY_WAITS = (1, 2, 4)
MIN_INTERVAL = 0.101
TIMEOUT_SECONDS = 30.0


def submissions_url(cik: int) -> str:
    return f"https://data.sec.gov/submissions/CIK{cik:010d}.json"


def submissions_page_url(name: str) -> str:
    return f"https://data.sec.gov/submissions/{name}"


def companyfacts_url(cik: int) -> str:
    return f"https://data.sec.gov/api/xbrl/companyfacts/CIK{cik:010d}.json"


def archive_url(cik: int, accession: str, primary: str) -> str:
    return f"https://www.sec.gov/Archives/edgar/data/{cik}/{accession.replace('-', '')}/{primary}"


class SecAccessError(Exception):
    def __init__(self, reason: str) -> None:
        super().__init__(reason)
        self.reason = reason


def retryable(status) -> bool:
    return status == "timeout" or status in (403, 429) or (isinstance(status, int) and 500 <= status < 600)


class SecClient:
    def __init__(self, user_agent: str, log_path: Path, clock, transport: httpx.BaseTransport | None = None) -> None:
        self._http = httpx.Client(transport=transport, timeout=TIMEOUT_SECONDS,
                                  headers={"User-Agent": user_agent, "Accept-Encoding": "gzip, deflate"})
        self._clock = clock
        self._log_path = log_path
        self._last: float | None = None
        self._send_lock = threading.Lock()
        self._log_lock = threading.Lock()
        log_path.parent.mkdir(parents=True, exist_ok=True)

    def _wait_for_turn(self) -> float:
        """`_send_lock` 안에서만 부른다. 앞 요청이 끝난 뒤 MIN_INTERVAL이 지나야 보낸다 (IF-02).
        `_last`는 앞 요청의 응답을 받은 시각이라, 실제로 나간 시각이 늦어져도 두 요청 사이가 MIN_INTERVAL보다 짧지 않다."""
        if self._last is not None:
            wait = self._last + MIN_INTERVAL - self._clock.now()
            if wait > 0:
                self._clock.sleep(wait)
        return self._clock.now()

    def _log(self, url: str, status, attempt: int, sent: float) -> None:
        record = {"at": epoch_to_utc(sent).isoformat().replace("+00:00", "Z"),
                  "path": urlparse(url).path, "status": status, "attempt": attempt}
        with self._log_lock, self._log_path.open("a", encoding="utf-8") as fh:
            fh.write(json.dumps(record) + "\n")

    def get(self, url: str) -> httpx.Response:
        for attempt in range(len(RETRY_WAITS) + 1):
            with self._send_lock:
                sent = self._wait_for_turn()
                try:
                    response = self._http.get(url)
                    status = response.status_code
                except httpx.TimeoutException:
                    response, status = None, "timeout"
                except httpx.TransportError:
                    response, status = None, "connection"
                finally:
                    self._last = self._clock.now()
            self._log(url, status, attempt, sent)
            if status == 200:
                return response
            if attempt < len(RETRY_WAITS) and (retryable(status) or status == "connection"):
                self._clock.sleep(RETRY_WAITS[attempt])
                continue
            raise SecAccessError(describe(status))
        raise SecAccessError("unreachable")

    def get_json(self, url: str):
        response = self.get(url)
        try:
            return response.json()
        except ValueError as exc:
            raise SecAccessError("응답 해석 실패(JSON)") from exc


def describe(status) -> str:
    if status == "timeout":
        return "시간 초과(30초)"
    if status == "connection":
        return "연결 실패"
    return f"HTTP {status}"
