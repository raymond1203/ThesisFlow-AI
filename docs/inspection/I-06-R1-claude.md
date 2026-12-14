# I-06 1회차 검토 보고서 — Claude

대상: worktree HEAD `2d5bf43` (main). 읽는 순서: README → AGENTS.md → `.claude/` → `.githooks/` → docs.

| ID | 판정 | 근거 (요약) |
|---|---|---|
| A-01 | 저장소로 판정하지 않음 (원격 상태) | 네트워크를 쓰지 않았다. 저장소에 공개 여부를 확인한 원문이 없다 (F-8) |
| A-02 | 충족 | E-04: 새 clone `1a407a8`에서 README 절차를 따라 187 passed, 오프라인 Compose 통과. 그 뒤 `2d5bf43`까지는 문서만 바뀜 (`git diff --stat 1a407a8..HEAD`) |
| A-03 | 충족 | `app/`, `frontend/`, 시험, E-04 |
| A-04 | 충족 | README.md:8-41 |
| A-05 | 충족 | README.md:43-127 |
| A-06 | 충족 | `docs/images/m2-chat.png`, `docs/images/demo.png` (1440×900 PNG, README.md:6·106) |
| A-07 | 미충족 (F-1, F-4, F-5, F-6) | 설정 파일은 저장소에 있다. README의 설명에 빠진 것과 기록과 어긋난 것이 있다 |
| A-08 | 미충족 (F-1, F-2, F-3, F-6, F-7, F-10) | 문서끼리, 그리고 문서와 저장소가 어긋난다 |
| A-09 | 충족 (파일 수준) | 추적 파일에서 Key 패턴, 로컬 절대 경로, 개인 이메일을 찾지 못함(검색 결과 0건). E-05 gitleaks·이력 검사 0건. 작성자 이메일은 D-31 |
| A-10 | 충족 (E-05 기준) | E-05 이력 검사: 식별 단어 5개 0건, scan-tree 통과. 단어 목록은 로컬 파일이라 Inspector가 다시 찾지 않음 (참고 1) |
| A-11 | 저장소로 판정하지 않음 (PDF) | — |
| A-12 | 저장소로 판정하지 않음 (PDF) | 재료 `docs/trace.md`의 구현·시험 칸이 가리키는 파일은 모두 있음 (API 경로와 무시되는 `data/`·`private/`만 예외) |
| A-13 | 저장소로 판정하지 않음 (PDF) | 재료가 사실과 어긋남: F-2, F-3 |
| A-14 | 저장소로 판정하지 않음 (PDF·사람) | 재료 문구: F-9 |
| A-15 | 저장소로 판정하지 않음 (PDF, README에 넣을지 사람이 아직 정하지 않음) | 근거 위치는 아래 "A-15 근거 위치" |
| A-16 | 충족 | 체크리스트 위치는 아래 표. 문구 하나는 F-10 |
| A-17 | 충족 | 커밋 76개 메시지에서 `co-authored-by`·`generated with` 0건, 작성자·커미터는 모두 `raymond1203`. 파일 안의 표기 문자열은 규칙·검사 코드·시험뿐 |
| A-18 | 미충족 (F-8) | `docs/evidence/E-final-*.md`가 없고, E-05에는 요약이 없다 |

## A-07 대조 (README.md:149-164 ↔ 저장소)

| README 줄 | 실제 | 결과 |
|---|---|---|
| 운영 지침 `AGENTS.md` | 있음. 절대 규칙 6개가 README와 같음 | 맞음. 오래된 줄이 있음 (F-6) |
| Claude Code Hook | `.claude/settings.json`의 SessionStart·UserPromptSubmit·PreToolUse·PostToolUse·Stop → `harness.py` 각 명령 | 동작은 맞음. 빠진 것이 있음 (F-5) |
| git hook 3개 | `.githooks/` 3개 → `harness.py` | 파일 모드가 100644 (F-1) |
| `.claude/harness.json` | phase `build`, 보호 경로 | 맞음 |
| 스킬 15개 | `.claude/skills/` 아래 폴더 15개와 같음, 외부 스킬마다 라이선스 파일 있음 | 맞음. `THIRD_PARTY.md`와는 어긋남 (F-6) |
| `.claude/launch.json` | `uv run python -m app`, 포트 8000 | 맞음 |
| MCP | 저장소에 설정 없음 | 쓴 MCP의 목록이 기록과 어긋남 (F-4) |
| 하네스 시험 32개 (harness-design 12절) | `test_harness.py`의 `def test_` 32개 | 맞음 |

