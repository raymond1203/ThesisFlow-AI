# 작업 하네스 설계

- 버전: v0.5 (AGENTS.md 단일화, private/ 처리, 이관, 보고서 재료 자동화, 세션 기록, Windows 한글 입력 수정)
- 단계: 7단계 산출물을 앞당겨 작성. 구현 전에 Agent를 통제하는 장치를 먼저 둔다 (D-07).
- 적용된 파일: `AGENTS.md`, `.claude/settings.json`, `.claude/harness.json`, `.claude/hooks/`, `.claude/skills/`, `.githooks/`

---

## 1. 목적과 원칙

| 원칙 | 하네스에서의 뜻 |
|---|---|
| 지침은 부탁, Hook은 강제 | `AGENTS.md`는 판단이 필요한 규칙만 얇게. 반드시 지켜야 하는 것은 결정론적 코드(Hook)로 막는다 |
| 지침이 입력에 들어감 ≠ 지침을 지킴 | "테스트했다"는 말이 아니라 실행 기록·커밋·증빙 파일로 확인한다 |
| 확률적 판단 위에 결정론 규칙 | 무엇을 할지는 모델이 정하고, 해도 되는지·끝내도 되는지는 코드가 정한다 |
| 사람은 루프 밖에서 시스템을 설계 | 사람은 결정·승인·기준선·단계 전환을 맡고, 루프 안의 반복은 Agent와 Hook이 돈다 |
| 리뷰 대상은 diff가 아니라 산출물과 증빙 | Contract의 Done when, 테스트 오라클, Evidence, Inspection 보고서로 확인한다 |

## 2. 작업 구조 (누가 어디서 도는가) — D-16

```
 사람 (결정권자·오케스트레이터)
   - 결정·승인·Key·단계 전환·하네스 반영
   - Claude Code에 Contract를 맡기고 결과를 검토
   │
   ├──▶ 주 작업 Agent: Claude Code (로컬, 이 폴더에서 실행)
   │      - 기획 토론 → 요구공학 → 분석·설계 → 구현 → README → 제출 문서 재료
   │      - .claude/ 하네스 전체가 자동 적용 (AGENTS.md, Hook, 권한, 스킬)
   │
   ├──▶ Inspector: Codex (codex exec -s read-only, worktree) / Claude: 앱의 새 세션(I-02~I-04), 맥락 없는 하위 Agent(I-05~, D-75)
   │      - 기준선과 마일스톤 끝 독립 검토, AGENTS.md를 읽음
   │
   └──▶ 초기 설계 Agent: Claude (Cowork 대화, 클라우드) — 끝남
          - 자료 분석, 착수(0단계) 문서, 하네스 v0.1~v0.5, 이관 문서(private/HANDOFF.md)

 공통: git hook(커밋·push 시점, 누가 커밋하든). CI는 만들지 않음 (3절 L4)
```

- 주 작업 Agent는 프로젝트 폴더에서 실행한 Claude Code라서 `.claude/` 하네스가 **작업 내내 실제로 발동**한다.
- Claude Code 세션은 이전 대화를 모른다. 맥락은 문서(이관 문서·Contract·결정·명세)와 SessionStart·UserPromptSubmit Hook이 넣어 준다. 그래서 문서가 자기충족적이어야 한다 (Journal·Ledger를 쓰는 이유와 같음).
- 지침 파일은 `AGENTS.md` 하나다 (D-19). Claude Code 2.1.277+는 CLAUDE.md가 없으면 AGENTS.md를 읽는다. 업데이트 직후 첫 세션에는 읽히지 않을 수 있어서 SessionStart Hook이 AGENTS.md의 절대 규칙을 다시 넣는다.

