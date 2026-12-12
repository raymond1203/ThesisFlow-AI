#!/usr/bin/env python3
"""Project harness: deterministic checks shared by Claude Code hooks and git hooks.

Subcommands (Claude Code hooks read JSON from stdin):
  session-start   SessionStart      -> project state as context
  prompt          UserPromptSubmit  -> expand IDs (D-01, C-02, FR-03 ...) mentioned in the prompt
  pre-tool        PreToolUse        -> deny dangerous / out-of-contract tool calls
  post-tool       PostToolUse       -> run fast tests after code edits
  stop            Stop              -> block finishing while tests fail or records are missing
Git hooks:
  pre-commit      staged-file checks (secrets, identifying words, phase gate, protected files)
  commit-msg FILE message checks (trace ID required, no AI attribution trailers)
  pre-push        full test run in build phase
Other:
  scan-tree       secret scan of all tracked files (CI)
"""
from __future__ import annotations

import fnmatch
import json
import os
import re
import subprocess
import sys
from pathlib import Path
from typing import Iterable, List, Optional, Tuple

HOOKS_DIR = Path(__file__).resolve().parent
ROOT = Path(os.environ.get("HARNESS_ROOT") or HOOKS_DIR.parents[1]).resolve()
CONFIG_PATH = ROOT / ".claude" / "harness.json"
LOCAL_PATH = ROOT / ".claude" / "harness.local.json"

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")
    sys.stderr.reconfigure(encoding="utf-8")


# ---------------------------------------------------------------- config

def load_config() -> dict:
    cfg = json.loads(CONFIG_PATH.read_text(encoding="utf-8"))
    if LOCAL_PATH.exists():
        local = json.loads(LOCAL_PATH.read_text(encoding="utf-8"))
        cfg["forbidden_words"] = cfg.get("forbidden_words", []) + local.get("forbidden_words", [])
    return cfg


# ---------------------------------------------------------------- paths

def rel(path: str) -> Optional[str]:
    """Project-relative POSIX path, or None when the path is outside the project."""
    if not path:
        return None
    p = Path(path)
    if not p.is_absolute():
        p = ROOT / p
    try:
        r = os.path.relpath(os.path.normcase(str(p.resolve())), os.path.normcase(str(ROOT)))
    except ValueError:
        return None
    r = r.replace("\\", "/")
    if r == ".." or r.startswith("../"):
        return None
    return r


def matches(path: str, patterns: Iterable[str]) -> bool:
    low = path.lower()
    name = low.rsplit("/", 1)[-1]
    for pat in patterns:
        p = pat.lower()
        if fnmatch.fnmatch(low, p) or fnmatch.fnmatch(name, p):
            return True
        if p.endswith("/**") and (low == p[:-3] or low.startswith(p[:-2])):
            return True
    return False


def is_secret_path(path: str, cfg: dict) -> bool:
    if matches(path, cfg.get("secret_allow", [])):
        return False
    return matches(path, cfg.get("secret_paths", []))


# ---------------------------------------------------------------- content scans

def scan_text(text: str, cfg: dict, check_words: bool = True) -> List[str]:
    problems = []
    for pat in cfg.get("secret_patterns", []):
        if re.search(pat, text):
            problems.append(f"API Key/비밀값으로 보이는 문자열 (패턴 {pat[:18]}…)")
    low = text.lower()
    for word in (cfg.get("forbidden_words", []) if check_words else []):
        if word and word.lower() in low:
            problems.append("공개 저장소에 넣지 않기로 한 식별 단어 (목록: .claude/harness.local.json)")
            break
    return problems


# ---------------------------------------------------------------- contracts / docs

def open_contracts() -> List[Tuple[str, str]]:
    out = []
    cdir = ROOT / "docs" / "contracts"
    if not cdir.is_dir():
        return out
    for f in sorted(cdir.glob("C-*.md")):
        text = f.read_text(encoding="utf-8")
        status = re.search(r"^status:\s*(\S+)", text, re.M)
        if status and status.group(1) in ("열림", "open"):
            out.append((f.stem, text))
    return out


def oracle_edit_allowed() -> bool:
    return any(re.search(r"^oracle_edit:\s*approved", t, re.M) for _, t in open_contracts())