## A-16 체크리스트 위치

| 항목 | 위치 | 판정 |
|---|---|---|
| Tool 소개 | `docs/milestones/M1-plan.md` 1절 (M2-plan 1절) | 있음 |
| Motivation | M1-plan 2절 | 있음 |
| 아키텍처 이미지 1개 | `docs/milestones/img/m2-architecture.svg` (M2-plan 3절, `8b42b02`). M1-plan.md:40에 M1에서는 만들지 않았다고 적음 | 있음 |
| 타당성 평가 (네 질문) | `M1-feasibility.md` 1~4절, `M2-feasibility.md` 1~4절, M1-plan 4절 | 있음 |
| 첫 마일스톤 기준 (구현·제외·확인, 6주 가정을 바꾼 까닭) | M1-plan 5.1·5.2·5.3, M1-plan.md:72 | 있음 |
| MVP 기준과 결과 | `M1-result.md` 1절 | 있음 |
| 증빙 (무엇·커밋·결과·확인하지 않은 것) | M1-result 2절 | 있음 |
| Inspection 요약과 원문 | M1-result 3절, `docs/inspection/I-03-*` | 있음 |
| 달라진 것 | M1-result 4절 | 있음 |
| 최종 비교표 | `M2-result.md` 1절 "M1 기준 ↔ M2 기준 ↔ 최종" | 있음 |

## A-15 근거 위치

- `docs/decisions.md:27` D-18 (사람): 주제를 선행 기획 v0로 한다. 실습 과제 1·2의 다른 주제는 과제 취지를 잘못 이해한 것이었다. 이유 칸은 "담당자와 상의한 결과".
- `docs/worklog.md:9`: 사람이 담당자와 상의하고 주제를 정했다.
- `docs/milestones/M1-plan.md:3`: 실습 1·2를 다른 주제로 했기 때문에 실습 1 양식으로 다시 썼다.
- `docs/sessions.md:39`: S-01 라운드 2, 사람이 사정을 알려 줌.
- README에는 없다. 무엇을 잘못 이해했는지는 저장소에 없고, 로컬 과제 원문에만 있다고 C-02가 적고 있다.

## 지적

### F-1 git hook 파일에 실행 권한이 없어 macOS·Linux에서는 README 절차로 git hook이 켜지지 않음
- 심각도: 중간 / 범주: ② 결함
- 위치: `.githooks/commit-msg`, `.githooks/pre-commit`, `.githooks/pre-push` (index 모드 100644), README.md:157·163, AGENTS.md:98
- 근거: A-07·A-08 "README·문서의 설명과 저장소 내용 사이에 빠지거나 어긋난 것이 없다". README는 `git config core.hooksPath .githooks` 한 번이면 하네스가 켜지고 git hook이 "추적 ID 필수, AI 작성자 표기 거부, Key·식별 단어 검사, 단계 관문"을 한다고 말한다. README.md:164는 macOS/Linux 사용자도 안내한다. 그런데 git은 Unix에서 실행 권한이 없는 hook을 건너뛴다(`hint: ... hook was ignored because it's not set as executable`). Windows의 Git은 실행 권한을 보지 않아서 E-01은 Windows에서만 통과했다. `test_harness.py`는 `harness.py`를 직접 부르므로 이 문제를 잡지 못한다.
- 재현: `git ls-files -s .githooks` → 세 파일 모두 `100644`. Linux나 macOS에서 clone → `git config core.hooksPath .githooks` → `git commit --allow-empty -m "no id"` → 거절되지 않고 커밋된다.
- 최소 수정: `git update-index --chmod=+x .githooks/*`로 바꿔 커밋한다(보호 경로라 D-xx 필요). 아니면 README에 macOS/Linux용 `chmod +x .githooks/*` 한 줄을 더한다.

