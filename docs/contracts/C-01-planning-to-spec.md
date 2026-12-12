# C-01 기획~명세·설계 확정
status: 완료
opened: 2026-12-12
owner: Agent (초안·조사) / 사람 (결정·승인)
approved_by: 사람 (D-07)
links: D-07, D-09, D-14, D-32, D-33, D-34, D-35, D-36, D-37, D-38, D-39, D-40, D-41, D-42
oracle_edit: no

## Goal
구현을 시작하기 전에 문제 정의부터 요구사항 명세, 분석 모델, 설계, 개발 계획까지 사람과 함께 확정하고 요구사항 기준선을 세운다.

## Done when
- 문제 정의서(`docs/00-problem-definition.md`)를 사람이 확정함 (Q-01, D-09)
- 하네스 설계(`docs/harness-design.md`)의 미결 H-01~H-07이 결정됨
- SRS v1.0(`docs/srs.md`): 모든 요구에 ID와 판정 기준(Oracle)이 있고, 기획 v0의 요구가 유지·수정·제외로 모두 표시됨
- 분석 모델(유스케이스, 클래스, 상태, 시퀀스)과 설계(아키텍처, 데이터, 인터페이스)가 요구 ID로 추적됨 (`docs/design.md` 한 문서, D-35)
- 새 세션 Inspection 보고서 원문이 `docs/inspection/`에 있고, 지적 처리 결과가 기록됨
- 사람이 단계 전환(`phase: build`)을 결정(D-xx)함

## Not allowed
- 제품 코드 작성·커밋 (`app/`, `frontend/`, `src/`) — Hook이 막음
- 사람 승인 없이 원격 저장소를 공개하거나 push
- 기획 v0의 요구를 표시 없이 지우기
- 확인하지 않은 사실을 명세에 쓰기 (조사 사실은 `docs/research.md`에 출처와 함께)

## Evidence
- 문제 정의서 v1.0 확정: D-34 (2026-12-12). 이번 개발의 위치 D-32, 범위 D-33
- 하네스 미결 H-01~H-07 결정: H-01은 D-16, H-02~H-07은 D-37 (`docs/harness-design.md` 13절)
- SRS v1.0: FR-01~FR-11, NFR-01~NFR-09, IF-01~IF-05 모두 판정 기준이 있고 v0 요구·유스케이스·인수 시험의 처리가 5절과 추적표에 있음. 판정 기준 질문 D-36, D-38
- 설계 v1.0: `docs/design.md` (유스케이스·클래스·상태·시퀀스·아키텍처·데이터·인터페이스, 요구 ID 표기). 설계 선택 D-37
- M1 계획(실습 1 양식)과 LLM Agent 타당성 평가: `docs/milestones/M1-plan.md`, `M1-feasibility.md`
- Inspection I-02 1회차: `docs/inspection/I-02-R1-claude.md`(수정 요청 15건), `I-02-R1-codex.md`(수정 요청 2건), 처리 결과 `I-02-R1-response.md`. 판정 기준을 바꾼 처리안은 사람 승인(D-39)
- Inspection I-02 2회차: `docs/inspection/I-02-R2-claude.md`(1회차 15건 중 14건 해결, 새 지적 낮음 5건), `I-02-R2-codex.md`(1회차 2건 해결, 새 지적 3건 가운데 2건은 Claude와 같음), 처리 `I-02-R2-response.md`. 판정 기준에 닿는 처리안은 사람 승인(D-40)
- Inspection I-02 3회차(마지막): `docs/inspection/I-02-R3-codex.md`(2회차 3건 해결, 새 지적 낮음 1건: 이 Evidence가 늦음), `I-02-R3-claude.md`(2회차 5건 해결, 새 지적 낮음 2건), 처리 `I-02-R3-response.md`. 판정 기준에 닿는 처리안은 사람 승인(D-41). 3회차 지적은 모두 처리됨
- 단계 전환: 사람이 `phase: build`로 바꿈 (D-42, 2026-12-13)
- 완료 확인: E-02 (`docs/evidence/E-02-c01-close.md`, 커밋 `077a86f`). Done when 6개 모두 충족

## 변경 이력
- 2026-12-12: 열림
- 2026-12-12: 일정·산출물 형태를 사람이 정함 — 분석 모델과 설계를 `docs/design.md` 한 문서로 (D-35)
- 2026-12-13: 2026-12-12에 승인된 설계 선택·판정 기준 보충(D-37, D-38)을 반영, Evidence 갱신
- 2026-12-13: I-02 1회차 보고서 원문과 지적 처리 (D-39)
- 2026-12-13: I-02 2회차 Claude·Codex 보고서 원문과 지적 처리 (D-40)
- 2026-12-13: I-02 3회차 Codex·Claude 보고서 원문과 처리 (D-41)
- 2026-12-13: 단계 전환(D-42) 뒤 Done when 6개를 확인하고 완료 (E-02)