def find_id(item_id: str) -> Optional[str]:
    docs = ROOT / "docs"
    if not docs.is_dir():
        return None
    if item_id.startswith("C-"):
        for f in docs.glob(f"contracts/{item_id}*.md"):
            return f.read_text(encoding="utf-8")[:2500]
    row = re.compile(r"^\|\s*" + re.escape(item_id) + r"\s*\|")
    head = re.compile(r"^#+\s.*\b" + re.escape(item_id) + r"\b")
    for f in sorted(docs.rglob("*.md")):
        lines = f.read_text(encoding="utf-8").splitlines()
        for i, line in enumerate(lines):
            if row.match(line):
                return f"{f.relative_to(ROOT).as_posix()}: {line}"
            if head.match(line):
                block = "\n".join(lines[i:i + 15])
                return f"{f.relative_to(ROOT).as_posix()}:\n{block}"
    return None


# ---------------------------------------------------------------- git / tests

def git(*args: str) -> str:
    try:
        return subprocess.run(["git", *args], cwd=ROOT, capture_output=True, text=True,
                              encoding="utf-8", errors="replace", timeout=30).stdout
    except (OSError, subprocess.TimeoutExpired):
        return ""


def changed_paths() -> List[str]:
    out = []
    for line in git("status", "--porcelain", "--untracked-files=all").splitlines():
        if len(line) > 3:
            out.append(line[3:].split(" -> ")[-1].strip('"'))
    return out


def staged_paths() -> List[str]:
    return [p for p in git("diff", "--cached", "--name-only", "--diff-filter=ACMR").splitlines() if p]


def tests_exist(cfg: dict) -> bool:
    return any((ROOT / d).is_dir() and any((ROOT / d).rglob("test_*.py")) for d in cfg.get("test_dirs", []))


def run_tests(cfg: dict, timeout: int = 300) -> Tuple[bool, str]:
    cmd = cfg.get("test_command") or []
    if not cmd or not tests_exist(cfg):
        return True, "테스트 없음 (건너뜀)"
    try:
        r = subprocess.run(cmd, cwd=ROOT, capture_output=True, text=True, encoding="utf-8",
                           errors="replace", timeout=timeout)
    except FileNotFoundError:
        return False, f"테스트 명령을 실행할 수 없음: {' '.join(cmd)}"
    except subprocess.TimeoutExpired:
        return False, f"테스트가 {timeout}초 안에 끝나지 않음"
    tail = "\n".join((r.stdout + r.stderr).strip().splitlines()[-15:])
    return r.returncode == 0, tail


# ---------------------------------------------------------------- hook I/O

def read_event() -> dict:
    # Claude Code sends UTF-8. Windows Python would decode stdin with the ANSI code page (e.g. cp949)
    # and garble Korean text, so read bytes and decode explicitly.
    raw = sys.stdin.buffer.read().decode("utf-8", errors="replace")
    return json.loads(raw) if raw.strip() else {}


def emit(obj: dict) -> None:
    print(json.dumps(obj, ensure_ascii=False))


def deny(reason: str) -> int:
    emit({"hookSpecificOutput": {"hookEventName": "PreToolUse",
                                 "permissionDecision": "deny",
                                 "permissionDecisionReason": f"[harness] {reason}"}})
    return 0


# ---------------------------------------------------------------- PreToolUse

def check_bash(command: str, cfg: dict) -> Optional[str]:
    for rule in cfg.get("bash_deny", []):
        if re.search(rule["pattern"], command, re.I):
            return rule["reason"]
    problems = scan_text(command, cfg)
    if problems:
        return problems[0]
    return None


def edit_payload(tool: str, ti: dict) -> str:
    if tool == "Write":
        return ti.get("content", "")
    if tool == "Edit":
        return ti.get("new_string", "")
    if tool == "MultiEdit":
        return "\n".join(e.get("new_string", "") for e in ti.get("edits", []))
    if tool == "NotebookEdit":
        return ti.get("new_source", "")
    return ""


