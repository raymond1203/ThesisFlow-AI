# C-01 기획~명세·설계 확정
status: 열림
opened: 2026-12-12
owner: Agent (초안·조사) / 사람 (결정·승인)
approved_by: 사람 (D-07)
links: D-07, D-09, D-14, D-32, D-33, D-34, D-35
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

## 변경 이력
- 2026-12-12: 열림
- 2026-12-12: 일정·산출물 형태를 사람이 정함 — 분석 모델과 설계를 `docs/design.md` 한 문서로 (D-35)
