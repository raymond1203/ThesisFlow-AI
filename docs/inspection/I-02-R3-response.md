# I-02 3회차 지적 처리

- 대상 보고서: `I-02-R3-codex.md` (Codex), `I-02-R3-claude.md` (Claude)
- 처리한 Agent: Claude Code (S-03). 3회차가 마지막이라, 이 처리 뒤에도 남는 지적은 사람이 정한다 (D-37 H-02).

## Codex (I-02-R3-codex)

2회차 판정: 3건 모두 해결.

| 지적 | 심각도 | 처리 | 어디를 |
|---|---|---|---|
| F-1 C-01의 2회차 처리 현황이 보고서·처리 표와 어긋남 | 낮음 | 수정: C-01 Evidence에 Codex 2회차 보고서와 3회차 현황을 적고, 남은 것을 고침 | `docs/contracts/C-01-planning-to-spec.md` |

## Claude (I-02-R3-claude)

2회차 판정: 5건 모두 해결, 참고 처리도 맞다고 봄.

| 지적 | 심각도 | 처리 | 어디를 |
|---|---|---|---|
| F-1 영어 검색어 변환 호출의 실패 규칙(D-40)을 판정하는 기준이 없음 | 낮음 | 수정 (D-41, 사람 승인): IF-03 판정 기준에 변환 호출 주입(같은 호출 2번 뒤 실패, 답 생성 호출 0번, 저장된 답 0건). 변환이 끝내 실패하면 검색·답 생성을 하지 않음. M1-K12·추적표·설계 4절도 맞춤 | `docs/srs.md` IF-03·7.5절, `docs/milestones/M1-plan.md` K12, `docs/trace.md` IF-03, `docs/design.md` 4절 |
| F-2 D-40 반영이 추적표 FR-05 행과 D-37 상태 칸에 빠짐 | 낮음 | 수정: FR-05 행에 "값 없음"의 접수 시각 미확인 값(D-40), D-37 상태 칸에 "H-14는 D-39·D-40으로 보충" | `docs/trace.md` FR-05, `docs/decisions.md` D-37 |
| 참고 1 `acceptanceDateTime`이 실제로는 동부 시각일 수 있음 | — | 확인: 같은 기업의 `submissions` 1,002건의 접수 시를 세어 보니 UTC로 읽어야 업무 시간과 맞음(R-09). SRS는 그대로. SEC 화면과의 대조는 첫 실제 호출 때 | `docs/research.md` R-06·R-09 |
| 참고 2 AnswerService 행에 변환 호출이 없음 | — | 수정: 변환 호출과, 두 호출 모두 1회 다시 요청한 뒤 실패를 적음 | `docs/design.md` 4절 |
| 참고 3 "문장" 단위 표현이 남음 | — | 수정: 설계 4절 4번, R-08 해석, M1 계획의 "문장마다 인용"을 주장 단위로. M1 계획 P2의 "문장이 어디서 왔는지 모름"은 문제를 적은 말이라 둠 | `docs/design.md` 4절, `docs/research.md` R-08, `docs/milestones/M1-plan.md` |
| 참고 4 M1-K8에 접수 시각 미확인 값이 없음 | — | 수정 | `docs/milestones/M1-plan.md` K8 |
| 참고 5 첫 표시 앞의 글이 공백뿐일 때 | — | 수정 (D-41, 사람 승인): 공백뿐이면 주장이 아님 | `docs/srs.md` 1.4, `docs/design.md` 4절 |
| 참고 6 "M2 후보"가 처리 표에만 있음 | — | 수정: M1 계획 5.2에 SEC 404·JSON 해석 실패를 M2 후보로 | `docs/milestones/M1-plan.md` 5.2 |
| 참고 7 세션 원장에 C-01 작업이 없음 | — | 수정: S-03(계속), Inspector 세션 S-04(Claude)·S-05(Codex) 행 | `docs/sessions.md` |
| 참고 8 확인하지 않은 것 | — | 처리 없음: 첫 실제 호출에서 확인 (R-07, R-08, R-09) | — |
