# E-05 최종 제출 점검 (C-02 A-01~A-18)

commit: 검사 원문은 `d4e7ec1`(C-06 완료)·`2d5bf43`(점검 중 문서 수정)·`442a13b`(I-06 처리) — 모두 작업 트리 깨끗한 상태에서 돌림. 이 문서를 고친 마지막 커밋은 문서만 더하며 pre-commit과 `gitleaks protect --staged`를 거침. 제품 코드와 README 실행 절차는 GitHub 새 clone으로 확인한 `1a407a8`과 같다 (`E-05/changes-since-1a407a8.txt`: 그 뒤 문서 밖에서 바뀐 것은 README의 마일스톤 상태 줄과 MCP 줄 둘뿐)
contract: C-02   requirements: A-01~A-18 (D-25)
작성: 2026-12-15, Claude Code (S-12 세션). 원문: `docs/evidence/E-05/`

## 항목별 결과

| ID | 확인한 방법 | 결과 | 원문 |
|---|---|---|---|
| A-01 공개 | `gh repo view` → `PUBLIC`. 로그인 없이 웹 페이지(HTTP 200)와 API(`private: false`). 로그인하지 않은 브라우저로 저장소 첫 화면을 열어 "Public" 표시와 README를 봄 | 충족 | `E-05/github-public.txt` |
| A-02 README만 보고 실행 | GitHub에서 새로 clone한 `1a407a8`에서 README "Docker 없이" 절차 뒤 전체 시험, README "Docker Compose" 절차를 내부 전용 네트워크로 끊고 데모 시나리오·M1 API (Key 없이 데모 모드). 실제 모드는 Key가 있는 사람 환경에서 E-04로 확인 | 충족 (그 뒤 README 실행 절차는 바뀌지 않음) | `E-04/pytest-clone-1a407a8.txt`, `E-04/clone-offline-1a407a8.txt`, `E-05/changes-since-1a407a8.txt` |
| A-03 실행 가능한 소스코드 | 같은 clone에서 187 passed, 6 skipped(실제 모드 시험), 화면 시험 14개 건너뜀 없음. 앱 실행은 위 Compose 확인 | 충족 | `E-04/pytest-clone-1a407a8.txt` |
| A-04 Why-What-How | README 절 "Why — 왜 만들었나", "What — 무엇을 하나", "How — 설치와 실행" (GitHub 화면에서도 같은 제목) | 충족 | `README.md`, `E-05/github-public.txt` |
| A-05 설치·실행 방법 | README "How": 방법 1 Docker Compose(Docker Desktop 또는 Engine + Compose 2.24 이상), 방법 2 uv(Python 3.12)·Node.js 24, 실제 모드 설정, 시험 명령 | 충족 | `README.md` |
| A-06 실행 화면 | README 맨 위 `docs/images/m2-chat.png`(M2 채팅창), M1 절 `docs/images/demo.png`. 로그인 없는 GitHub 화면에서 두 그림 모두 불러와짐(1440×900) | 충족 | `E-05/github-public.txt`, `E-05/links-2d5bf43.txt` |
| A-07 Agent/Harness 설정 | README 하네스 표 ↔ 추적 파일 대조(Agent), I-06 검토(Claude·Codex) | 설정 파일은 모두 저장소에 있음. README 설명의 빠짐·틀림(MCP 줄, 권한 설정, 로컬 전용 파일, Hook의 시험 조건)은 I-06 처리에서 고침. git hook 세 파일에 실행 권한이 없어 macOS·Linux에서 hook이 돌지 않던 것(I-06 Claude F-1)은 사람이 승인해(D-77) 파일 모드를 100755로 고침 |  아래 "A-07 대조", `docs/inspection/I-06-*` |
| A-08 문서 ↔ 저장소 | 상대 링크·그림 검사, 문서 속 경로 검사(Agent), I-06 검토(Claude·Codex) | 문서끼리·문서와 저장소가 어긋난 곳(CI 층, Inspector 운용, 형광펜, worklog 표현, 실습 목적 문구)은 I-06 처리에서 고침. `AGENTS.md`·`THIRD_PARTY.md`·`inspection` 스킬·`harness.py` 도움말의 오래된 문장(I-06 Claude F-2·F-3·F-6)은 사람이 승인해 고침 (D-77) |  `E-05/links-2d5bf43.txt`, 아래 "A-08 경로 검사", `docs/inspection/I-06-*` |
| A-09 Key·개인 정보 | `gitleaks git`(이력 전체, `442a13b`에서 커밋 77개) 0건, 이력 속 파일 내용 952개에 비밀값 패턴 0건, `scan-tree` 통과 (`d4e7ec1`에서도 같음). 커밋 작성자 이메일은 커밋 정보에만 있고(사람이 공개를 받아들임, D-31) 이력 속 어느 파일 내용에도 없음 | 충족 (사람이 직접 훑어보기는 남음) | `E-05/gitleaks-442a13b.txt`, `E-05/history-scan-442a13b.txt`, `E-05/scan-tree-442a13b.txt`, `E-05/personal-and-marker-d4e7ec1.txt` (그 전 실행: `*-d4e7ec1.txt`) |
| A-10 식별 정보 | 이력 속 파일 내용 952개와 커밋 메시지·작성자에 식별 단어 0건 (`442a13b`). 커밋마다 pre-commit이 같은 단어를 검사 | 충족. 사람이 실행을 허락한 검사로 이력 속 파일 경로 731개, 로컬 ref 10개·원격 ref 3개, GitHub 저장소 이름·설명·토픽에도 0건. 비밀 파일은 추적·이력 모두 0개, 무시 규칙에 걸림 | `E-05/history-scan-442a13b.txt`, `E-05/paths-refs-c6d5723.txt` |
| A-11~A-14 PDF | 사람이 로컬에서 씀 | 저장소로 판정하지 않음 | — |
| A-15 실습 1·2 주제 | 근거는 결정 D-18(주제를 바꾼 까닭, 사람), M1 계획 2절 끝(선행 기획 v0에서 나온 주제, D-32). PDF 문장은 사람이 씀. 사람이 정해 README "마일스톤" 절에도 "실습 과제와의 관계"로 넣음 | README 충족, PDF는 사람 | `docs/decisions.md`, `docs/milestones/M1-plan.md` |
| A-16 고도화 | 아래 "A-16 체크리스트" | 충족 (M1 아키텍처 그림은 M2에서 처음 만듦) | `docs/milestones/` |
| A-17 AI 작성자 표기 | 커밋 메시지 전체(`442a13b`에서 커밋 77개)에 표기 0건, 작성자 `raymond1203` 하나. 추적 파일 가운데 표기 문자열이 든 8개는 모두 규칙 문장·검사 코드·검사 시험이고 트레일러 꼴 줄은 0개 | 충족 | `E-05/ai-marker-442a13b.txt`, `E-05/personal-and-marker-d4e7ec1.txt` |
| A-18 점검 증빙 | 이 문서와 `E-05/`. C-02가 적은 이름 `E-final-*`은 이 문서로 바꿈 (I-06 Claude F-8, Codex F-2) | 충족 | — |