### F-2 하네스 설계 문서가 없는 CI(L4) 층을 있는 통제처럼 적음
- 심각도: 중간 / 범주: ④ 기록 불일치
- 위치: docs/harness-design.md:36, :58, :60, `.claude/hooks/harness.py:15` ("scan-tree … (CI)")
- 근거: A-08. A-13의 재료이기도 하다(harness-design은 보고서 ②의 원천, D-26). 문서는 "git hook → CI (push 후 같은 검사 반복)", "L4 CI | GitHub Actions (7단계에서 추가) | 강제 (push 후)", "`--no-verify`로 건너뛸 수 있으므로 … L4에서 같은 검사를 다시 돈다"고 적는다. 저장소에는 `.github/`가 없다. CI를 하지 않기로 한 결정도 decisions에 없다. 사람이나 Codex가 `--no-verify`로 커밋하면 이를 다시 잡는 층이 없다.
- 재현: `git ls-files | grep -c '^.github/'` → 0. `grep -n "GitHub Actions\|CI" docs/decisions.md` → 없음.
- 최소 수정: 3절 표와 2절·60줄을 "L4 CI: 만들지 않음(까닭)"으로 고치고, 그 사실을 결정으로 남긴다. 아니면 CI를 실제로 둔다(사람 결정).

### F-3 harness-design 10절(역할·권한)과 관련 문서가 실제 Agent 운용과 다름 (보고서 ② 원천)
- 심각도: 중간 / 범주: ④ 기록 불일치
- 위치: docs/harness-design.md:160, :159, :30, :56, :172, :190, :140, :195. docs/design.md:301 (H-02). `.claude/skills/inspection/SKILL.md:24`. docs/decisions.md:46 (D-37 상태 칸)
- 근거: A-08과 A-13("역할, 권한, 허용한 기능"). 브리프는 "PDF 재료 파일이 서로·사실과 어긋나 PDF로 옮기면 틀린 말이 되는 곳"을 짚으라고 했다.
  - Inspector 행(:160)은 Claude 쪽을 "Claude Code 새 세션 (앱의 별도 세션·별도 worktree, D-37)"으로 적는다. I-05 1·2회차(그리고 이번 I-06)는 맥락 없는 하위 Agent로 돌았다 (D-75 decisions.md:84, sessions.md:25·27, M2-result.md I-05 표). D-37의 상태 칸, design.md:301, :30 "Claude 새 세션 (dontAsk)", SKILL.md:24의 `claude -p`도 D-75를 반영하지 않았다.
  - 같은 행은 Codex의 권한을 "읽기, 테스트 실행"이라 적는다. 실제로는 "읽기 전용이라 `uv run pytest`는 못 돌림"이었다 (sessions.md:26).
  - 초기 설계 Agent 행(:159)은 권한을 "프로젝트 폴더의 문서 쓰기"로 적는다. sessions.md:12에 따르면 S-01은 "사용자 PC의 PowerShell(사람이 설치한 MCP), 웹 검색·브라우저"를 썼다. 그 세션은 Claude Code 업데이트를 실행했고(sessions.md:45, D-20 "Agent (실행)") 로컬 도구도 확인했다.
  - :140·:195는 제품이 "OpenUI 브라우저 번들"을 쓴다고 적는다. 실제로는 Next.js 안의 `@openuidev/react-lang`를 쓴다 (D-52, D-48 상태 "일부 바뀜", `frontend/package.json`). `app/static/`에 번들은 없다.
- 재현: 위 줄을 D-75, sessions.md:12·25·26·27, `frontend/package.json`과 나란히 읽는다.
- 최소 수정: 10절 표의 Inspector와 초기 설계 Agent 행을 sessions.md 기준으로 고치고(하위 Agent 사용 포함), 8·13절의 OpenUI 문구를 D-52에 맞춘다. D-37 상태 칸에 "H-02 호출 방식은 D-75로 바뀜"을 더한다. 스킬 파일(보호 경로)은 D-xx를 받아 고치거나, 한계로 적어 둔다.