**하네스 반영 이력 (D-15, D-27, D-29)**: 초기 작업에 쓴 원격 파일 도구는 `.claude/`에 쓰기를 거부해서, Agent가 `_install/dot-claude/`에 변경을 준비하고 `tools/install-harness` 스크립트로 반영했다 (첫 번째는 사람이 직접 실행, 두 번째는 사람의 지시로 로컬 Agent가 실행). 두 번째 반영 뒤 사람의 지시로 `tools/`와 `_install/`을 삭제했다.

- 지금은 `.claude/`의 보호 경로를 Hook이 막는다 (H-R04: 하네스·운영지침은 Agent가 직접 고치지 않음).
- v0.5 (D-28, D-29): Cowork Agent가 Windows 한글 입력 버그 수정과 세션 기록 기능을 `_install/dot-claude/`에 다시 준비했다. 사람의 지시로 로컬 Claude Code가 `tools/install-harness.ps1 -Yes`로 반영하고(하네스 시험 32개 통과), `tools/`와 `_install-applied-*/`를 지웠다.
- 다음 하네스 변경을 어떤 절차로 반영할지는 여전히 정하지 않았다. 지금까지는 Agent가 `_install/`에 준비 → 사람이 반영을 지시 → 반영 후 삭제 순서였다.
- `.claude/`를 커밋할 때는 메시지에 D-xx가 있어야 한다.

## 3. 통제 층

| 층 | 장치 | 성격 | 걸리는 대상 |
|---|---|---|---|
| L0 지침 | `AGENTS.md`(유일한 지침 파일), 스킬 | 부탁 (확률) | 모든 Agent |
| L1 Claude Code Hook | `.claude/settings.json` → `harness.py` | 강제 (도구 실행 전·후·종료) | 로컬 Claude Code 세션 |
| L2 권한 | `settings.json`의 allow/deny, `claude -p --permission-mode`, `codex -s read-only` | 강제 | 로컬 세션 |
| L3 git hook | `.githooks/` → `harness.py` | 강제 (커밋·push 시점) | 이 저장소에 커밋하는 모두 |
| L4 CI | 만들지 않음 (2026-12-15 기준. 계획은 GitHub Actions) | — | — |

git hook은 `--no-verify`로 건너뛸 수 있으므로 L1에서 `--no-verify`를 막는다. 계획한 L4(CI)는 만들지 않아, Claude Code 밖(사람의 터미널, Codex)에서 `--no-verify`로 만든 커밋을 다시 잡는 층은 없다(알려진 한계). 대신 pre-push가 전체 시험을 돌리고, push 때마다 Agent가 `scan-tree`·gitleaks·커밋 메시지 AI 표기 검사를 돌렸다 (D-63, E-04, E-05).

## 4. 단계 관문 (Phase Gate)

`.claude/harness.json`의 `phase`

| phase | 뜻 | 제품 코드 (`app/`, `frontend/`, `src/`) |
|---|---|---|
| `spec` | 기획~명세·설계 | 쓰기·커밋 금지 (L1, L3) |
| `build` | 구현 | 허용. 수정 후 테스트 자동 실행, 실패 시 종료 불가 |

단계 전환은 사람의 결정(D-xx)으로만 한다. `harness.json`은 보호 파일이라 Agent가 스스로 바꿀 수 없다 (L1). 바꾸는 커밋은 메시지에 D-xx가 있어야 한다 (L3).

## 5. 결정론 규칙 (Hook이 강제하는 것)

