# 실습 과제 1·2 — ThesisFlow AI로 다시 한 것

## 왜 이 폴더가 있나

실습 과제 1·2는 처음에 과제 취지를 잘못 이해해, 이 프로젝트가 아니라 실습 안내에 예로 나온 다른 시스템(3-tank)으로 진행했습니다. 담당자와 상의한 뒤 기말 프로젝트는 선행 기획(v0)의 주제인 ThesisFlow AI로 진행했습니다 (`docs/decisions.md` D-18). 이 폴더에는 실습 과제 1·2를 **이번 주제로 다시 한 결과**를 과제 양식 그대로 담았습니다. 최종 결과(M2)가 이 계획과 MVP보다 어디까지 나아갔는지 비교하는 기준이 됩니다.

## 무엇이 있나

| 폴더 | 실습 과제 | 내용 |
|---|---|---|
| [`assignment-1/`](assignment-1/) | 1. 조사 보고서와 구현 계획 (Ledger 실습 포함) | [`report.md`](assignment-1/report.md) · [`report.pdf`](assignment-1/report.pdf) · 아키텍처 그림 [`m1-architecture.svg`](assignment-1/m1-architecture.svg) |
| [`assignment-2/`](assignment-2/) | 2. 첫 마일스톤 MVP 구현과 확인 | [`summary.md`](assignment-2/summary.md) · [`summary.pdf`](assignment-2/summary.pdf) (2쪽) · Inspection 원문 [`inspection-I-03-R1-claude.md`](assignment-2/inspection-I-03-R1-claude.md), [`inspection-I-03-R1-codex.md`](assignment-2/inspection-I-03-R1-codex.md) |

## 어떻게 만들었나

- **실제로 한 일만 옮겼습니다.** 과제 1의 조사·계획은 2026-12-12에, 과제 2의 MVP 구현과 Inspection은 12-13에 이 저장소에서 실제로 했습니다 (커밋 `25ef150..58b6e29`, 태그 `m1`). 이 폴더의 문서는 그 기록을 12-15에 과제 양식으로 묶은 것이고, 새로 지어낸 결과는 없습니다 (D-78).
- **원천 기록**: 계획 [`docs/milestones/M1-plan.md`](../docs/milestones/M1-plan.md), 타당성 평가 원문 [`M1-feasibility.md`](../docs/milestones/M1-feasibility.md), 결과 [`M1-result.md`](../docs/milestones/M1-result.md), 증빙 [`docs/evidence/E-03-m1-check.md`](../docs/evidence/E-03-m1-check.md), 검토 [`docs/inspection/`](../docs/inspection/) I-03.
- **새로 만든 것**: 과제 1의 아키텍처 그림. 12-12 설계 문서([`docs/design.md`](../docs/design.md) 4절)의 도식을 12-15에 그림으로 옮겼습니다. Inspection 원문 두 파일은 `docs/inspection/`의 파일을 바꾸지 않고 복사했습니다.
- **PDF**는 같은 폴더의 마크다운을 A4로 변환한 것입니다. 내용은 마크다운과 같습니다.

다음 마일스톤(M2, 최종)의 계획과 결과는 [`docs/milestones/`](../docs/milestones/)의 `M2-plan.md`, `M2-result.md`에 있습니다.
