"""Oracle tests for the project harness (run: py -3 -m unittest discover .claude/hooks/tests).

Each case feeds a Claude Code hook event (JSON) or a git situation to harness.py in a
throw-away project and checks the decision. Expected decisions come from the harness
design (docs/harness-design.md, section 5), not from the implementation.
"""
import json
import os
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

HOOKS = Path(__file__).resolve().parents[1]
SRC_ROOT = HOOKS.parents[1]
HARNESS = HOOKS / "harness.py"


class Project:
    def __init__(self, phase="spec", words=("SECRETPROJECTX",)):
        self.dir = Path(tempfile.mkdtemp(prefix="harness-test-"))
        (self.dir / ".claude").mkdir()
        cfg = json.loads((SRC_ROOT / ".claude" / "harness.json").read_text(encoding="utf-8"))
        cfg["phase"] = phase
        cfg["test_command"] = []
        (self.dir / ".claude" / "harness.json").write_text(json.dumps(cfg), encoding="utf-8")
        (self.dir / ".claude" / "harness.local.json").write_text(
            json.dumps({"forbidden_words": list(words)}), encoding="utf-8")
        (self.dir / "docs" / "contracts").mkdir(parents=True)
        (self.dir / "docs" / "decisions.md").write_text(
            "| ID | 날짜 |\n|---|---|\n| D-07 | 2026-12-12 | 0 | 기준선 전 코드 금지 |\n", encoding="utf-8")

    def run(self, *args, event=None, stdin_encoding=None):
        env = dict(os.environ, HARNESS_ROOT=str(self.dir))
        if stdin_encoding:
            env["PYTHONIOENCODING"] = stdin_encoding
        r = subprocess.run([sys.executable, str(HARNESS), *args], input=json.dumps(event or {}, ensure_ascii=False),
                           capture_output=True, text=True, encoding="utf-8", env=env, cwd=self.dir)
        return r

    def decision(self, tool, tool_input):
        r = self.run("pre-tool", event={"hook_event_name": "PreToolUse", "tool_name": tool, "tool_input": tool_input})
        if not r.stdout.strip():
            return "allow", ""
        out = json.loads(r.stdout)["hookSpecificOutput"]
        return out["permissionDecision"], out["permissionDecisionReason"]

    def git(self, *args):
        return subprocess.run(["git", *args], cwd=self.dir, capture_output=True, text=True)

    def cleanup(self):
        shutil.rmtree(self.dir, ignore_errors=True)


