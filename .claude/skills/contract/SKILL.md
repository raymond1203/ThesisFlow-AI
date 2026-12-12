---
name: contract
description: Use before starting any task, when the scope of a task changes, and when finishing one. Opens, updates or closes a Contract (Goal / Done when / Not allowed) under docs/contracts/ so the agent knows what to do, how far to go, and what it must not do.
---

# Contract

Contract는 한 작업에 대한 일시적 약속이다. 사람이 **무엇을(Goal)**, **어디까지(Done when)**, **무엇을 하면 안 되는지(Not allowed)** 정하고, Agent는 **산출물과 증빙(Evidence)**으로 답한다.

## 언제

- 일을 시작하기 전: 열린 Contract가 그 일을 덮지 않으면 새 Contract를 **제안**한다. 사람이 승인해야 `status: 열림`.
- 범위가 바뀔 때: 바꾸지 말고 사람에게 묻는다. 승인되면 Contract를 고치고 `## 변경 이력`에 한 줄 남긴다.
- 끝낼 때: Done when을 하나씩 확인하고 증빙 ID(E-xx)를 붙인 뒤 `status: 완료`. 못 끝내면 `중단`과 까닭.

## 형식 (`docs/contracts/C-xx-짧은이름.md`)

```markdown
# C-xx 제목
status: 열림            # 열림 | 완료 | 중단
opened: YYYY-MM-DD
owner: Agent            # 수행 주체
approved_by: 사람 (D-xx)
links: FR-01, D-07      # 이 일이 근거로 삼는 요구·결정
oracle_edit: no         # 테스트 오라클 수정 허용 시에만 "approved (D-xx)"

## Goal
한두 문장.

## Done when
- 확인할 수 있는 문장만 쓴다. 명령·테스트·관찰로 통과/실패를 가를 수 있어야 한다.
- 예: `uv run pytest tests/oracle/test_fr03.py` 통과 (경계 시각 3건)

## Not allowed
- 범위 밖 기능, 건드리면 안 되는 파일, 쓰면 안 되는 방법.

## Evidence
- (완료 시) E-xx: 무엇을, 어느 커밋에서 확인했는지

## 변경 이력
- YYYY-MM-DD: 무엇을 왜 바꿨는지 (D-xx)
```

## 규칙

- Done when에 "잘", "충분히", "적절히" 같은 판정 불가능한 말을 쓰지 않는다. 쓰게 되면 사람에게 기준을 묻는다.
- build 단계의 구현 Contract는 한 번에 하나만 연다 (작게, 끝까지).
- Contract에 없는 일을 발견하면 하지 말고 목록으로 보고한다.
- Contract 번호는 지우거나 재사용하지 않는다.
