# C-03 Cowork 단계 산출물 인수 검토
status: 완료
opened: 2026-12-12
closed: 2026-12-12
owner: Claude Code
approved_by: 사람 (D-28)
links: D-16, D-27, D-28, C-01, C-02
oracle_edit: no

## Goal
Cowork 세션(S-01)에서 만든 산출물을 Claude Code가 이 저장소의 하네스 아래에서 다시 읽고 원자료와 대조해 인수한다. 그래서 처음부터 끝까지 모든 산출물이 Claude Code 세션의 기록(대화 원본, 커밋, 검토 보고서)을 거치게 한다.

## Done when
- 하네스가 실제 세션에서 걸리는지 확인한 증빙 `docs/evidence/E-01-harness-check.md`가 있다 (spec 단계 제품 코드 거절, 금지어 거절, 세션 시작 문맥, 지시 기록, 대화 원본 보관 각각)
- Cowork 산출물(문제 정의서, 조사, 결정, 하네스 설계, Contract, 추적표, AGENTS.md)을 원자료(`private/sources/`, 과제 원문)와 대조한 인수 검토 보고서 `docs/inspection/I-01-cowork-acceptance.md`가 있다 (지적 형식은 `inspection` 스킬)
- 지적마다 처리(수정 커밋 / 사람 결정 필요 / 보류와 까닭)가 표로 남아 있다
- 이전 Claude Code 세션(S-02)의 대화 원본이 사람 승인 아래 `private/transcripts/`에 복사되어 있다
- 첫 로컬 커밋이 Claude Code에서 이루어졌고, 커밋 메시지에 AI 작성자 표기가 없다 (`git log -1 --format=%B`)
- `docs/sessions.md`에 이 세션(S-03) 행이 있다

## Not allowed
- 원자료에 없는 내용을 "확인됨"으로 쓰기
- Cowork 산출물을 지우거나, 바꾼 까닭 없이 덮어쓰기
- 제품 코드 작성 (단계 spec)

## Evidence
- 첫 로컬 커밋: `d85d604` (Claude Code S-03, 작성자 raymond1203, 메시지의 AI 표기 0건). 인수 전 상태를 그대로 남기고, 지적에 따른 수정은 별도 커밋으로 함
- 하네스 실동작: `docs/evidence/E-01-harness-check.md` (확인하지 않은 것 포함)
- S-02 대화 원본: S-02와 S-03은 같은 Claude Code 대화(`0f763d26`)라서 v0.5 반영 뒤 Stop Hook이 `private/transcripts/20261212-0f763d26.jsonl`로 자동 보관함 (기록 범위 21:54~, 응답마다 갱신, `.gitignore`로 커밋 제외 확인). 사람이 보관을 승인함(2026-12-12, worklog)
- 인수 검토: `docs/inspection/I-01-cowork-acceptance.md` (커밋 `28260ff`, 지적 19건, 처리 표 포함)
- 지적 처리: 커밋 `c1e94e8`. 사람 결정이 필요한 지적(F-B6, F-B7의 D-01 문장, F-E1 보완, F-E2)은 I-01 처리 표에 남김
- 세션 원장: `docs/sessions.md` S-03 행

### Done when 대조 (2026-12-12)
| 조건 | 결과 | 근거 |
|---|---|---|
| 하네스 실동작 증빙 | 충족. 단 세션 시작 문맥이 **새** 세션의 모델에 전달되는지는 확인 못 함(CLI 로그인 만료) | E-01 |
| 원자료 대조 인수 검토 보고서 | 충족 | I-01 (`28260ff`) |
| 지적마다 처리 표 | 충족 (수정 15, 사람 결정 4) | I-01 지적 처리 절, `c1e94e8` |
| S-02 대화 원본을 사람 승인 아래 보관 | 충족 | 위 S-02 항목, worklog |
| 첫 로컬 커밋, AI 표기 없음 | 충족 (이력 전체 0건) | `d85d604`, E-01 |
| sessions.md에 S-03 행 | 충족 | `docs/sessions.md` |

넘기는 것: 새 세션에서의 문맥 전달·원본 보관 재확인(사람이 `claude` 다시 로그인한 뒤), 사람 결정 지적 4건(F-B6은 C-01의 D-09 토론에서, F-B7·F-E1·F-E2는 사람이 정할 때).

## 변경 이력
- 2026-12-12: 열림 (사람이 Cowork 단계 기록 누락을 지적)
- 2026-12-12: 완료 (사람이 S-02 원본 보관을 승인)
