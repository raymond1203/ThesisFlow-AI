# I-06 검토 지시서 — 최종 제출 점검 (C-02)

당신은 이 저장소의 Inspector다. `.claude/skills/inspection/SKILL.md`의 "Inspector가 할 일"만 한다. 파일을 고치지 않는다. 비밀 파일(저장소 루트의 점으로 시작하는 환경 파일), `private/`, `.claude/harness.local.json`, `.claude/settings.local.json`은 읽지 않는다. 최대 3회차 가운데 1회차다 (D-64).

## 대상
- 이 worktree의 HEAD (main). 저장소 전체가 대상이다. 제출물은 이 공개 저장소와 PDF 1개(사람이 로컬에서 씀, 저장소에 없음)다.
- 주로 볼 것: `README.md`, `AGENTS.md`, `DESIGN.md`, `.claude/`(설정·Hook·스킬), `.githooks/`, `docs/`(특히 `trace.md`, `milestones/`, `contracts/`, `decisions.md`, `worklog.md`, `sessions.md`, `harness-design.md`, `evidence/`), `compose.yaml`·`frontend/Dockerfile` 등 Dockerfile, `pyproject.toml`, `frontend/package.json`

## 기준 문서
- Contract `docs/contracts/C-02-final-submission.md`의 Done when A-01~A-18과 "A-16 체크리스트". 이번 검토의 주된 기준은 **A-07**(실제로 쓴 Agent/Harness 설정이 저장소에 있고 README가 설명함)과 **A-08**(README·문서의 설명과 저장소 내용 사이에 빠지거나 어긋난 것이 없음)이다.
- `AGENTS.md`의 절대 규칙과 "제출 보고서 재료" 표(D-26)
- 결정 `docs/decisions.md` (특히 D-10, D-18, D-21, D-23, D-26, D-30, D-31)

## 알아 둘 것
- 마감은 2026-12-15다. "더 하면 좋은 것"보다 "제출 요건을 못 지켰거나, 문서가 저장소·사실과 다른 것"을 먼저 짚어 달라.
- 이미 확인한 것 (원문은 `docs/evidence/E-04/`, `docs/evidence/E-05/`): 저장소 공개(로그인 없이 열림), GitHub에서 새로 clone한 `1a407a8`에서 README 절차 뒤 전체 시험 통과와 오프라인 Compose 실행, git 이력 전체 gitleaks 0건, 이력 속 파일 내용의 식별 단어·비밀값 패턴 0건, 커밋 메시지 AI 작성자 표기 0건. 이것들을 다시 돌릴 필요는 없다. 원문과 문서의 설명이 맞는지는 봐도 된다.
- A-11~A-14는 PDF 항목이라 저장소로 판정하지 않는다. 다만 PDF 재료 파일(`docs/trace.md`, `docs/sessions.md`, `docs/harness-design.md` 10절, `docs/worklog.md`, 결정의 "정한 사람")이 서로·사실과 어긋나 PDF로 옮기면 틀린 말이 되는 곳은 짚어 달라. 사람의 기여를 지어내거나 부풀린 줄(worklog)이 있는지가 특히 중요하다 (A-14).
- 네트워크, Docker, npm, 실제 모드 시험(`THESISFLOW_REAL_TESTS=1`)은 쓰지 않는다. `uv run pytest -q`는 돌려도 되지만 필수는 아니다.
- 학교명·과목명 같은 식별 정보를 찾으면, 보고서에는 그 단어를 쓰지 말고 파일:줄만 적는다.

## 할 일 (우선순위 순)
1. **A-07**: README "이 저장소의 Agent·Harness 설정" 표와 실제 파일을 하나씩 대조한다. `AGENTS.md`, `.claude/settings.json`의 Hook 이벤트와 README가 말하는 동작, `.claude/hooks/harness.py`가 실제로 하는 일, `.githooks/` 세 파일, `.claude/harness.json`, `.claude/skills/`의 스킬 목록과 `THIRD_PARTY.md`, `.claude/launch.json`, MCP 줄. 실제로 쓴 설정 가운데 저장소나 README에서 빠진 것, README가 있다고 하는데 없는 것.
2. **A-08**: README와 문서가 가리키는 경로·명령·숫자가 저장소와 맞는지. 로컬 전용(무시되는) 경로는 그렇다고 밝혔는지. `docs/trace.md`의 구현·시험 칸이 있는 파일·시험을 가리키는지. Contract의 status와 증빙·세션 원장이 맞는지.
3. **A-16 체크리스트**: 항목마다 `docs/milestones/`의 어디가 그것인지, 빠진 것.
4. **A-09·A-10·A-17 (파일 수준)**: 추적 파일에 Key 같은 값, 로컬 절대 경로, 개인 이메일, 식별 정보, AI 작성자 표기 줄이 있는지. 규칙·검사 코드 안에서 그 문자열을 다루는 것은 위반이 아니다.
5. **A-15**: 실습 과제 1·2를 다른 주제로 했던 까닭과 선행 기획 주제로 진행했다는 사실이 저장소의 어디에 있는지 (PDF에 넣을 문장의 근거). README에 넣을지는 사람이 아직 정하지 않았다.

읽는 순서: Claude는 README에서 시작해 문서로, Codex는 `docs/contracts/C-02-final-submission.md`에서 시작해 README로 간다.

## 보고서
- 첫 줄: `# I-06 1회차 검토 보고서 — <Claude|Codex>`
- 맨 앞에 표: A-01~A-18마다 "충족 / 미충족(지적 번호) / 저장소로 판정하지 않음(PDF·사람)"
- 지적은 스킬의 형식(F-n: 심각도·범주·위치·근거·재현·최소 수정)을 따른다.
- 기준 문장 밖의 의견은 `## 참고 (판정에 넣지 않음)`
- 마지막 줄: `판정: 통과` 또는 `판정: 수정 요청 (지적 n건)`
- 작성 Agent가 이 원문을 고치지 않고 `docs/inspection/I-06-R1-<claude|codex>.md`에 저장한다.