## A-07 대조

| README 표의 층 | 저장소 | 대조 |
|---|---|---|
| 운영 지침 | `AGENTS.md` (추적) | 있음. Claude Code·Codex 공용, `CLAUDE.md`는 두지 않음 (D-19). 오래된 문장 세 줄은 I-06 Claude F-6에 따라 고침 (D-77) |
| Claude Code Hook | `.claude/settings.json`(이벤트 5개: SessionStart, UserPromptSubmit, PreToolUse, PostToolUse, Stop) → `.claude/hooks/harness.py`, 하네스 시험 `.claude/hooks/tests/test_harness.py` | 있음 |
| git hook | `.githooks/` pre-commit, commit-msg, pre-push | 있음. 점검 때 파일 모드가 100644라 macOS·Linux에서는 실행되지 않았음 → 100755로 고침 (I-06 Claude F-1, D-77) |
| 권한·작성자 표기 | `.claude/settings.json`의 `permissions`(허용 7·거부 8), `attribution`·`includeCoAuthoredBy: false` | 있음. 점검 전 README 표에 없었음 → I-06 처리에서 더함 |
| 로컬 전용 | `.claude/harness.local.json`(식별 단어 목록), `.claude/settings.local.json`, `private/` | 무시 파일. 점검 전 README가 밝히지 않았음 → I-06 처리에서 더함 |
| 단계·보호 설정 | `.claude/harness.json` (추적). 로컬 전용 `.claude/harness.local.json`·`.claude/settings.local.json`은 무시 파일 (D-23) | 있음 |
| 스킬 | `.claude/skills/`에 README가 든 15개 모두 `SKILL.md` 추적, `THIRD_PARTY.md`. `openui`는 로컬에만 있고 무시 파일(라이선스 파일 없음) | 있음 |
| 미리보기 | `.claude/launch.json` | 있음 |
| MCP | 저장소 설정 없음. 프로젝트 MCP 서버는 만들지 않음 | 점검 전 README는 "(계획)"이라고만 써서 실제로 쓴 MCP가 빠져 있었다. `2d5bf43`에서 작성 Agent가 "Context7로 문서를 찾음"이라고 더했으나, I-06 Claude F-4가 짚은 대로 대화 기록의 Context7 호출 결과는 모두 "월 한도 초과" 오류였다(12-13 06:20 KST, `docs/research.md` R-10과 같음). I-06 처리에서 고친 README: 실제로 쓴 MCP는 Claude Code 데스크톱 앱이 붙여 주는 도구(내장 브라우저로 실행 화면 확인, 새 세션 시작으로 I-02~I-04 Claude Inspector)와 S-01의 PowerShell MCP, Context7은 불렀으나 쓰지 못함. 근거: 이 폴더의 Claude Code 대화 기록의 MCP 도구 호출과 그 결과, `docs/sessions.md` S-01·S-04 |

