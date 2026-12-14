# C-02 최종 제출 패키지 (마감 2026-12-15)
status: 완료
opened: 2026-12-12
owner: 사람 + Claude Code
approved_by: 사람 (D-25)
links: D-02, D-10, D-18, D-21, D-23, D-30
oracle_edit: no

## Goal
과제 안내(원문은 로컬 `private/assignment-final.md` 1절)의 요구를 하나도 빠짐없이 충족한 **공개 저장소**와 **3쪽 이내 PDF 1개**를 마감 전에 낸다. 이 Contract는 마감까지 열어 두고, 모든 작업은 이 목록에 비춰 우선순위를 정한다.

## Done when
- A-01 GitHub 저장소가 공개(public) 상태다 (private면 0점)
- A-02 처음 보는 사람이 새 폴더에 clone해 README만 보고 설치·실행할 수 있다 (Key 없으면 데모 모드)
- A-03 실행 가능한 소스코드가 있다
- A-04 README에 무엇을·왜·어떻게 만들었는지(Why-What-How)가 있다
- A-05 README에 설치(환경, 의존성)와 실행 방법이 있다
- A-06 README에 실행 화면 또는 결과 이미지가 1장 이상 있다
- A-07 실제로 쓴 Agent/Harness 설정(운영지침 AGENTS.md, Hook, MCP, Skill)이 저장소에 있고 README가 설명한다
- A-08 README·문서의 설명과 저장소 내용 사이에 빠지거나 어긋난 것이 없다
- A-09 API Key·개인 정보가 저장소와 git 이력 어디에도 없다 (프로그램 안에 Key를 직접 넣지 않음)
- A-10 과목 코드·학교명·과목명이 저장소에 없다
- A-11 PDF 1개, 3쪽 이내, 첫머리 4줄 양식(학번 / 이름 / 깃허브 주소 / 공개 여부)
- A-12 PDF ① 요구사항 추적 표: 요구마다 번호, 요구 → 구현(파일 또는 커밋) → 확인한 방법, 구현 못 한 요구·바뀐 요구도 지우지 않고 까닭과 함께
- A-13 PDF ② Agents 관점의 접근: 역할, 권한, 허용한 기능, 사람이 정한 것과 Agent에게 맡긴 것
- A-14 PDF ③ 이 프로젝트에서 나는 무엇을 했는가 (가장 중요. `docs/worklog.md` 근거, 지어내지 않음, 사람이 직접 다듬음)
- A-15 실습 과제 1·2를 다른 주제로 진행했던 까닭과, 이번에는 선행 기획 주제로 진행했다는 사실을 제출물에 밝힌다 (D-18)
- A-16 "실습 과제 1·2에서 세운 목적에 맞게 고도화되었는가"를 평가할 수 있게, 이번 주제의 계획(목적·첫 마일스톤 기준)과 MVP 마일스톤 결과(기준·증빙·Inspection)를 저장소에 남기고, 최종 결과가 그 기준보다 어디까지 고도화됐는지 보인다
- A-17 git 이력에 AI 작성자 표기(Co-Authored-By 등)가 한 건도 없다 (D-10, D-21)
- A-18 위 항목을 마감 전에 하나씩 확인한 증빙이 `docs/evidence/`에 있다

## 확인 방법

| ID | 확인 방법 | 증빙 |
|---|---|---|
| A-01 | `gh repo view --json visibility` → `PUBLIC`, 로그인하지 않은 브라우저로 열어 봄 | E-05 |
| A-02 | 새 임시 폴더에 clone → README 절차를 그대로 따라 실행 (Key 없이 데모 모드, Key 있으면 실제 모드) | 실행 기록, 캡처 |
| A-03 | 테스트 통과, 앱 실행 | 테스트 출력 |
| A-04~A-06 | README 절 확인, 이미지가 저장소에 있고 README에서 보이는지 | README |
| A-07 | README의 하네스 절 ↔ `AGENTS.md`, `.claude/settings.json`, `.claude/hooks/`, `.claude/skills/`, MCP 설정 파일 대조 | 대조표 |
| A-08 | 새 세션 Inspection으로 README·문서 ↔ 저장소 대조 | `docs/inspection/` |
| A-09 | `harness.py scan-tree`, `gitleaks git`(이력 포함), 사람이 직접 훑어봄. 커밋 작성자 이메일은 사람이 공개를 받아들임 (D-31) | E-05 |
| A-10 | pre-commit 식별어 검사 + 전체 검색 | E-05 |
| A-11 | PDF 쪽수, 첫머리 4줄 | PDF |
| A-12 | `docs/trace.md`에서 표 작성, 미구현·변경 행이 있는지 | PDF |
| A-13 | `docs/sessions.md`(Agent 세션 원장), `docs/harness-design.md` 10절, `docs/decisions.md`의 "정한 사람" (D-26, D-28) | PDF |
| A-14 | `docs/worklog.md` → 사람이 읽고 직접 고침 | PDF |
| A-15 | PDF에 문장 포함 (초안: 로컬 `private/assignment-final.md`). README에도 넣을지는 사람이 결정 | PDF |
| A-16 | `practice/`(실습 과제 1·2를 이 주제로 다시 한 결과, D-78), `docs/milestones/`(계획·M1 기준·증빙·Inspection) ↔ 최종 기능 비교표. 아래 A-16 체크리스트 | 문서, PDF |
| A-17 | `git log --format=%B` 전체에서 `co-authored-by`, `generated with` 검색 → 0건 | E-05 |
| A-18 | `docs/evidence/E-05-final-check.md` (처음 이름은 `E-final-*`, 2026-12-15에 바꿈) | — |

