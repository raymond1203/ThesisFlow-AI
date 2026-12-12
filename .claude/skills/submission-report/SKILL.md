---
name: submission-report
description: Use when the owner asks for the submission report (PDF) draft, or near the deadline. Assembles the three required report sections — requirement traceability table, agents approach, and what the human did — from the three source files, without inventing anything.
---

# 제출 보고서 초안 만들기

보고서(PDF, 3쪽 이내)의 세 칸은 각각 **원천 파일 하나**에서 나온다. 이 스킬은 그 파일들을 모아 초안을 만든다. 새 내용을 지어내지 않는다.

| 보고서 칸 | 원천 | 비고 |
|---|---|---|
| 머리 4줄 | 로컬 `private/assignment-final.md` 2절 (학번·이름), `gh repo view --json url,visibility` | 학번은 이 초안(로컬)에만 |
| ① 요구사항 추적 표 | `docs/trace.md` | 상태가 `제외`·`수정`·`미구현`인 행도 까닭과 함께 모두 넣는다 |
| ② Agents 관점의 접근 | `docs/sessions.md`(세션별 Agent·모델·권한·맡은 일) + `docs/harness-design.md` 10절(역할·권한 표) + `docs/decisions.md`의 "정한 사람" 열 | Cowork(S-01) → Claude Code → Inspector 순서로 Agent 구성을 보이고, 사람이 정한 것 / Agent에게 맡긴 것을 결정 ID로 나눈다 |
| ③ 이 프로젝트에서 나는 무엇을 했는가 | `docs/worklog.md` + 로컬 `private/prompt-log.md`(Hook이 자동으로 모은 사람의 지시) | 기록에 있는 것만. 형용사로 부풀리지 않는다 |
| 주제 변경 설명 (C-02 A-15) | 로컬 `private/assignment-final.md` 2절 문장 초안 | ③ 앞이나 머리 아래 한 문단 |

## 순서

1. 원천 파일을 읽는다. 빠진 것(예: 추적표의 확인 방법이 빈 행)은 채우지 말고 `[확인 필요: …]`로 표시한다.
2. `private/submission/report-draft.md`에 초안을 쓴다 (로컬 전용, 커밋 안 함).
3. 분량을 3쪽에 맞춘다: ①은 요구 ID·한 줄 요구·구현·확인 방법·까닭만, ②는 표 1개 + 5줄, ③은 사람이 한 일을 시간 순 대신 **종류별**(방향 결정 / 범위 조정 / 하네스 설계·반영 / 검토·반려 / 직접 실행)로 묶는다.
4. 사람에게 넘기며 말한다: "③은 사람이 직접 읽고 고쳐야 합니다. 제가 쓴 문장은 기록을 옮긴 것이지 평가가 아닙니다."
5. 사람이 고친 뒤 PDF로 만든다 (사람이 원하는 도구로). 최종 PDF도 `private/submission/`에 둔다.

## 하지 말 것

- 기록에 없는 사람의 기여를 쓰기, "주도적으로", "깊이 있게" 같은 평가어 쓰기
- 학번·이름이 든 파일을 `private/` 밖에 만들기
- 추적표에서 불리한 행(미구현·변경)을 빼기