def check_file_tool(tool: str, ti: dict, cfg: dict) -> Optional[str]:
    path = rel(ti.get("file_path") or ti.get("notebook_path") or ti.get("path") or "")
    if path is None:
        return None
    if is_secret_path(path, cfg):
        return f"{path}: 비밀값 파일은 Agent가 읽거나 쓰지 않음 (.env는 사람이 직접 관리)"
    if tool == "Read":
        return None
    if matches(path, cfg.get("protected_paths", [])):
        return (f"{path}: 하네스·운영지침 파일은 Agent가 직접 고치지 않음. "
                "바꿀 내용을 사람에게 제안하고 결정(D-xx)을 받을 것")
    if matches(path, cfg.get("product_paths", [])) and cfg.get("phase") != "build":
        return (f"{path}: 현재 단계는 '{cfg.get('phase')}'. 요구사항 기준선 확정(build 단계) 전에는 "
                "제품 코드를 쓰지 않음 (D-07)")
    if matches(path, cfg.get("oracle_paths", [])) and not oracle_edit_allowed():
        return (f"{path}: 테스트 오라클(기대 결과)은 명세에서 나오며 Agent가 임의로 바꾸지 않음. "
                "열린 Contract에 'oracle_edit: approved (D-xx)'가 있어야 함")
    private = matches(path, cfg.get("private_paths", []))
    problems = scan_text(edit_payload(tool, ti), cfg, check_words=not private)
    if problems:
        return f"{path}: " + problems[0]
    return None


def cmd_pre_tool() -> int:
    cfg = load_config()
    ev = read_event()
    tool = ev.get("tool_name", "")
    ti = ev.get("tool_input") or {}
    if tool == "Bash":
        reason = check_bash(ti.get("command", ""), cfg)
    elif tool in ("Read", "Write", "Edit", "MultiEdit", "NotebookEdit"):
        reason = check_file_tool(tool, ti, cfg)
    else:
        reason = None
    return deny(reason) if reason else 0


# ---------------------------------------------------------------- PostToolUse

def cmd_post_tool() -> int:
    cfg = load_config()
    ev = read_event()
    ti = ev.get("tool_input") or {}
    path = rel(ti.get("file_path") or "")
    if not path or not path.endswith(".py") or cfg.get("phase") != "build":
        return 0
    if not (matches(path, cfg.get("product_paths", [])) or matches(path, [d + "/**" for d in cfg.get("test_dirs", [])])):
        return 0
    ok, tail = run_tests(cfg, timeout=120)
    emit({"hookSpecificOutput": {"hookEventName": "PostToolUse",
                                 "additionalContext": f"[harness] 수정 후 테스트: {'통과' if ok else '실패'}\n{tail}"}})
    return 0


# ---------------------------------------------------------------- Stop

def archive_transcript(ev: dict, cfg: dict) -> None:
    src, dest_dir = ev.get("transcript_path"), cfg.get("transcript_dir")
    if not src or not dest_dir:
        return
    try:
        import shutil
        from datetime import datetime
        dst = ROOT / dest_dir
        dst.mkdir(parents=True, exist_ok=True)
        name = f"{datetime.now():%Y%m%d}-{str(ev.get('session_id', 'session'))[:8]}.jsonl"
        shutil.copyfile(src, dst / name)
    except OSError:
        pass


def cmd_stop() -> int:
    cfg = load_config()
    ev = read_event()
    archive_transcript(ev, cfg)
    if ev.get("stop_hook_active"):
        return 0
    changed = changed_paths()
    code_changed = [p for p in changed
                    if matches(p, cfg.get("product_paths", [])) or matches(p, [d + "/**" for d in cfg.get("test_dirs", [])])]
    if not code_changed:
        return 0
    ok, tail = run_tests(cfg)
    if not ok:
        emit({"decision": "block", "reason": f"[harness] 테스트가 통과하지 않아 끝낼 수 없음.\n{tail}"})
        return 0
    trace = cfg.get("trace_path", "docs/trace.md")
    if cfg.get("stop_require_record") and trace not in changed:
        emit({"decision": "block",
              "reason": f"[harness] 코드가 바뀌었지만 추적표({trace})가 그대로임. 바뀐 코드가 어느 요구를 구현했고 "
                        "무엇으로 확인했는지(테스트·증빙) 그 행에 적은 뒤 끝낼 것"})
    return 0


# ---------------------------------------------------------------- context hooks