### A-16 체크리스트 (실습 과제 1·2의 원래 양식, I-01 F-C1)

실습 과제 1에 해당하는 **계획** (`docs/milestones/`):
- [x] 개발하려는 Tool 소개
- [x] Tool 개발의 Motivation
- [x] LLM Agents를 이용한 Architecture Diagram 또는 Design Abstraction 이미지 1개
- [x] LLM Agents를 이용한 타당성 평가 결과 (수업 양식: 목적에 맞는가 / 근거가 있는가 / 만들 수 있는가 / 확인할 수 있는가)
- [x] 첫 마일스톤 기준 (수업 양식: 구현 범위 / 제외 범위 / 확인 기준. 원래 과제는 최종 구현 6주 가정 — 이번 일정에 맞춰 바꾼 까닭을 적음)

실습 과제 2에 해당하는 **MVP 마일스톤 결과** (`docs/milestones/`):
- [x] 기준과 결과 (통과·실패를 가를 수 없는 기준은 고치고 고친 까닭을 한 줄로)
- [x] 증빙: 무엇으로, 어느 커밋, 결과, 확인하지 않은 것
- [x] Inspection 요약 + Inspection 결과 원문(Agent 원문 그대로, `docs/inspection/`)
- [x] 달라진 것

최종 비교:
- [x] 위 계획·MVP 기준 ↔ 최종 결과 비교표 (어디까지 고도화했는가)

## Not allowed
- 요구 항목을 지우거나 확인 없이 "충족"으로 표시하기 (못 한 것은 못 했다고 까닭과 함께 쓴다)
- 마감 직전에 처음 확인하기 (A-02, A-09, A-17은 push할 때마다 확인)
- 사람 승인 없이 저장소를 만들거나 공개하기

## 사람에게 확인할 것
- ~~A-15·A-16: 실습 과제 1·2 실수 때문에 "별도로 첨부해야 하는 것"이 정확히 무엇인지~~ → 답 (2026-12-12, D-30): **PDF 안의 설명 + 저장소의 `docs/milestones/` 문서**. 그 밖의 별도 파일은 없다. → 2026-12-15 사람이 바꿈 (D-78): 실습 과제 1·2를 이 주제로 다시 한 결과를 별도 폴더 `practice/`에도 둔다
- ~~A-15를 README에도 넣을지~~ → 답 (2026-12-15): README에도 짧게 넣음 (README "마일스톤" 절의 "실습 과제와의 관계")

## Evidence
- E-05 (2026-12-15, `docs/evidence/E-05-final-check.md`): A-01~A-18 한 줄씩. 독립 검토 I-06 1회차(Claude 10건, Codex 2건)와 처리 표 `docs/inspection/I-06-R1-response.md`. A-16 체크리스트의 위치는 E-05 "A-16 체크리스트". 보호 경로 정리는 사람이 승인(D-77), A-10의 경로·ref·저장소 설명 검사는 사람이 실행을 허락해 0건, A-15는 README에도 넣음, I-06은 사람이 1회차로 닫음. 남은 것: A-11~A-14(PDF, 사람)
- 2026-12-15: 제출 PDF(A-11~A-15) 확인과 제출을 E-05 "제출 PDF" 절에 더함. 사람이 PDF를 제출했다고 알림

## 변경 이력
- 2026-12-12: 열림 (사람이 과제 원문을 다시 강조)
- 2026-12-12: A-15·A-16 첨부물을 사람이 정함 (D-30)
- 2026-12-12: I-01 지적 반영 — A-13 원천에 sessions.md, A-16 체크리스트 (F-C1, F-F1)
- 2026-12-12: 원격 저장소 연결, 커밋 이메일 결정 (D-31)
- 2026-12-15: 최종 점검 E-05, 독립 검토 I-06. 증빙 이름 `E-final`을 실제 파일 이름 E-05로 맞춤 (I-06 Claude F-8, Codex F-2). A-16 체크리스트를 E-05의 위치 표로 확인해 표시
- 2026-12-15: 사람의 지시로 `submission-report` 스킬이 PDF 초안(A-11~A-15)을 로컬 `private/submission/`에 만듦 (커밋 안 함, A4 3쪽). ③은 사람이 고친 뒤 PDF로 확정
- 2026-12-15: 사람의 지시로 실습 과제 1·2를 이 주제로 다시 한 결과를 새 폴더 `practice/`에 둠 (D-78). README "실습 과제와의 관계"와 PDF 초안의 같은 문단이 이 폴더를 가리킴
- 2026-12-15: 사람이 PDF를 제출했다고 알리고 C-02를 닫으라고 지시함. status 완료
