# I-06 1회차 검토 보고서 — Codex

| 항목 | 판정 |
|---|---|
| A-01 | 충족 |
| A-02 | 충족 |
| A-03 | 충족 |
| A-04 | 충족 |
| A-05 | 충족 |
| A-06 | 충족 |
| A-07 | 미충족 (F-1) |
| A-08 | 미충족 (F-1) |
| A-09 | 충족 |
| A-10 | 충족 |
| A-11 | 저장소로 판정하지 않음 (PDF·사람) |
| A-12 | 저장소로 판정하지 않음 (PDF·사람) |
| A-13 | 저장소로 판정하지 않음 (PDF·사람) |
| A-14 | 저장소로 판정하지 않음 (PDF·사람) |
| A-15 | 저장소로 판정하지 않음 (PDF·사람) |
| A-16 | 충족 |
| A-17 | 충족 |
| A-18 | 미충족 (F-2) |

### F-1 — 중간 · Agent/Harness 설명 누락·범위 불명확

- **범주:** A-07, A-08
- **위치:** `README.md:156–157`, `.claude/hooks/harness.py:264–275`, `.claude/hooks/harness.py:463–471`, `.githooks/pre-push:3`
- **근거:** README는 코드 수정 뒤 시험이 자동 실행된다고 설명하지만, PostToolUse 시험 실행은 변경 파일이 `.py`일 때만 동작합니다. `frontend`의 `.tsx`·`.ts` 파일을 수정하면 이 단계에서 시험은 실행되지 않고, 변경된 제품·시험 파일이 있으면 세션 종료 시 Stop Hook이 전체 시험을 실행합니다. 또 `pre-push`는 build 단계에서 전체 시험을 실행하지만 README의 git hook 설명에는 이 동작이 없습니다.
- **재현:** `frontend/app/page.tsx`를 수정하면 `cmd_post_tool`의 `.py` 조건에서 반환됩니다. push 때는 `cmd_pre_push`가 전체 시험을 실행합니다.
- **최소 수정:** README에서 PostToolUse의 `.py` 범위와 Stop Hook의 실행 조건을 구분하고, `pre-push`의 전체 시험 실행을 설명합니다.

### F-2 — 높음 · 최종 증빙 누락

- **범주:** A-18
- **위치:** `docs/contracts/C-02-final-submission.md:30`, `docs/contracts/C-02-final-submission.md:51`, `docs/evidence/`
- **근거:** Contract는 A-18 증빙 경로를 `docs/evidence/E-final-*.md`로 지정하지만, 현재 `docs/evidence/`에는 E-01~E-05 자료만 있고 E-final 보고서가 없습니다. 기존 자료는 개별 시험·검사 결과를 담고 있으나 A-01~A-18을 마감 전에 하나씩 확인한 최종 증빙은 확인되지 않습니다.
- **재현:** `docs/evidence/`에서 `E-final-*.md`를 찾으면 결과가 없습니다.
- **최소 수정:** 최종 확인 후 현재 HEAD와 확인일을 기록한 E-final 보고서를 만들고 A-01~A-18 각각에 증빙을 연결합니다.

## A-16 체크리스트

| 체크 항목 | 위치 | 결과 |
|---|---|---|
| Tool 소개 | `docs/milestones/M1-plan.md` §1 | 있음 |
| Motivation | `docs/milestones/M1-plan.md` §2 | 있음 |
| Architecture Diagram 또는 Design Abstraction 이미지 | `docs/milestones/M2-plan.md` §3, `docs/milestones/img/m2-architecture.svg` | 있음. M1 계획에는 원래 예정한 `m1-architecture.svg`를 만들지 않았다고 덧붙였고, M2 계획의 이미지 경로를 명시함 |
| LLM Agents 타당성 평가 | `docs/milestones/M1-plan.md` §4, `docs/milestones/M1-feasibility.md` | 있음 |
| 첫 마일스톤 범위·제외 범위·확인 기준 및 6주 가정을 바꾼 까닭 | `docs/milestones/M1-plan.md` §5.1–5.3 | 있음 |
| MVP 기준과 결과 | `docs/milestones/M1-result.md` §1 | 있음 |
| 증빙·커밋·결과·미확인 사항 | `docs/milestones/M1-result.md` §2 | 있음 |
| Inspection 요약과 원문 | `docs/milestones/M1-result.md` §3, `docs/inspection/I-03-R1-*` 및 관련 회차 파일 | 있음 |
| 달라진 점 | `docs/milestones/M1-result.md` §4 | 있음 |
| 계획·MVP 기준과 최종 결과 비교 | `docs/milestones/M2-result.md` §1의 “M1 기준 ↔ M2 기준 ↔ 최종” 표 | 있음 |

확인한 추적표의 구현·시험 경로는 저장소에 존재합니다.

## A-15 근거

PDF 문장 근거는 `docs/decisions.md:27`의 D-18(실습 주제를 달리한 까닭)과 `docs/worklog.md:9`(담당자와 상의하고 기말 주제를 정한 기록)입니다. 선행 기획 주제로 진행했다는 사실은 `docs/milestones/M1-plan.md:34`와 `docs/00-problem-definition.md:97–99`에서 확인됩니다. PDF에 이 내용을 실제로 썼는지는 저장소로 판정하지 않았습니다.

## 참고 (판정에 넣지 않음)

- A-11~A-14의 PDF 제출 여부는 판정하지 않았습니다. 보고서 재료인 `docs/trace.md`, `docs/sessions.md`, `docs/harness-design.md` §10, `docs/worklog.md`, 결정 기록의 정한 사람 표기를 대조했으며, 사람 기여를 부풀렸다고 볼 근거는 찾지 못했습니다.
- 지정된 E-04·E-05 검사는 다시 실행하지 않았습니다. 기존 검사 결과는 해당 증빙 파일의 커밋을 대상으로 합니다.

판정: 수정 요청 (지적 2건)