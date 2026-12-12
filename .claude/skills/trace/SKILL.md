---
name: trace
description: Use whenever a requirement, decision, design element, code module or test is added, changed or removed. Keeps the requirement traceability table (docs/trace.md) and the decision log consistent so every artifact links back to why it exists, and marks stale links.
---

# Traceability

추적성은 개발 산출물 둘 이상 사이에 관계를 세울 수 있는 정도다. 관리하지 않으면 "이 코드는 왜 있나", "이 요구는 어디서 확인했나"에 답할 수 없게 된다.

## ID 체계

| 접두 | 뜻 | 위치 |
|---|---|---|
| G, S, Q | 목표, 성공 기준, 미결 질문 | docs/00-problem-definition.md |
| FR, NFR, IF | 기능·비기능·인터페이스 요구 | docs/srs.md |
| UC | 유스케이스 | docs/analysis.md |
| D | 결정 | docs/decisions.md |
| C | Contract | docs/contracts/ |
| T | 테스트(오라클) | tests/oracle/, docs/test-plan.md |
| E | 증빙 | docs/evidence/ |
| I | Inspection | docs/inspection/ |
| R | 조사 | docs/research.md |
| H | 하네스 설계 항목 | docs/harness-design.md |

기획 v0(선행 기획 문서)의 ID(FR01 등)는 `v0:FR01`로 적어 구분한다.

## 추적표 (`docs/trace.md`)

| 요구 | 출처 | 상태 | 설계 | 구현 | 테스트 | 증빙 |
|---|---|---|---|---|---|---|
| FR-03 | v0:FR03, D-xx | 유지·수정·제외·신규 | 모듈/클래스 | 파일 또는 커밋 | T-03a | E-07 |

## 규칙

- 요구를 지우지 않는다. 제외·변경은 `상태`와 까닭(D-xx)으로 남긴다.
- 코드를 바꾸면 그 코드가 걸린 요구의 행을 갱신한다. 걸린 요구가 없는 코드는 만들지 않는다.
- 요구 문장이 바뀌면 그 요구에 연결된 테스트·증빙을 `다시 볼 것(stale)`으로 표시하고, 다시 확인하면 지운다.
- 커밋 메시지에 관련 ID를 적는다 (`feat(FR-03,C-04): …`). Hook이 ID 없는 커밋을 거부한다.
