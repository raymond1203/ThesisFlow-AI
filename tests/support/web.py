"""채팅창 화면 시험의 바탕 (설계 10.8): `api`를 스레드의 uvicorn으로, `frontend/` 빌드를 `next start`로 띄운다.

판정 규칙(기대 결과)은 여기 두지 않는다. 그것은 tests/oracle/test_chat_screen.py에 있다.
- `next start`는 시험 모듈마다 한 번 띄우고, 시험마다 `use(app)`로 뒤의 `api` 앱만 바꿔 끼운다.
- `next start`는 연결 감시 모듈(`node_net_guard.mjs`)과 함께 띄운다. localhost 밖 연결은 막히고 `guard_lines()`에 남는다.
- `frontend/.next`가 없거나 소스보다 오래되면 `build_problem()`이 까닭을 돌려주고, 시험은 그 까닭으로 건너뛴다.
"""
from __future__ import annotations

import os
import socket
import subprocess
import threading
import time
from contextlib import contextmanager
from dataclasses import dataclass
from pathlib import Path

import httpx
import uvicorn

ROOT = Path(__file__).resolve().parents[2]
FRONTEND = ROOT / "frontend"
NEXT_BIN = FRONTEND / "node_modules" / "next" / "dist" / "bin" / "next"
GUARD = Path(__file__).with_name("node_net_guard.mjs")
BUILD_INPUTS = ("app", "lib", "components", "package.json", "package-lock.json", "next.config.mjs", "tsconfig.json")
SECRET_NAMES = ("ANTHROPIC_API_KEY", "SEC_USER_AGENT")


def free_port() -> int:
    with socket.socket() as s:
        s.bind(("127.0.0.1", 0))
        return s.getsockname()[1]


def newest_source_mtime() -> float:
    newest = 0.0
    for name in BUILD_INPUTS:
        path = FRONTEND / name
        if path.is_file():
            newest = max(newest, path.stat().st_mtime)
        elif path.is_dir():
            for f in path.rglob("*"):
                if f.is_file():
                    newest = max(newest, f.stat().st_mtime)
    return newest


def build_problem() -> str | None:
    if not NEXT_BIN.exists():
        return "frontend/node_modules가 없음 (frontend에서 npm ci)"
    build_id = FRONTEND / ".next" / "BUILD_ID"
    if not build_id.exists():
        return "frontend/.next 빌드가 없음 (frontend에서 npm run build)"
    if newest_source_mtime() > build_id.stat().st_mtime:
        return "frontend/.next 빌드가 소스보다 오래됨 (frontend에서 npm run build 다시)"
    return None


class SwitchApp:
    """뒤의 ASGI 앱을 시험마다 바꿔 끼우는 껍데기."""

    def __init__(self) -> None:
        self.target = None

    async def __call__(self, scope, receive, send):
        if self.target is None:
            raise RuntimeError("시험이 use(app)을 부르지 않음")
        await self.target(scope, receive, send)


@contextmanager
def serve(app):
    port = free_port()
    server = uvicorn.Server(uvicorn.Config(app, host="127.0.0.1", port=port, log_level="warning", lifespan="off"))
    thread = threading.Thread(target=server.run, daemon=True)
    thread.start()
    deadline = time.time() + 15
    while not server.started:
        if time.time() > deadline:
            raise RuntimeError("api server did not start")
        time.sleep(0.05)
    try:
        yield f"http://127.0.0.1:{port}"
    finally:
        server.should_exit = True
        thread.join(timeout=10)


@dataclass
class WebStack:
    base: str
    api_base: str
    switch: SwitchApp
    guard_log: Path

    def use(self, app) -> None:
        self.switch.target = app

    def guard_lines(self) -> list[str]:
        if not self.guard_log.exists():
            return []
        return [line for line in self.guard_log.read_text(encoding="utf-8").splitlines() if line.strip()]


@contextmanager
def web_stack(work_dir: Path):
    switch = SwitchApp()
    with serve(switch) as api_base:
        port = free_port()
        guard_log = work_dir / "net-guard.jsonl"
        env = {k: v for k, v in os.environ.items() if k not in SECRET_NAMES}
        env.update(API_ORIGIN=api_base, NET_GUARD_LOG=str(guard_log), NEXT_TELEMETRY_DISABLED="1",
                   NODE_OPTIONS=f"--import={GUARD.as_uri()}")
        out = (work_dir / "next.log").open("w", encoding="utf-8")
        proc = subprocess.Popen(["node", str(NEXT_BIN), "start", "-p", str(port), "-H", "127.0.0.1"],
                                cwd=FRONTEND, env=env, stdout=out, stderr=subprocess.STDOUT)
        base = f"http://127.0.0.1:{port}"
        try:
            deadline = time.time() + 60
            while True:
                if proc.poll() is not None:
                    raise RuntimeError(f"next start가 끝남 (코드 {proc.returncode}), {work_dir / 'next.log'}")
                try:
                    if httpx.get(base + "/", timeout=2).status_code < 500:
                        break
                except httpx.HTTPError:
                    pass
                if time.time() > deadline:
                    raise RuntimeError("next start가 60초 안에 뜨지 않음")
                time.sleep(0.3)
            yield WebStack(base=base, api_base=api_base, switch=switch, guard_log=guard_log)
        finally:
            proc.terminate()
            try:
                proc.wait(timeout=10)
            except subprocess.TimeoutExpired:
                proc.kill()
            out.close()