| ID | 규칙 | 근거 | L1 | L3 | 시험 |
|---|---|---|---|---|---|
| H-R01 | `rm -rf`, 재귀 삭제 금지 | 피해 범위 제한 | PreToolUse | — | test_h01 |
| H-R02 | `.env`·키 파일을 읽지도 쓰지도 않음 (`.env.example`만 허용) | D-02, 공개 저장소 | PreToolUse | pre-commit | test_h02, test_h10 |
| H-R03 | `spec` 단계에서 제품 코드 금지 | D-07 | PreToolUse | pre-commit | test_h03, test_h10 |
| H-R04 | 하네스·운영지침 파일은 Agent가 직접 수정하지 않음. 바꾸는 커밋은 D-xx 필요. **한계**: PreToolUse는 파일 도구(Write·Edit 등)만 막고, Bash로 복사·덮어쓰는 것은 막지 않는다 (I-01 F-E1, 보완 여부는 사람이 정함) | 전역·운영 규칙은 사람이 관리 | PreToolUse | commit-msg | test_h04, test_h11 |
| H-R05 | 테스트 오라클(`tests/oracle/`)은 승인된 Contract 없이 수정 금지 | 기대 결과를 Agent가 정하지 않음 | PreToolUse | — | test_h05 |
| H-R06 | API Key 문자열·식별 단어(학교·과목·학번)를 파일에 쓰지 않음 | 공개 저장소 조건 | PreToolUse | pre-commit | test_h06, test_h10 |
| H-R07 | force push, `--no-verify`, `reset --hard`, hook 경로 변경 금지 | 통제 장치 우회 방지 | PreToolUse | — | test_h07 |
| H-R08 | 커밋에 AI 작성자 표기 금지 | D-10 | PreToolUse | commit-msg | test_h07, test_h11 |
| H-R09 | 커밋 메시지에 추적 ID 필수 | 추적성 | — | commit-msg | test_h11 |
| H-R10 | build 단계: 코드 수정 후 테스트 자동 실행 | 지속적 테스트 | PostToolUse | pre-push | (build 단계) |
| H-R11 | 테스트 실패 상태로 종료 불가 | Stop 관문 | Stop | pre-push | (build 단계) |
| H-R12 | 코드가 바뀌었는데 추적표(`docs/trace.md`)가 그대로면 (D-26) 종료 전에 한 번 되돌림 | 결정·증빙 기록 | Stop | — | (build 단계) |

식별 단어 목록은 공개하면 안 되므로 `.claude/harness.local.json`(커밋 안 함)에 둔다.

## 6. Hook 이벤트별 로직

| 이벤트 | matcher | 하는 일 | 출력 |
|---|---|---|---|
| SessionStart | 전체 | 단계, AGENTS.md 절대 규칙, 이관 문서 안내, 열린 Contract와 Done when, 최근 결정 5개, 커밋 안 된 변경. 세션 시작을 로컬 지시 기록에 한 줄 남김 | 문맥으로 추가 (표준 출력) |
| UserPromptSubmit | 전체 | 사람의 지시를 로컬 지시 기록에 남김(비밀값 가림), 프롬프트의 ID(D-07, C-02, FR-03 …)를 찾아 그 기록을 붙임 | additionalContext |
| PreToolUse | Bash, Read, Write, Edit, MultiEdit, NotebookEdit | H-R01~R08 검사 | 위반 시 deny + 까닭 |
| PostToolUse | Write, Edit, MultiEdit | build 단계에서 코드·테스트 파일이 바뀌면 테스트 실행 | 결과를 additionalContext로 |
| Stop | 전체 | 대화 원본을 `private/transcripts/`에 보관. 코드가 바뀌었으면 테스트 → 실패면 block. 추적표가 그대로면 한 번 block (`stop_hook_active`면 통과해 무한 반복 방지) | decision: block + reason |

모든 Hook은 `sh .claude/hooks/py .claude/hooks/harness.py <명령>`으로 부른다. `py` 런처는 Windows Git Bash의 `py -3`, macOS·Linux의 `python3` 가운데 동작하는 것을 고른다 (이 PC의 Git Bash에서는 `python`/`python3`가 스토어 바로가기라 동작하지 않음을 확인). PreToolUse는 `onFailure: block`으로, Hook이 고장 나면 통과시키지 않고 막는다.

## 7. 기록 체계