### F-4 README의 MCP 줄이 조사 기록과 어긋나고, 실제로 쓴 MCP 하나가 빠짐
- 심각도: 중간 / 범주: ① 기준 미충족 (A-07) / ④
- 위치: README.md:161, docs/harness-design.md:145
- 근거: A-07 "실제로 쓴 … MCP … 저장소에 있고 README가 설명한다"(AGENTS.md:20 "설명과 대조해 빠진 것이 있으면 감점").
  - README는 Context7을 "(12-12, OpenUI·PostgreSQL·Next.js 문서 찾기)"에 썼다고 적는다. 그런데 바로 그 조사의 기록인 research.md:172 R-10(확인일 2026-12-13)에는 "Context7 문서 조회는 월 한도 초과로 쓰지 못했다"고 되어 있다. PostgreSQL·Next.js는 12-13의 D-52·D-53(decisions.md:61-62)에서야 정해졌으므로, 12-12에 그 문서를 찾았다는 것도 기록과 맞지 않는다. 세션 원장 어디에도 Context7 사용 기록은 없다.
  - 반대로 S-01이 쓴 "사용자 PC의 PowerShell(사람이 설치한 MCP)"(sessions.md:12)은 README의 MCP 목록에 없다.
- 재현: `grep -n "Context7" -r README.md docs` → README.md:161, harness-design.md:145, research.md:172만 나옴. sessions.md:12를 읽는다.
- 최소 수정: Context7을 실제로 쓴 날짜·세션·결과를 근거와 함께 sessions.md 또는 research에 남기고 README 문구를 맞춘다. 근거가 없으면 문구를 "시도했으나 한도 초과로 쓰지 못함(R-10)"으로 고친다. S-01의 PowerShell MCP를 MCP 줄에 더한다.

### F-5 README 하네스 표가 로컬 전용 설정과 일부 동작을 밝히지 않음
- 심각도: 낮음 / 범주: ① (A-07) / ④
- 위치: README.md:151, :156, :157
- 근거: A-07. 브리프 "로컬 전용(무시되는) 경로는 그렇다고 밝혔는지".
  - (a) README.md:157은 git hook이 "식별 단어 검사"를 한다고 적는다. 그런데 단어 목록은 커밋하지 않는 `.claude/harness.local.json`에만 있고(`.gitignore:8`, `harness.json:90`의 `"forbidden_words": []`, `harness.py:41-45`, harness-design.md:90), clone한 사람에게는 검사 대상이 비어 있다. 이 사실을 README가 밝히지 않는다. 역시 커밋하지 않는 `.claude/settings.local.json`(D-23)도 README에 없다.
  - (b) `.claude/settings.json:2-27`의 권한 allow/deny와 `attribution`·`includeCoAuthoredBy`(D-21 첫 번째 겹)가 README 표에 없다. README는 Hook만 적는다.
  - (c) README.md:156의 PreToolUse 설명에 식별 단어 거절이 빠졌다. 이번 검토에서도 Inspector의 첫 Bash 명령이 worktree 절대 경로 때문에 이 규칙에 걸렸다. README.md:157에는 pre-push 전체 시험, `private/` 커밋 거절, 보호 파일을 바꾸는 커밋의 D-xx 요구가 빠졌다.
  - (d) README.md:151은 Agent를 "Claude Code, 검토는 Codex도"로만 적는다. AGENTS.md와 하네스 v0.1~v0.5를 쓴 초기 설계 Agent(Cowork Claude, sessions.md:12, harness-design.md:33)가 빠졌다.
- 재현: README.md:149-164를 `.claude/settings.json`, `.gitignore:7-9`, `harness.py` `check_bash`·`cmd_pre_commit`·`cmd_pre_push`와 대조한다.
- 최소 수정: 표에 "권한·작성자 표기 설정" 행과 "로컬 전용: `.claude/harness.local.json`(식별 단어 목록), `.claude/settings.local.json`" 줄을 더하고, 빠진 동작을 짧게 보탠다. 초기 설계 Agent를 한 마디 언급한다.

