"""M2-K13 확인 (D-66): GitHub에서 새 폴더로 clone한 저장소에서 README 절차(`docker compose up -d --build`)만으로 M2-K1을 하고,
이미지를 만든 뒤 두 컨테이너를 바깥으로 나갈 길이 없는 Docker 내부 네트워크로 옮겨 M2-K2 화면 시나리오를 한다.
이 PC의 네트워크 설정은 건드리지 않는다. 끝나면 컨테이너·볼륨·내부 네트워크를 지운다.

내부 전용 네트워크의 컨테이너에는 공개 포트로 들어갈 수 없다(첫 실행에서 관찰). 그래서 시험용 중계 컨테이너 하나(이미 받아 둔
`node:24-slim`, 내려받지 않음)를 기본 네트워크와 내부 네트워크에 함께 붙여 브라우저의 `localhost:3001` 요청을 `web:3000`으로 넘긴다.
제품 컨테이너 api·web은 내부 네트워크에만 붙는다. 중계 컨테이너는 제품이 아니라 측정 도구다.

  uv run python docs/evidence/E-04/clone_offline_check.py --dir <clone한 폴더> [--shot <png>]

판정 기준은 M2 계획 6.3의 M2-K1·K2·K13 문장이다. 이 스크립트는 관찰한 것을 그대로 출력하고, 기준에 어긋나면 실패로 끝난다.
"""
from __future__ import annotations

import argparse
import json
import subprocess
import sys
import time
from pathlib import Path
from urllib.parse import urlparse

import httpx

BASE = "http://localhost:3000"
RELAYED = "http://localhost:3001"
OFFLINE = "thesisflow-offline"
RELAY = "thesisflow-k13-relay"
RELAY_JS = ("const net=require('net');net.createServer(c=>{const s=net.connect(3000,'web');c.pipe(s);s.pipe(c);"
            "c.on('error',()=>s.destroy());s.on('error',()=>c.destroy())}).listen(3000)")
DEFAULT_NET = "thesisflow_default"


def run(args: list[str], cwd: Path | None = None, check: bool = True) -> subprocess.CompletedProcess:
    r = subprocess.run(args, cwd=cwd, capture_output=True, text=True, encoding="utf-8", errors="replace")
    if check and r.returncode != 0:
        raise SystemExit(f"실패: {' '.join(args)}\n{r.stdout[-2000:]}\n{r.stderr[-2000:]}")
    return r


def is_local(url: str) -> bool:
    host = urlparse(url).hostname or ""
    return url.startswith(("data:", "blob:", "about:")) or host in {"127.0.0.1", "localhost", "::1"}


def wait_status(timeout: float) -> dict | None:
    end = time.time() + timeout
    while time.time() < end:
        try:
            return httpx.get(BASE + "/api/status", timeout=5).json()
        except Exception:
            time.sleep(1)
    return None


def outbound_blocked(container: str, kind: str) -> tuple[bool, str]:
    """바깥 주소(1.1.1.1:443)로 TCP 연결만 시도한다. HTTP 요청은 보내지 않는다."""
    if kind == "python":
        code = ("import socket\ntry:\n    socket.create_connection(('1.1.1.1', 443), timeout=5)\n    print('connected')\n"
                "except OSError as e:\n    print('blocked', type(e).__name__)")
        r = run(["docker", "exec", container, "python", "-c", code], check=False)
    else:
        code = ("const s=require('net').connect({host:'1.1.1.1',port:443,timeout:5000});"
                "s.on('connect',()=>{console.log('connected');process.exit(0)});"
                "s.on('timeout',()=>{console.log('blocked timeout');process.exit(0)});"
                "s.on('error',e=>{console.log('blocked',e.code);process.exit(0)});")
        r = run(["docker", "exec", container, "node", "-e", code], check=False)
    out = (r.stdout + r.stderr).strip()
    return out.startswith("blocked"), out