def absolute_rules() -> Optional[str]:
    agents = ROOT / "AGENTS.md"
    if not agents.exists():
        return None
    m = re.search(r"^## 절대 규칙.*?\n(.*?)(?=\n## |\Z)", agents.read_text(encoding="utf-8"), re.S | re.M)
    return m.group(1).strip() if m else None


def append_log(cfg: dict, cells: List[str]) -> None:
    rel_path = cfg.get("prompt_log")
    if not rel_path:
        return
    try:
        log = ROOT / rel_path
        log.parent.mkdir(parents=True, exist_ok=True)
        if not log.exists():
            log.write_text("# 사람의 지시 기록 (Hook이 자동으로 남김, 로컬 전용)\n\n"
                           "| 시각 | 세션 | 지시 (앞부분) |\n|---|---|---|\n", encoding="utf-8")
        with log.open("a", encoding="utf-8", errors="replace") as f:
            f.write("| " + " | ".join(cells) + " |\n")
    except OSError:
        pass


def now_stamp() -> str:
    from datetime import datetime
    return datetime.now().strftime("%Y-%m-%d %H:%M")


def cmd_session_start() -> int:
    cfg = load_config()
    ev = read_event()
    append_log(cfg, [now_stamp(), str(ev.get("session_id", ""))[:8],
                     f"(세션 시작: {ev.get('source', '')}, 모델 {ev.get('model', '알 수 없음')})"])
    lines = [f"[harness] 단계: {cfg.get('phase')} (제품 코드는 build 단계에서만)"]
    rules = absolute_rules()
    if rules:
        lines.append("[harness] AGENTS.md 절대 규칙 (AGENTS.md가 문맥에 없으면 먼저 읽을 것):\n" + rules)
    if (ROOT / "private" / "HANDOFF.md").exists():
        lines.append("[harness] 이전 Agent의 이관 문서: private/HANDOFF.md")
    contracts = open_contracts()
    if contracts:
        lines.append("[harness] 열린 Contract:")
        for cid, text in contracts:
            done = re.search(r"^## Done when\s*\n(.*?)(?:\n## |\Z)", text, re.S | re.M)
            title = re.search(r"^#\s+(.+)$", text, re.M)
            lines.append(f"- {cid}: {title.group(1) if title else ''}")
            if done:
                lines.append("  Done when: " + " / ".join(l.strip("- ").strip() for l in done.group(1).strip().splitlines() if l.strip()))
    else:
        lines.append("[harness] 열린 Contract 없음: 일을 시작하기 전에 Contract부터 열 것")
    dec = ROOT / "docs" / "decisions.md"
    if dec.exists():
        rows = [l for l in dec.read_text(encoding="utf-8").splitlines() if re.match(r"^\|\s*D-\d+", l)]
        if rows:
            lines.append("[harness] 최근 결정:")
            lines += [r[:200] for r in rows[-5:]]
    status = git("status", "--short")
    if status.strip():
        lines.append("[harness] 커밋 안 된 변경:\n" + "\n".join(status.splitlines()[:15]))
    print("\n".join(lines))
    return 0


def redact(text: str, cfg: dict) -> str:
    for pat in cfg.get("secret_patterns", []):
        text = re.sub(pat, "[비밀값 가림]", text)
    return text


def log_prompt(ev: dict, cfg: dict) -> None:
    prompt = (ev.get("prompt") or "").strip()
    if not prompt:
        return
    line = redact(prompt, cfg).replace("|", "/").replace("\r", " ").replace("\n", " ⏎ ")
    if len(line) > 400:
        line = line[:400] + " …"
    append_log(cfg, [now_stamp(), str(ev.get("session_id", ""))[:8], line])


def cmd_prompt() -> int:
    cfg = load_config()
    ev = read_event()
    log_prompt(ev, cfg)
    ids = []
    for m in re.finditer(cfg.get("id_pattern", r"\b[A-Z]{1,3}-\d{2,3}\b"), ev.get("prompt", "")):
        if m.group(0) not in ids:
            ids.append(m.group(0))
    found = []
    for item in ids[:8]:
        text = find_id(item)
        if text:
            found.append(f"### {item}\n{text}")
    if found:
        ctx = "[harness] 프롬프트에 나온 ID의 현재 기록:\n\n" + "\n\n".join(found)
        emit({"hookSpecificOutput": {"hookEventName": "UserPromptSubmit", "additionalContext": ctx[:9500]}})
    return 0