### F-6 `THIRD_PARTY.md`와 `AGENTS.md`에 오래된 문장이 남아 있음
- 심각도: 낮음 / 범주: ④ 기록 불일치
- 위치: `.claude/skills/THIRD_PARTY.md:28`, `:24`, AGENTS.md:100, :78, :82
- 근거: A-08.
  - THIRD_PARTY.md:28의 "자체 스킬"에 submission-report가 없다. README.md:159와 harness-design.md:130은 자체 스킬로 적는다.
  - THIRD_PARTY.md:24는 DESIGN.md를 "설계 단계에서 하나를 골라 루트 `DESIGN.md`로 둔다"고 적는다. 실제 DESIGN.md는 자체 작성이다 (DESIGN.md:3, D-37 H-06, harness-design.md:141 "쓰지 않음").
  - AGENTS.md:100 "제품 설치·실행·테스트: build 단계에서 추가"는 단계가 이미 `build`이고(harness.json:3) README에 명령이 있는데도 그대로다. AGENTS.md:78 "루트 `DESIGN.md`가 생기면"은 DESIGN.md가 이미 있다. AGENTS.md:82 "OpenUI 채택 시"는 D-48로 이미 채택됐다.
- 재현: 해당 줄을 읽는다.
- 최소 수정: 해당 줄을 지금 상태로 고친다. 두 파일 모두 보호 경로라 D-xx를 받아 고친다.

### F-7 README의 형광펜 설명이 실제 동작·M2 결과와 다름
- 심각도: 낮음 / 범주: ④
- 위치: README.md:15
- 근거: A-08. README는 "인용을 누르면 원문이 열리고 인용 문장이 형광펜으로 보임"이라고 적는다. M2-result.md:129는 문장 단위 형광펜을 "하지 않음. … 형광펜이 구간 전체를 칠한다"고 적고, M1-result 4절도 같다. README 이미지 `docs/images/m2-chat.png`에서도 원문 패널의 구간 전체가 칠해져 있다.
- 재현: README.md:15와 M2-result.md:129를 읽고 `docs/images/m2-chat.png`를 연다.
- 최소 수정: "인용한 구간이 형광펜으로 보임(문장 단위는 다음 반복)"처럼 고친다.

### F-8 A-18 증빙이 아직 없고, Contract·브리프가 가리키는 최종 점검 기록이 없음
- 심각도: 중간 / 범주: ① 기준 미충족 (A-18) / ④
- 위치: docs/contracts/C-02-final-submission.md:36, :42, :43, :50, :51, :57. `docs/evidence/E-05/`. docs/milestones/M1-plan.md:40. docs/inspection/I-06-brief.md:16
- 근거: C-02 A-18 "위 항목을 마감 전에 하나씩 확인한 증빙이 `docs/evidence/`에 있다", 확인 방법 "`docs/evidence/E-final-*.md`".
  - `E-final-*.md`는 없다. E-05에는 검사 원문 5개만 있고 요약(요구–시험–결과–커밋)이 없다. C-02의 Evidence 칸은 "(마감 전 기록)" 그대로다.
  - A-01(공개 여부)을 확인한 원문이 저장소 어디에도 없다(`grep -rn "visibility\|PUBLIC" docs/evidence` → 0건). 브리프 :16은 E-04·E-05에 원문이 있다고 적는다.
  - A-07의 "대조표"(C-02:40)가 없다.
  - M1-plan.md:40은 "C-02 A-16 점검 E-05"를 근거로 들지만, E-05에는 A-16 기록이 없다.
- 재현: `git ls-files docs/evidence | grep -i "final\|E-05"` → E-05 아래 txt 5개뿐.
- 최소 수정: A-01~A-18을 한 줄씩 판정한 증빙 파일(E-05 요약 또는 E-final)을 쓴다. 공개 여부 확인 원문과 A-07 대조표를 넣고, C-02 확인 방법의 증빙 이름을 실제 파일과 맞춘다.