def scenario(shot: Path | None) -> None:
    from playwright.sync_api import sync_playwright
    questions = httpx.get(BASE + "/api/demo/questions", timeout=30).json()
    fixed = {q["id"]: q for q in questions}
    with sync_playwright() as p:
        b = p.chromium.launch(channel="chrome", headless=True)
        print("브라우저: Chrome", b.version, "(headless)")
        page = b.new_page(viewport={"width": 1440, "height": 900})
        requests: list[str] = []
        page.on("request", lambda req: requests.append(req.url))
        page.goto(BASE)
        banner = page.inner_text("#mode-banner").strip()
        print("M2-K1 화면: 모드 띠 =", banner)
        assert "데모 모드" in banner and "ANTHROPIC_API_KEY" in banner and "SEC_USER_AGENT" in banner
        assert page.locator("#composer").count() == 1
        page.locator(".suggestion").first.wait_for(timeout=30000)
        print("M2-K2 제안 수 =", page.locator(".suggestion").count())

        page.click(".suggestion[data-question-id=q1]")
        chips = (page.input_value("#chip-tickers") or page.inner_text("#chip-tickers"), page.input_value("#chip-cutoff"))
        print("M2-K2 q1을 고른 뒤 칩 =", chips, "질문 =", page.input_value("#composer"))
        assert page.input_value("#composer") == fixed["q1"]["question"] and chips[1] == max(fixed["q1"]["cutoffs"])
        page.click("#send")
        page.wait_for_function("document.querySelectorAll('#chat-log .msg-answer .claim').length >= 1", timeout=60000)
        first = page.locator("#chat-log .msg-answer").first
        cells = first.locator("section.genui td[data-calc]").count()
        print("M2-K2 첫 답: 주장 카드", first.locator(".claim").count(), "인용", first.locator(".citation").count(),
              "생성형 UI 표", first.locator("section.genui table[data-testid=calc-table]").count(), "값 칸", cells)
        assert first.locator(".citation").count() >= 1 and cells >= 1

        first.locator(".citation").first.click()
        page.locator("#passage-panel .passage-text").wait_for(state="visible")
        print("원문 패널 =", page.inner_text("#passage-panel .passage-title").strip(), "/",
              page.inner_text("#passage-panel .passage-time").strip())

        page.click(".suggestion[data-question-id=q2]")
        page.click("#send")
        page.wait_for_function("document.querySelectorAll('#chat-log .msg-answer').length >= 2", timeout=60000)
        n_msgs = page.locator("#chat-log .msg-user, #chat-log .msg-answer").count()
        print("M2-K2 이어 묻기 뒤 메시지 수 =", n_msgs)
        assert n_msgs == 4

        page.fill("#composer", "엔비디아 재고 위험은?")
        page.click("#send")
        page.locator("#composer-error").wait_for(state="visible")
        page.wait_for_timeout(800)
        after = page.locator("#chat-log .msg-user, #chat-log .msg-answer").count()
        print("M2-K2 자유 입력: 안내 =", page.inner_text("#composer-error").strip(), "/ 메시지 수 =", after)
        assert after == 4
        if shot:
            page.screenshot(path=str(shot))
            print("화면 저장:", shot.name)
        outside = [u for u in requests if not is_local(u)]
        print("브라우저 요청 수 =", len(requests), "localhost 밖 =", len(outside))
        assert not outside
        b.close()
    saved = len(httpx.get(f"{BASE}/api/analyses", timeout=30).json())
    print("저장된 분석(답) 수 =", saved, "(제안 2개를 보냈으므로 2, 자유 입력은 0)")
    assert saved == 2
    q = questions[0]
    m1 = httpx.post(f"{BASE}/api/analyses", timeout=60, json={
        "tickers": q["tickers"], "cutoff": sorted(q["cutoffs"])[-1], "question": q["question"], "question_id": q["id"]})
    claims = len(m1.json().get("claims", [])) if m1.status_code == 200 else 0
    print("M2-K1 M1 API (web을 거침) POST /api/analyses →", m1.status_code, "주장", claims, "개")
    assert m1.status_code == 200 and claims >= 1