# ---------------------------------------------------------------- git hooks

def cmd_pre_commit() -> int:
    cfg = load_config()
    errors = []
    for path in staged_paths():
        if is_secret_path(path, cfg):
            errors.append(f"{path}: 비밀값 파일은 커밋하지 않음")
            continue
        if matches(path, cfg.get("private_paths", [])):
            errors.append(f"{path}: private/는 로컬 전용 자료라 커밋하지 않음")
            continue
        if matches(path, cfg.get("product_paths", [])) and cfg.get("phase") != "build":
            errors.append(f"{path}: 기준선 확정 전(단계 {cfg.get('phase')})에는 제품 코드를 커밋하지 않음 (D-07)")
        blob = git("show", f":{path}")
        for p in scan_text(blob, cfg):
            errors.append(f"{path}: {p}")
    if errors:
        print("[harness] 커밋 거부:\n" + "\n".join("  - " + e for e in errors), file=sys.stderr)
        return 1
    return 0


AI_TRAILER = re.compile(r"co-authored-by:.*(claude|anthropic|noreply@anthropic)|generated with \[?claude", re.I)


def cmd_commit_msg(msg_file: str) -> int:
    cfg = load_config()
    msg = "\n".join(l for l in Path(msg_file).read_text(encoding="utf-8").splitlines() if not l.startswith("#"))
    errors = []
    if AI_TRAILER.search(msg):
        errors.append("AI 작성자 표기(Co-Authored-By 등)를 넣지 않음 (D-10)")
    if not re.search(cfg.get("id_pattern", r"\b[A-Z]{1,3}-\d{2,3}\b"), msg):
        errors.append("커밋 메시지에 추적 ID(D-xx, C-xx, FR-xx 등)가 하나 이상 있어야 함")
    staged = staged_paths()
    if any(matches(p, cfg.get("protected_paths", [])) for p in staged) and not re.search(r"\bD-\d{2,3}\b", msg):
        errors.append("하네스·운영지침 파일을 바꾸는 커밋은 근거 결정(D-xx)을 메시지에 적어야 함")
    if errors:
        print("[harness] 커밋 메시지 거부:\n" + "\n".join("  - " + e for e in errors), file=sys.stderr)
        return 1
    return 0


def cmd_pre_push() -> int:
    cfg = load_config()
    if cfg.get("phase") != "build":
        return 0
    ok, tail = run_tests(cfg, timeout=600)
    if not ok:
        print("[harness] push 거부: 테스트 실패\n" + tail, file=sys.stderr)
        return 1
    return 0


def cmd_scan_tree() -> int:
    cfg = load_config()
    errors = []
    for path in git("ls-files").splitlines():
        if is_secret_path(path, cfg):
            errors.append(f"{path}: 비밀값 파일이 추적되고 있음")
            continue
        f = ROOT / path
        if f.is_file() and f.stat().st_size < 2_000_000:
            try:
                text = f.read_text(encoding="utf-8")
            except (UnicodeDecodeError, OSError):
                continue
            for p in scan_text(text, cfg):
                errors.append(f"{path}: {p}")
    if errors:
        print("[harness] 저장소 검사 실패:\n" + "\n".join("  - " + e for e in errors), file=sys.stderr)
        return 1
    print("[harness] 저장소 검사 통과")
    return 0


COMMANDS = {
    "session-start": cmd_session_start,
    "prompt": cmd_prompt,
    "pre-tool": cmd_pre_tool,
    "post-tool": cmd_post_tool,
    "stop": cmd_stop,
    "pre-commit": cmd_pre_commit,
    "pre-push": cmd_pre_push,
    "scan-tree": cmd_scan_tree,
}


def main(argv: List[str]) -> int:
    if len(argv) < 2:
        print(__doc__)
        return 2
    if argv[1] == "commit-msg":
        return cmd_commit_msg(argv[2])
    fn = COMMANDS.get(argv[1])
    if not fn:
        print(f"unknown subcommand: {argv[1]}", file=sys.stderr)
        return 2
    return fn()


if __name__ == "__main__":
    sys.exit(main(sys.argv))