| 기록 | 위치 | 쓰는 스킬 |
|---|---|---|
| 결정 D-xx (정한 사람 구분) | `docs/decisions.md` | 모든 단계 |
| Contract C-xx (Goal / Done when / Not allowed) | `docs/contracts/` | contract |
| 요구 FR/NFR/IF, 오라클 T-xx | `docs/srs.md`, `tests/oracle/` | spec-oracle |
| 증빙 E-xx (요구–테스트–결과–커밋) | `docs/evidence/` | evidence |
| Inspection I-xx (원문 보존) | `docs/inspection/` | inspection |
| 추적표 | `docs/trace.md` | trace |
| 조사 R-xx (사실과 해석 구분) | `docs/research.md` | — |
| Agent 세션 원장 S-xx (Agent·모델·권한·맡은 일) | `docs/sessions.md` | 세션 끝에 한 줄 |
| 사람의 지시 원문, 세션 시작 (자동) | 로컬 `private/prompt-log.md` | UserPromptSubmit·SessionStart Hook |
| 대화 원본 (자동) | 로컬 `private/transcripts/` | Stop Hook |

수업의 Ledger(결정–계약–증빙 원장)와 같은 역할을 마크다운 파일과 ID로 한다. H-03 참고.

## 8. 스킬

| 스킬 | 출처 | 왜 | 언제 |
|---|---|---|---|
| contract | 자체 | 작업 범위·완료 조건·금지 사항을 먼저 정함 | 작업 시작·변경·종료 |
| spec-oracle | 자체 | 기대 결과를 명세에서 뽑음 (Oracle Problem) | 테스트 작성 전 |
| evidence | 자체 | 요구–테스트–결과–커밋을 잇는 증빙 | 완료 주장 전 |
| inspection | 자체 | 새 세션·격리 worktree·회차 제한 검토 | 마일스톤 끝, 기준선 전 |
| trace | 자체 | 추적표·stale 관리 | 산출물이 바뀔 때 |
| submission-report | 자체 | 보고서 세 칸을 원천 파일에서 모아 초안 작성 (D-26) | 마감 전 |
| diagram-design | cathrynlavery (MIT) | UML·아키텍처·시퀀스·상태 다이어그램 | 분석·설계, README, PDF |
| frontend-design | anthropics (Apache-2.0) | 흔한 AI 느낌이 아닌 GUI | GUI 구현 |
| webapp-testing | anthropics (Apache-2.0) | Playwright로 GUI 동작 확인·캡처 | 화면 오라클, README 이미지 |
| claude-api | anthropics (Apache-2.0) | 모델 ID·출처 인용·스트리밍을 기억이 아니라 문서로 | LLM 연동 코드 |
| mcp-builder | anthropics (Apache-2.0) | 프로젝트 MCP 서버 작성 | 7단계 |
| test-driven-development | obra/superpowers (MIT) | 테스트 먼저 | 구현 |
| systematic-debugging | obra/superpowers (MIT) | 원인부터 찾음 | 실패 시 |
| verification-before-completion | obra/superpowers (MIT) | 증거 없이 완료 주장 금지 | 완료 전 |
| using-git-worktrees | obra/superpowers (MIT) | Inspection 격리 | Inspection |
| openui | thesysdev (라이선스 없음) | 생성형 UI 앱 구성 지침 | **로컬 전용 설치** (D-17, D-24). 스킬은 계속 로컬 참고만. 제품은 Next.js 화면에서 MIT인 `@openuidev/react-lang`을 씀 (D-48이 D-37 H-07을 바꾸고, 브라우저 번들 방식은 D-52가 다시 바꿈) |
| DESIGN.md | VoltAgent/awesome-design-md (MIT) | 화면 디자인 일관성 | 쓰지 않음. 루트에 자체 `DESIGN.md`를 씀 (D-37 H-06) |

## 9. MCP (계획, 만들지 않음)