## A-08 경로 검사

- 상대 링크·그림: 저장소 markdown 61개(외부 스킬 폴더 제외, `442a13b`에서는 66개)에서 상대 링크 19개. 깨진 14개는 모두 `docs/inspection/I-04-R1-codex.md`의 `파일:줄` 꼴 링크다. 가리키는 파일은 모두 있고, 보고서 원문은 고치지 않는다 (원문 보존). README 그림 2개는 있음 (`E-05/links-2d5bf43.txt`, `E-05/links-442a13b.txt`).
- 문서 속 백틱 경로: 문서 28개(외부 스킬·Inspection 원문 제외)의 경로 727개 가운데 저장소에 없는 30개를 하나씩 봤다. 로컬 전용(`private/`, `data/`, `.local.json`, `node_modules`, `.next`)이거나, 일부러 막힌 파일(E-01의 Hook 시험 대상), 지운 폴더의 이력(`tools/`, D-27), 두지 않기로 한 파일(`CLAUDE.md`, D-19)이다. 하나(`docs/milestones/img/m1-architecture.svg`)는 M1 계획이 "만든다"고 했지만 만들지 않은 그림이라 M1 계획에 덧붙임을 달았다 (`2d5bf43`).

## A-16 체크리스트

| 항목 | 위치 |
|---|---|
| Tool 소개 | `M1-plan.md` 1절, `M2-plan.md` 1절 |
| Motivation | `M1-plan.md` 2절, `M2-plan.md` 2절 |
| 아키텍처 이미지 1개 | `M2-plan.md` 3절 `img/m2-architecture.svg`. M1 계획 3절은 설계 문서의 도식만 가리키고 그림 파일은 없음 (덧붙임) |
| LLM Agents 타당성 평가 (목적·근거·만들 수 있는가·확인할 수 있는가) | `M1-plan.md` 4절과 `M1-feasibility.md`, `M2-plan.md` 5절과 `M2-feasibility.md` |
| 첫 마일스톤 기준 (구현 범위·제외 범위·확인 기준, 6주 가정을 바꾼 까닭) | `M1-plan.md` 5.1~5.3, 5절 첫머리 (D-35) |
| 기준과 결과 | `M1-result.md` 1절, `M2-result.md` 1절 |
| 증빙 (무엇으로·커밋·결과·확인하지 않은 것) | `M1-result.md` 2절과 E-03, `M2-result.md` 2절과 E-04 |
| Inspection 요약 + 원문 | `M1-result.md` 3절과 `docs/inspection/I-03-*`, `M2-result.md` 3절과 `docs/inspection/I-05-*` |
| 달라진 것 | `M1-result.md` 4절, `M2-result.md` 4절 |
| 계획·MVP 기준 ↔ 최종 비교표 | `M2-result.md` 1절 "M1 기준 ↔ M2 기준 ↔ 최종" |

**덧붙임 (E-05 뒤, D-78).** 사람의 지시로 실습 과제 1·2를 이 주제로 다시 한 결과를 `practice/`에 과제 양식 그대로 더했다 (과제 1: `assignment-1/report.md`·`report.pdf`·`m1-architecture.svg`, 과제 2: `assignment-2/summary.md`·`summary.pdf`와 I-03 1회차 Inspection 원문 2개). 이 폴더를 더한 커밋을 올리기 전에 다시 확인한 것: 위 표의 원천 문서와 숫자·결정 ID 대조, 마크다운 상대 링크 검사(새 파일과 README의 깨진 링크 0개. 깨진 14개는 모두 이전과 같은 I-04 Codex 원문 안의 줄 번호 링크), 올릴 파일의 식별 단어·이메일·로컬 경로 검사 0건(`Docker Desktop` 3곳은 제품 이름), PDF 두 개의 메타데이터와 바이트에서 로컬 경로·이메일·식별 단어 0건, `harness.py scan-tree` 통과, `gitleaks git --staged` 0건.

