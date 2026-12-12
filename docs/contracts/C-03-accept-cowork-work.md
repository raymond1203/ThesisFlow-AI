# C-03 Cowork 단계 산출물 인수 검토
status: 열림
opened: 2026-12-12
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
- (완료 시 기록)

## 변경 이력
- 2026-12-12: 열림 (사람이 Cowork 단계 기록 누락을 지적)