상태 (2026-12-15): 아래 프로젝트 MCP 서버는 만들지 않았다. 화면 확인은 Playwright를 MCP가 아닌 Python 라이브러리로 시험에서 쓴다. 개발 중 Agent가 실제로 쓴 MCP(Claude Code 데스크톱 앱의 내장 브라우저·새 세션 시작, S-01의 PowerShell)는 사용자 계정·앱 쪽 연결이라 저장소에 설정이 없다. Context7은 월 한도 초과로 쓰지 못했다(R-10) (README "이 저장소의 Agent·Harness 설정").

| 서버 | 종류 | 도구 (안) | 왜 |
|---|---|---|---|
| trace | 프로젝트 MCP (stdio, Python) | `get(id)`, `list(kind, status)`, `links(id)` 읽기 전용 | Agent가 셸로 문서를 뒤지는 대신 ID로 기록을 조회. Inspector가 기준 문서를 정확히 찾음 |
| thesisflow | 프로젝트 MCP | 공시 검색, 재무 수치 조회 (제품 기능 재사용) | 테스트 오라클을 만들 때 실제 공시 값을 조회 |
| playwright | 외부 | 브라우저 조작·캡처 | GUI 화면 오라클, README 이미지 |

## 10. 역할·권한 (PDF "Agents 관점의 접근"용)

| 역할 | 누구 | 권한 | 허용 | 금지 |
|---|---|---|---|---|
| 결정권자·오케스트레이터 | 사람 | 전부 | 범위·기준선·단계 전환·하네스 반영·공개·Key, 구현 Agent에 Contract 배정 | — |
| 주 작업 Agent | Claude Code (로컬) | 사람이 고른 권한 모드 + allow 목록, Hook 적용 | Contract 범위의 문서·코드 작성, 테스트, 커밋 | 5절 L1 규칙 전부, 사람 승인 없는 push·공개 |
| 초기 설계 Agent | Claude (Cowork 대화) | 사람이 연결해 준 프로젝트 폴더의 파일 쓰기(`.claude/` 쓰기는 실행 환경이 거부), 사용자 PC의 PowerShell(사람이 설치한 MCP), 웹 검색·브라우저 (S-01) | 자료 분석, 착수 문서, 하네스 초안, 이관 문서 | 제품 코드, `.env`, 하네스 직접 반영 |
| Inspector | Codex (`codex exec -s read-only`), Claude: I-02~I-04는 앱의 새 세션(D-37), I-05·I-06은 이 대화의 맥락을 넘기지 않는 하위 Agent(D-75). 모두 별도 worktree | 읽기. 시험 실행은 Claude 쪽(Codex는 읽기 전용 sandbox라 시험을 못 돌린 회차가 있음, S-14) | 보고서 작성 | 파일 수정 |

## 11. 수업 개념과의 대응

| 개념 | 이 하네스에서 |
|---|---|
| Control Surface, Harness | 이 문서 전체 |
| AGENTS.md 전역/지역, 한계 | 전역(~/.claude)은 건드리지 않음. 지역은 사람과 합의해 작성, 보호 파일 |
| Tool Calling·Hook·MCP | 6절, 9절 |
| Sandbox·권한 | L2, Inspector 읽기 전용 |
| Contract (Done when / 해선 안 되는 것. Not allowed는 이 저장소의 표기) | contract 스킬, `docs/contracts/` |
| Traceability, Decision, Stale, Evidence, Gate | 7절, trace·evidence 스킬, 단계 관문 |
| Subprocess, Orchestration | `codex exec`, 앱의 새 세션 (H-01, H-02, D-37), I-05부터 Claude Inspector는 하위 Agent (D-75). `claude -p`는 CLI 로그인 만료로 쓰지 않음 |
| Ledger | 마크다운 기록 체계 (H-03) |
| Test Oracle | spec-oracle 스킬, 보호된 `tests/oracle/` |
| Inspection | inspection 스킬 (새 세션·worktree·회차 제한. 상한 3은 실습 과제 2에서 정한 값) |