### F-9 worklog 몇 줄이 Agent가 제안한 결정을 사람이 "정함"으로만 적음 (A-14 재료)
- 심각도: 낮음 / 범주: ④
- 위치: docs/worklog.md:12 (D-11, D-12), :19 (D-23), :47 (D-49)
- 근거: AGENTS.md "사람의 기여를 지어내거나 부풀리지 않는다", worklog.md:4. 네 결정의 "정한 사람"은 모두 "Agent 제안 → 사람 승인"이다 (decisions.md:20, :21, :32, :58). D-23은 sessions.md:46에도 "하네스 공개 범위에 동의"로 적혀 있다. 다른 worklog 줄(:32, :33, :35, :52 등)은 "Agent 추천대로 승인함"으로 구분하는데, 이 줄들은 Claude 채택, 데모 모드, 공개 범위, M2 범위를 사람이 직접 정한 것처럼 읽힌다. PDF ③으로 옮기면 사람의 기여가 부풀려진다.
- 재현: 해당 worklog 줄과 decisions의 "정한 사람" 칸을 나란히 읽는다.
- 최소 수정: "Agent 추천(…)을 승인함" 또는 "Agent가 제시한 선택지에서 고름"으로 decisions와 같은 수준으로 적는다(사람이 확인).

### F-10 M2 결과가 이번 주제의 목적을 "실습 과제 1·2에서 세운 목적"이라고 적음
- 심각도: 낮음 / 범주: ④
- 위치: docs/milestones/M2-result.md:33
- 근거: A-15·A-16. "실습 과제 1·2에서 세운 목적(공시 근거로 답하고, 수치는 코드가 계산하고 …)"이라고 적었다. 그러나 실습 1·2는 다른 주제로 진행했다 (D-18 decisions.md:27, M1-plan.md:3). 이 목적은 실습 1 양식으로 이번 주제에 다시 쓴 M1 계획(12-12)에서 세운 것이다. 그대로 PDF에 옮기면 A-15 문장과 서로 부딪힌다.
- 재현: M2-result.md:33과 M1-plan.md:3을 나란히 읽는다.
- 최소 수정: "실습 1 양식으로 이번 주제에 세운 목적(M1 계획)"으로 고친다.

## 참고 (판정에 넣지 않음)

1. 검토 방식: 파일 읽기와 읽기 전용 git 명령만 썼다. `uv run pytest -q`와 하네스 시험은 돌리지 않았다. `.venv`나 임시 폴더를 만들고 패키지를 받으려 네트워크가 필요할 수 있어서다. 시험 결과는 E-04 원문(`pytest-clone-1a407a8.txt` 187 passed)을 대조만 했다. 식별 단어 목록은 로컬 파일이라 읽지 않았고, 그 단어를 다시 찾지도 않았다. 첫 Bash 명령은 worktree의 절대 경로에 든 식별 단어 때문에 PreToolUse에서 거절되었다(그 뒤 상대 경로로 작업). 끝난 뒤 worktree에서 `git status --porcelain`은 빈 출력이었고, HEAD는 `2d5bf43` 그대로다.
2. `docs/trace.md:35`의 NFR-04 "제외 (초안)"과 v0 유스케이스·인수 시험 표의 "(SRS v1.0 초안)" 표시가 그대로 남아 있다. SRS는 v1.1이고 NFR-04는 `docs/srs.md:156`에서 "제외"로 확정돼 있다. PDF ①로 옮길 때 "초안"을 떼거나 까닭을 적으면 좋겠다.
3. C-03에만 `closed:` 줄이 있고 C-01·C-04·C-05·C-06에는 없다 (status는 모두 "완료").
4. H-04(코드 주석 없음)와 달리 줄 주석이 몇 군데 있다: `app/__main__.py:15`, `app/main.py:108`, `tests/oracle/test_real_chat.py:32`.
5. M2-result 3절 I-05 표의 행 순서가 뒤섞여 있다 (2회차 두 행 다음에 1회차 Codex 행).
6. README 구조 절(README.md:131-147)에 `tests/regression/`이 없다. 외부 스킬 `mcp-builder`는 저장소에 있지만, 프로젝트 MCP를 만들지 않았으므로 실제로 쓰이지 않았다. README가 "넣어 둔 스킬"과 "실제로 쓴 스킬"을 나누지 않는다.

판정: 수정 요청 (지적 10건)
