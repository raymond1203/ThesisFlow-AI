"""Compose 실행 증빙 스크립트 (설계 10.8, M2-K1·M2-K12). pytest가 아니라 Docker가 있는 PC에서 손으로 돌린다.

쓰는 법 (저장소 뿌리에서, 개발 의존성이 깔린 uv 환경):
  uv run python docs/evidence/E-04/compose_check.py --dir <설정 파일 없는 저장소 사본> [--fake-key] [--shot <png>]

- 기본(데모): `docker compose up -d --build` → api·web running, api healthy → `web`을 거친 `/api/status`(데모 모드),
  데모 채팅 흐름(NDJSON), M1 API 스모크(`POST /api/analyses` → 200, 주장 1개 이상), 브라우저 데모 채팅 시나리오(T-12c,
  localhost 밖 요청 0건)를 본다.
- `--fake-key`: 사본에 시험용 가짜 값으로 설정 파일을 만들고 띄운 뒤, `web` 컨테이너 환경(이름 하나씩, 값은 출력하지 않음),
  `web`의 `.next`, 브라우저가 받은 응답, `docker compose logs`에서 가짜 값이 0건인지, 두 이미지 안에 설정 파일·`private/`·`data/`가
  없는지 본다 (NFR-09). 실제 모드로 뜨므로 채팅은 보내지 않는다(바깥으로 나가는 요청을 만들지 않으려고).
- 끝나면 `docker compose down -v`로 내린다. Key 값을 출력하는 명령(`docker compose config`, api 환경 전체 출력)은 쓰지 않는다 (D-70).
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

BASE = "http://127.0.0.1:3000"
FAKE_KEY = "fake-anthropic-key-for-compose-check-0000"
FAKE_UA = "Compose Check Fake Agent fake-ua-check@example.com"
SETTINGS_FILE = "." + "env"   # 저장소 사본에만 만드는 시험용 파일


def run(args: list[str], cwd: Path, check: bool = True, quiet: bool = False) -> subprocess.CompletedProcess:
    r = subprocess.run(args, cwd=cwd, capture_output=True, text=True, encoding="utf-8", errors="replace")
    if not quiet:
        print(f"$ {' '.join(args)}  → 종료 코드 {r.returncode}")
    if check and r.returncode != 0:
        print(r.stdout[-3000:], r.stderr[-3000:], sep="\n")
        raise SystemExit(f"명령 실패: {' '.join(args)}")
    return r


def wait_ready(cwd: Path) -> dict:
    deadline = time.time() + 240
    while time.time() < deadline:
        rows = [json.loads(line) for line in run(["docker", "compose", "ps", "--format", "json"], cwd, quiet=True)
                .stdout.splitlines() if line.strip()]
        state = {r["Service"]: (r["State"], r.get("Health", "")) for r in rows}
        if state.get("api", ("", ""))[1] == "healthy" and state.get("web", ("", ""))[0] == "running":
            try:
                if httpx.get(BASE + "/", timeout=5).status_code == 200:
                    return state
            except httpx.HTTPError:
                pass
        time.sleep(2)
    raise SystemExit("240초 안에 api healthy·web running이 되지 않음")


def is_local(url: str) -> bool:
    host = urlparse(url).hostname
    return url.startswith(("data:", "blob:", "about:")) or host in {"127.0.0.1", "localhost", "::1"}


def demo_checks(shot: Path | None) -> None:
    status = httpx.get(BASE + "/api/status", timeout=30).json()
    print("web을 거친 /api/status:", json.dumps(status, ensure_ascii=False))
    assert status["mode"] == "demo", "데모 모드가 아님"

    questions = httpx.get(BASE + "/api/demo/questions", timeout=30).json()
    q = questions[0]
    cutoff = max(q["cutoffs"])
    cid = httpx.post(BASE + "/api/chat/conversations", timeout=30).json()["conversation_id"]
    r = httpx.post(f"{BASE}/api/chat/conversations/{cid}/turns", json={"question_id": q["id"], "tickers": [], "cutoff": cutoff},
                   timeout=120)
    lines = [json.loads(line) for line in r.text.splitlines() if line.strip()]
    print("데모 채팅 흐름:", r.status_code, r.headers.get("content-type"), [e.get("stage") or e["type"] for e in lines])
    assert lines[-1]["type"] == "answer" and lines[-1]["turn"]["status"] == "ok"
    print("  주장 수:", len(lines[-1]["turn"]["answer"]["claims"]))

    m1 = httpx.post(BASE + "/api/analyses", json={"question_id": q["id"], "tickers": [], "cutoff": cutoff}, timeout=120)
    print("M1 API 스모크 POST /api/analyses:", m1.status_code, "주장 수", len(m1.json().get("claims", [])))
    assert m1.status_code == 200 and len(m1.json()["claims"]) >= 1

    from playwright.sync_api import sync_playwright
    with sync_playwright() as p:
        b = p.chromium.launch(channel="chrome", headless=True)
        page = b.new_page(viewport={"width": 1400, "height": 1000})
        requests: list[str] = []
        page.on("request", lambda req: requests.append(req.url))
        page.goto(BASE)
        page.locator(".suggestion").first.wait_for(timeout=30000)
        print("브라우저: 모드 띠 =", page.inner_text("#mode-banner").strip())
        print("브라우저: 제안 수 =", page.locator(".suggestion").count())
        before = page.locator("#chat-log .msg-answer").count()
        for qid in ("q2", "q3"):
            page.click(f".suggestion[data-question-id={qid}]")
            page.click("#send")
            before += 1
            page.wait_for_function(f"document.querySelectorAll('#chat-log .msg-answer').length >= {before}", timeout=60000)
        print("브라우저: 메시지 수 =", page.locator("#chat-log .msg-user, #chat-log .msg-answer").count(),
              "주장 카드 수 =", page.locator(".claim").count(), "제안 수(보낸 뒤) =", page.locator(".suggestion").count())
        page.locator(".citation").first.click()
        page.locator("#passage-panel").wait_for(state="visible")
        print("브라우저: 원문 패널 =", page.inner_text("#passage-panel .passage-title").strip())
        if shot:
            page.wait_for_timeout(300)
            page.screenshot(path=str(shot))
            print("화면 저장:", shot.name)
        outside = [u for u in requests if not is_local(u)]
        print("브라우저 요청 수 =", len(requests), "localhost 밖 =", len(outside))
        assert not outside
        b.close()


def fake_key_checks(cwd: Path) -> None:
    status = httpx.get(BASE + "/api/status", timeout=30)
    print("web을 거친 /api/status: mode =", status.json()["mode"], "(가짜 값이 api에 들어갔는지 보는 것)")
    assert FAKE_KEY not in status.text and FAKE_UA not in status.text

    for name in ("ANTHROPIC_API_KEY", "SEC_USER_AGENT"):
        r = run(["docker", "compose", "exec", "-T", "web", "printenv", name], cwd, check=False, quiet=True)
        print(f"web 컨테이너 환경의 {name}: {'있음' if r.returncode == 0 else '없음'} (printenv 종료 코드 {r.returncode})")
        assert r.returncode != 0
    for value, label in ((FAKE_KEY, "가짜 Key"), (FAKE_UA, "가짜 User-Agent")):
        r = run(["docker", "compose", "exec", "-T", "web", "grep", "-rlF", value, "/web/.next"], cwd, check=False, quiet=True)
        print(f"web의 .next 안 {label}를 담은 파일 수: {len([l for l in r.stdout.splitlines() if l.strip()])}")
        assert not r.stdout.strip()

    from playwright.sync_api import sync_playwright
    bodies: list[str] = []
    with sync_playwright() as p:
        b = p.chromium.launch(channel="chrome", headless=True)
        page = b.new_page()

        def keep(resp):
            try:
                bodies.append(resp.text())
            except Exception:
                pass

        page.on("response", keep)
        page.goto(BASE)
        page.wait_for_function("document.querySelector('#mode-banner').innerText.trim()")
        page.wait_for_timeout(1000)
        print("브라우저: 모드 띠 =", page.inner_text("#mode-banner").strip())
        b.close()
    hits = sum(1 for body in bodies if FAKE_KEY in body or FAKE_UA in body)
    print(f"브라우저가 받은 응답 {len(bodies)}개 가운데 가짜 값을 담은 것: {hits}")
    assert hits == 0

    logs = run(["docker", "compose", "logs", "--no-color"], cwd, quiet=True).stdout
    count = logs.count(FAKE_KEY) + logs.count(FAKE_UA)
    print(f"docker compose logs ({len(logs.splitlines())}줄) 안 가짜 값: {count}건")
    assert count == 0

    for image, workdir in (("thesisflow-api", "/app"), ("thesisflow-web", "/web")):
        script = (f"for p in {workdir}/{SETTINGS_FILE} {workdir}/private {workdir}/data /{SETTINGS_FILE}; "
                  "do [ -e \"$p\" ] && echo \"FOUND $p\"; done; "
                  f"find / -xdev -name '{SETTINGS_FILE}' -not -path '/proc/*' 2>/dev/null | sed 's/^/FOUND /'; true")
        r = run(["docker", "run", "--rm", "--entrypoint", "sh", image, "-c", script], cwd, quiet=True)
        found = [l for l in r.stdout.splitlines() if l.startswith("FOUND")]
        print(f"이미지 {image}: 설정 파일·private/·data/ 경로 {len(found)}건 {found}")
        assert not found


def main() -> None:
    sys.stdout.reconfigure(encoding="utf-8")
    ap = argparse.ArgumentParser()
    ap.add_argument("--dir", required=True, type=Path)
    ap.add_argument("--fake-key", action="store_true")
    ap.add_argument("--shot", type=Path)
    ap.add_argument("--keep", action="store_true", help="끝난 뒤 내리지 않음")
    args = ap.parse_args()
    cwd = args.dir.resolve()
    settings = cwd / SETTINGS_FILE
    if args.fake_key:
        settings.write_text(f"ANTHROPIC_API_KEY={FAKE_KEY}\nSEC_USER_AGENT={FAKE_UA}\n", encoding="utf-8")
    elif settings.exists():
        raise SystemExit("사본에 설정 파일이 있음: 데모 모드 확인은 설정 파일 없이 한다")
    print("docker:", run(["docker", "--version"], cwd, quiet=True).stdout.strip())
    print("compose:", run(["docker", "compose", "version"], cwd, quiet=True).stdout.strip())
    started = time.time()
    try:
        run(["docker", "compose", "up", "-d", "--build"], cwd)
        state = wait_ready(cwd)
        print(f"up부터 준비까지 {time.time() - started:.0f}초, 상태: {state}")
        if args.fake_key:
            fake_key_checks(cwd)
        else:
            demo_checks(args.shot)
        print("결과: 통과")
    finally:
        if not args.keep:
            run(["docker", "compose", "down", "-v"], cwd, check=False)
        if args.fake_key and settings.exists():
            settings.unlink()


if __name__ == "__main__":
    sys.exit(main())