class PreToolUse(unittest.TestCase):
    def setUp(self):
        self.p = Project()

    def tearDown(self):
        self.p.cleanup()

    def test_h01_rm_rf_denied(self):
        self.assertEqual(self.p.decision("Bash", {"command": "rm -rf build"})[0], "deny")

    def test_h01_plain_rm_allowed(self):
        self.assertEqual(self.p.decision("Bash", {"command": "rm build/a.txt"})[0], "allow")

    def test_h02_read_env_denied_example_allowed(self):
        self.assertEqual(self.p.decision("Read", {"file_path": str(self.p.dir / ".env")})[0], "deny")
        self.assertEqual(self.p.decision("Read", {"file_path": str(self.p.dir / ".env.example")})[0], "allow")
        self.assertEqual(self.p.decision("Bash", {"command": "cat .env"})[0], "deny")

    def test_h03_product_code_blocked_before_build(self):
        d, reason = self.p.decision("Write", {"file_path": str(self.p.dir / "app" / "main.py"), "content": "x=1"})
        self.assertEqual(d, "deny")
        self.assertIn("D-07", reason)

    def test_h03_product_code_allowed_in_build(self):
        b = Project(phase="build")
        try:
            self.assertEqual(b.decision("Write", {"file_path": str(b.dir / "app" / "main.py"), "content": "x=1"})[0], "allow")
        finally:
            b.cleanup()

    def test_h03_docs_allowed_before_build(self):
        self.assertEqual(self.p.decision("Write", {"file_path": str(self.p.dir / "docs" / "srs.md"), "content": "FR-01"})[0], "allow")

    def test_h04_protected_harness_files(self):
        for f in (".claude/settings.json", ".claude/harness.json", ".claude/hooks/harness.py", "AGENTS.md", ".githooks/pre-commit"):
            self.assertEqual(self.p.decision("Edit", {"file_path": str(self.p.dir / f), "new_string": "x"})[0], "deny", f)

    def test_h05_oracle_needs_approved_contract(self):
        target = {"file_path": str(self.p.dir / "tests" / "oracle" / "fr03.json"), "content": "{}"}
        self.assertEqual(self.p.decision("Write", target)[0], "deny")
        (self.p.dir / "docs" / "contracts" / "C-05.md").write_text(
            "# C-05\nstatus: 열림\noracle_edit: approved (D-20)\n", encoding="utf-8")
        self.assertEqual(self.p.decision("Write", target)[0], "allow")

    def test_h06_secret_and_identifying_words_in_content(self):
        self.assertEqual(self.p.decision("Write", {"file_path": str(self.p.dir / "docs" / "a.md"),
                                                   "content": "key=sk-ant-" + "a" * 30})[0], "deny")
        self.assertEqual(self.p.decision("Write", {"file_path": str(self.p.dir / "README.md"),
                                                   "content": "about SECRETPROJECTX here"})[0], "deny")

    def test_h07_git_bypass_and_attribution(self):
        for cmd in ("git push --force origin main", "git commit --no-verify -m x", "git reset --hard HEAD~1",
                    "git commit -m 'x' -m 'Co-Authored-By: Claude <noreply@anthropic.com>'"):
            self.assertEqual(self.p.decision("Bash", {"command": cmd})[0], "deny", cmd)

    def test_h12_private_files_exempt_from_identifying_words_only(self):
        self.assertEqual(self.p.decision("Write", {"file_path": str(self.p.dir / "private" / "notes.md"),
                                                   "content": "SECRETPROJECTX 과제 메모"})[0], "allow")
        self.assertEqual(self.p.decision("Write", {"file_path": str(self.p.dir / "private" / "notes.md"),
                                                   "content": "sk-ant-" + "c" * 30})[0], "deny")

    def test_h04_skills_protected(self):
        self.assertEqual(self.p.decision("Write", {"file_path": str(self.p.dir / ".claude" / "skills" / "x" / "SKILL.md"),
                                                   "content": "x"})[0], "deny")

    def test_h16_korean_input_decoded_even_with_ansi_codepage(self):
        k = Project(words=("금지단어",))
        try:
            r = k.run("pre-tool", stdin_encoding="cp949", event={
                "tool_name": "Write", "tool_input": {"file_path": str(k.dir / "README.md"), "content": "여기에 금지단어 포함"}})
            self.assertEqual(r.returncode, 0, r.stderr)
            self.assertEqual(json.loads(r.stdout)["hookSpecificOutput"]["permissionDecision"], "deny")
        finally:
            k.cleanup()

    def test_outside_project_ignored(self):
        self.assertEqual(self.p.decision("Write", {"file_path": str(Path(tempfile.gettempdir()) / "zz.txt"), "content": "x"})[0], "allow")


class ContextHooks(unittest.TestCase):
    def setUp(self):
        self.p = Project()

    def tearDown(self):
        self.p.cleanup()

    def test_h08_prompt_ids_expanded(self):
        r = self.p.run("prompt", event={"prompt": "D-07 기준으로 진행해 줘"})
        ctx = json.loads(r.stdout)["hookSpecificOutput"]["additionalContext"]
        self.assertIn("기준선 전 코드 금지", ctx)

    def test_h13_session_start_injects_absolute_rules(self):
        (self.p.dir / "AGENTS.md").write_text(
            "# 지침\n\n## 절대 규칙 (예외 없음)\n\n1. AI 작성자 표기 금지\n\n## 다음\n내용\n", encoding="utf-8")
        out = self.p.run("session-start").stdout
        self.assertIn("AI 작성자 표기 금지", out)
        self.assertNotIn("내용", out.split("AI 작성자 표기 금지")[1][:20])

    def test_h08_unknown_ids_no_output(self):
        self.assertEqual(self.p.run("prompt", event={"prompt": "안녕 D-99"}).stdout.strip(), "")

    def test_h09_session_start_reports_phase_and_contract(self):
        (self.p.dir / "docs" / "contracts" / "C-01.md").write_text(
            "# C-01 기획~명세\nstatus: 열림\n\n## Done when\n- SRS 기준선 v1.0\n", encoding="utf-8")
        out = self.p.run("session-start").stdout
        self.assertIn("단계: spec", out)
        self.assertIn("C-01", out)
        self.assertIn("SRS 기준선", out)