def main() -> None:
    sys.stdout.reconfigure(encoding="utf-8")
    sys.stderr.reconfigure(encoding="utf-8")
    ap = argparse.ArgumentParser()
    ap.add_argument("--dir", required=True, type=Path)
    ap.add_argument("--shot", type=Path)
    args = ap.parse_args()
    d = args.dir.resolve()
    head = run(["git", "rev-parse", "--short", "HEAD"], cwd=d).stdout.strip()
    dirty = run(["git", "status", "--porcelain"], cwd=d).stdout.strip()
    settings_file = (d / ".env").exists()
    print(f"clone: HEAD {head}, 작업 트리 {'깨끗' if not dirty else '바뀜'}, 설정 파일 {'있음' if settings_file else '없음'}")
    assert not dirty and not settings_file
    print("compose:", run(["docker", "compose", "version"]).stdout.strip())
    try:
        started = time.time()
        run(["docker", "compose", "up", "-d", "--build"], cwd=d)
        print(f"$ docker compose up -d --build → 종료 코드 0 ({time.time() - started:.0f}초)")
        status = wait_status(120)
        ps = [json.loads(line) for line in run(["docker", "compose", "ps", "--format", "json"], cwd=d).stdout.splitlines() if line.strip()]
        states = {c["Service"]: (c["State"], c.get("Health", "")) for c in ps}
        print("M2-K1 docker compose ps:", states)
        assert states.get("api") == ("running", "healthy") and states.get("web", ("",))[0] == "running"
        print("M2-K1 /api/status (web을 거침):", json.dumps(status, ensure_ascii=False))
        assert status and status["mode"] == "demo"

        api = run(["docker", "compose", "ps", "-q", "api"], cwd=d).stdout.strip()
        web = run(["docker", "compose", "ps", "-q", "web"], cwd=d).stdout.strip()
        run(["docker", "network", "create", "--internal", OFFLINE])
        run(["docker", "network", "connect", "--alias", "api", OFFLINE, api])
        run(["docker", "network", "connect", "--alias", "web", OFFLINE, web])
        run(["docker", "network", "disconnect", DEFAULT_NET, api])
        run(["docker", "network", "disconnect", DEFAULT_NET, web])
        nets = {name: json.loads(run(["docker", "inspect", "-f", "{{json .NetworkSettings.Networks}}", cid]).stdout)
                for name, cid in (("api", api), ("web", web))}
        print("네트워크를 끊은 뒤 연결된 네트워크:", {k: sorted(v) for k, v in nets.items()},
              "/ 내부 전용:", run(["docker", "network", "inspect", "-f", "{{.Internal}}", OFFLINE]).stdout.strip())
        for name, cid, kind in (("api", api, "python"), ("web", web, "node")):
            ok, out = outbound_blocked(cid, kind)
            print(f"  {name} 컨테이너에서 바깥(1.1.1.1:443) TCP 연결:", out)
            assert ok
        run(["docker", "run", "-d", "--pull", "never", "--name", RELAY, "--network", DEFAULT_NET, "-p", "127.0.0.1:3001:3000",
             "node:24-slim", "node", "-e", RELAY_JS])
        run(["docker", "network", "connect", OFFLINE, RELAY])
        global BASE
        BASE = RELAYED
        status = wait_status(30)
        print("끊은 뒤 중계(localhost:3001 → web:3000)로 /api/status:", json.dumps(status, ensure_ascii=False) if status else "응답 없음")
        assert status and status["mode"] == "demo"
        scenario(args.shot)
        print("결과: 통과")
    finally:
        run(["docker", "rm", "-f", RELAY], check=False)
        run(["docker", "compose", "down", "-v"], cwd=d, check=False)
        run(["docker", "network", "rm", OFFLINE], check=False)
        print("정리: docker compose down -v, 내부 네트워크 삭제")


if __name__ == "__main__":
    main()