## 12. 검증

- `harness.py` 오라클 테스트 32개: `.claude/hooks/tests/test_harness.py` (기대 결정은 5절 표에서 나옴)
- 실제 Claude Code에서 Hook이 걸리는지 확인: `docs/evidence/E-01-harness-check.md` (확인하지 않은 것 포함)

## 13. 토론했던 것 (H-01은 D-16, H-02~H-07은 D-37로 모두 결정됨)

| ID | 질문 | Agent 추천 |
|---|---|---|
| H-01 | 구현을 누가 하나? | **결정 (D-16)**: 로컬 Claude Code가 이어받아 기획 토론부터 구현·문서까지 한다. 사람이 오케스트레이터 |
| H-08 | 로컬 Claude Code 업데이트 | **결정 (D-20)**: 2.1.92 → 2.1.346 |
| H-10 | 개발 하네스를 공개 저장소에 넣을까? | **결정 (D-23)**: 넣는다. 로컬 전용 파일과 라이선스 없는 OpenUI 스킬만 제외 |
| H-09 | 커밋 작성자 표기 끄기 | `settings.json`에 `attribution.commit = ""` 추가 (v0.2). 설정이 무시되는 보고가 있어 commit-msg hook이 최종 관문 (**D-21**) |
| H-02 | Inspector 구성 | **결정 (D-37)**: Codex(다른 회사) 1명 + Claude Code 새 세션(앱의 별도 세션·별도 worktree·읽기만) 1명, 최대 3회차(실습 과제 2에서 정한 값), C-01 기준선과 M1·M2 끝. I-05부터 Claude 쪽은 맥락 없는 하위 Agent (D-75) |
| H-03 | Ledger 도구를 쓸까? | **결정 (D-37)**: 쓰지 않고 마크다운 기록 체계로 대체. 배포받은 도구 코드를 공개 저장소에 넣는 것이 애매하고, 이 세션에는 Hook이 걸리지 않아 자동 기록이 안 됨 |
| H-04 | 주석 정책 (강의: "에이전트와 코드 작성 시 주석을 남기지 마라") 채택? | **결정 (D-37)**: 채택. 단 공개 함수의 docstring에 요구 ID는 허용 |
| H-05 | 강제 규칙(5절)에 더하거나 뺄 것 | **결정 (D-37)**: 바꾸지 않음. 알려진 한계는 기록만 한다: F-E1(Bash로 보호 파일을 덮어쓰는 것은 못 막음), F-E2(읽기 전용 hook 경로 조회도 거절), 커밋 명령과 한 줄에 있는 뒤쪽 `-n`(예: `grep -n`)이나 그 옵션 이름이 든 글자를 hook 우회로 오인해 거절. 피하는 법: 커밋은 따로 실행하고, 그런 글자를 쓰는 스크립트는 파일로 만들어 실행 |
| H-06 | DESIGN.md 후보 | **결정 (D-37)**: 외부 후보를 쓰지 않고 자체 `DESIGN.md`(밝은 바탕, 정보 밀도 높은 금융 리서치 화면, 출처 표시를 가장 눈에 띄게) |
| H-07 | 생성형 UI(답변을 글이 아니라 화면 구성요소로) | **D-48·D-52로 바뀜**: Next.js 화면에서 OpenUI(`@openuidev/react-lang`, MIT)로 그리고 Claude가 OpenUI Lang을 씀 (처음 정한 브라우저 번들 방식은 D-52가 바꿈). 바꾸기 전 **결정 (D-37)**: Claude가 화면 구성을 도구 호출 JSON으로 고르고, 값은 코드가 계산 기록에서 채워 서버 템플릿(H-11)으로 그림. OpenUI 안 씀. 인용과 도구 호출을 한 요청에 함께 쓸 수 있는지는 M2 구현 때 확인(안 되면 구성 선택을 따로 호출) |