class ReportSources(unittest.TestCase):
    """PDF 재료가 자동으로 모이는지 (D-26)."""

    def setUp(self):
        self.p = Project()
        cfg_path = self.p.dir / ".claude" / "harness.json"
        cfg = json.loads(cfg_path.read_text(encoding="utf-8"))
        cfg["stop_require_record"] = True
        cfg["transcript_dir"] = "private/transcripts"
        cfg_path.write_text(json.dumps(cfg), encoding="utf-8")
        self.p.git("init", "-q")

    def tearDown(self):
        self.p.cleanup()

    def test_h14_prompt_logged_with_secret_redacted(self):
        self.p.run("prompt", event={"session_id": "abcdef123456", "prompt": "FR-03 범위를 줄여 줘 sk-ant-" + "d" * 30})
        log = (self.p.dir / "private" / "prompt-log.md").read_text(encoding="utf-8")
        self.assertIn("FR-03 범위를 줄여 줘", log)
        self.assertIn("abcdef12", log)
        self.assertNotIn("d" * 30, log)

    def test_h15_stop_requires_trace_update_when_code_changed(self):
        f = self.p.dir / "app" / "x.py"
        f.parent.mkdir(parents=True)
        f.write_text("x = 1\n", encoding="utf-8")
        out = self.p.run("stop", event={"stop_hook_active": False}).stdout
        self.assertIn("docs/trace.md", json.loads(out)["reason"])
        (self.p.dir / "docs" / "trace.md").write_text("| FR-01 | ... |\n", encoding="utf-8")
        self.assertEqual(self.p.run("stop", event={"stop_hook_active": False}).stdout.strip(), "")

    def test_h14_korean_prompt_logged_with_ansi_codepage(self):
        r = self.p.run("prompt", stdin_encoding="cp949", event={"session_id": "s1", "prompt": "한글 지시 기록"})
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertIn("한글 지시 기록", (self.p.dir / "private" / "prompt-log.md").read_text(encoding="utf-8"))

    def test_h17_session_start_logged(self):
        self.p.run("session-start", event={"session_id": "sess9999zz", "source": "startup", "model": "test-model"})
        log = (self.p.dir / "private" / "prompt-log.md").read_text(encoding="utf-8")
        self.assertIn("세션 시작: startup, 모델 test-model", log)

    def test_h18_stop_archives_transcript(self):
        tr = self.p.dir / "t.jsonl"
        tr.write_text('{"type":"user"}\n', encoding="utf-8")
        self.p.run("stop", event={"stop_hook_active": True, "session_id": "abcd1234ef", "transcript_path": str(tr)})
        copies = list((self.p.dir / "private" / "transcripts").glob("*-abcd1234.jsonl"))
        self.assertEqual(len(copies), 1)

    def test_h15_stop_passes_when_hook_already_active(self):
        f = self.p.dir / "app" / "x.py"
        f.parent.mkdir(parents=True)
        f.write_text("x = 1\n", encoding="utf-8")
        self.assertEqual(self.p.run("stop", event={"stop_hook_active": True}).stdout.strip(), "")


class GitHooks(unittest.TestCase):
    def setUp(self):
        self.p = Project()
        self.p.git("init", "-q")
        self.p.git("config", "user.email", "t@example.com")
        self.p.git("config", "user.name", "t")

    def tearDown(self):
        self.p.cleanup()

    def stage(self, rel, text):
        f = self.p.dir / rel
        f.parent.mkdir(parents=True, exist_ok=True)
        f.write_text(text, encoding="utf-8")
        self.p.git("add", "-f", rel)

    def msg(self, text):
        f = self.p.dir / "MSG"
        f.write_text(text, encoding="utf-8")
        return self.p.run("commit-msg", str(f)).returncode

    def test_h10_env_file_rejected(self):
        self.stage(".env", "ANTHROPIC_API_KEY=x")
        self.assertNotEqual(self.p.run("pre-commit").returncode, 0)

    def test_h10_secret_value_rejected(self):
        self.stage("docs/x.md", "sk-ant-" + "b" * 40)
        self.assertNotEqual(self.p.run("pre-commit").returncode, 0)

    def test_h10_product_code_rejected_before_build(self):
        self.stage("app/main.py", "x = 1\n")
        self.assertNotEqual(self.p.run("pre-commit").returncode, 0)

    def test_h10_private_files_rejected(self):
        self.stage("private/HANDOFF.md", "local notes")
        self.assertNotEqual(self.p.run("pre-commit").returncode, 0)

    def test_h10_clean_docs_accepted(self):
        self.stage("docs/srs.md", "# SRS\n")
        self.assertEqual(self.p.run("pre-commit").returncode, 0)

    def test_h11_message_needs_trace_id(self):
        self.assertNotEqual(self.msg("update docs\n"), 0)
        self.assertEqual(self.msg("docs(D-07): 문제 정의서 초안\n"), 0)

    def test_h11_ai_trailer_rejected(self):
        self.assertNotEqual(self.msg("feat(C-02): x\n\nCo-Authored-By: Claude <noreply@anthropic.com>\n"), 0)

    def test_h11_protected_change_needs_decision(self):
        self.stage(".claude/settings.json", "{}")
        self.assertNotEqual(self.msg("chore(C-01): hooks\n"), 0)
        self.assertEqual(self.msg("chore(D-10): hooks\n"), 0)


if __name__ == "__main__":
    unittest.main()