## I-06 (A-07·A-08 독립 검토)

C-02의 A-08 확인 방법(새 세션 Inspection)대로 `2d5bf43`을 두 Inspector가 따로 읽었다 (지시서 `docs/inspection/I-06-brief.md`, 원문 `I-06-R1-claude.md`·`I-06-R1-codex.md`, 처리 표 `I-06-R1-response.md`).

| Inspector | 방식 | 판정 | 지적 | 처리 |
|---|---|---|---|---|
| Claude | 맥락 없는 하위 Agent, 별도 worktree 읽기만 (D-75), 약 11분 | 수정 요청 | 10건 | 고침 7건(F-2·F-3·F-4·F-5·F-7·F-9·F-10), A-18은 이 문서로(F-8). 보호 경로 2건(F-1, F-6)과 F-2·F-3의 보호 파일 부분은 사람이 승인해 고침(D-77). 사람이 1회차로 닫음 |
| Codex | `gpt-6-luna` max, `codex exec -s read-only`, 별도 worktree, 01:15–01:29 | 수정 요청 | 2건 | F-1 고침, F-2는 Claude F-8과 같음 |

두 Inspector 모두 A-02~A-06, A-09, A-10(파일 내용 수준), A-16, A-17을 충족으로 봤다. A-01은 Codex가 충족, Claude는 네트워크를 쓰지 않아 저장소로 판정하지 않음(원문이 없었음 → `E-05/github-public.txt`).

## 제출 PDF (A-11~A-15, 2026-12-15)

PDF는 학번·이름이 들어 있어 저장소에 두지 않는다 (로컬 `private/submission/`, D-02·절대 규칙 3). Agent가 마지막으로 만든 판을 화면으로 보고 확인한 것:
- A-11: A4 3쪽. 첫머리 4줄이 학번 / 이름 / 깃허브 주소 / `공개 여부 : 예` 순서로 맨 위에 있다 (양식은 사람이 줌)
- A-12: ① 추적 표 26행. 미구현·변경·제외 행도 까닭과 함께 넣었다 (원천 `docs/trace.md`)
- A-13: ② 역할·권한 표 1개와 5줄 (원천 `docs/sessions.md`, `docs/harness-design.md` 10절, 결정의 "정한 사람")
- A-14: ③ 사람이 한 일을 종류별로 묶음 (원천 `docs/worklog.md`). 남아 있던 `[확인 필요]` 한 곳은 worklog에 있는 D-78 지시로 채웠다
- A-15: 제목 아래 "주제와 실습 과제의 관계" 문단. 실습 과제 1·2를 다시 한 `practice/`를 가리킨다

사람이 PDF를 제출했다고 알렸다 (2026-12-15). 그 뒤 C-02를 닫았다.

## 확인하지 않은 것

- **A-10 경로·ref 검사의 첫 시도**: 12-15 01:1x에 자동 권한 검사가 실행을 거절했고, 사람이 허락한 뒤 `c6d5723`에서 돌렸다 (`E-05/paths-refs-c6d5723.txt`). 이 검사는 `c6d5723` 뒤의 커밋(문서와 하네스 파일만)에는 돌리지 않았고, 그 커밋들의 파일 내용은 pre-commit·`gitleaks protect --staged`가 봄.
- **A-09 사람의 훑어보기**: C-02의 확인 방법에 있는 "사람이 직접 훑어봄"은 사람이 할 일이다.
- **A-11~A-14**: PDF는 저장소에 없다. 사람이 실제로 제출한 파일이 Agent가 마지막으로 만든 판인지는 보지 못했다. 초안(`report-draft.md`)은 그 판을 만든 뒤 바뀌지 않았다. ③의 문장은 Agent가 worklog를 옮긴 것이고, 사람이 초안 파일을 직접 고친 기록은 없다.
- **A-02 실제 모드**: 새 clone에서 Key를 넣은 실제 모드는 돌리지 않았다 (비용). 실제 모드는 사람 환경에서 E-04로 확인.
- **GitHub 화면**: 로그인하지 않은 화면에서 README 제목과 그림 두 장을 봤고, 다른 문서 페이지는 열어 보지 않았다.
