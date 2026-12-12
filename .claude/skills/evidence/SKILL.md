---
name: evidence
description: Use when closing a Contract, before claiming that something works, and before a commit that completes a requirement. Produces a traceable evidence record (requirement — test case — result — commit) in docs/evidence/.
---

# Evidence

"됐습니다"는 증빙이 아니다. 증빙은 다음 세 물음에 답하고, 서로 이어져 있어야 한다.

1. **어느 코드에서 나온 결과인가**: 커밋 해시, 작업 트리가 깨끗했는지
2. **어떤 Oracle로 갈랐나**: 테스트 ID와 그 테스트가 근거로 삼는 요구 ID
3. **결과는 무엇인가**: 실행한 명령, 종료 코드, 통과/실패/건너뜀 수, 화면 캡처

## 순서

1. 작업 트리를 커밋해 깨끗하게 만든다 (`git status --porcelain` 빈 출력).
2. 판정 명령을 실행한다 (예: `uv run pytest -q tests/oracle`). 출력을 요약하지 말고 원문을 저장한다.
3. 화면이 Oracle이면 Playwright로 캡처한다 (webapp-testing 스킬).
4. `docs/evidence/E-xx.md`를 쓴다.
5. 관련 Contract의 `## Evidence`와 추적표(`docs/trace.md`)에 E-xx를 적는다.

## 형식

```markdown
# E-xx 제목
commit: <해시>   tree: clean
contract: C-xx   requirements: FR-03, NFR-02
command: uv run pytest -q tests/oracle/test_fr03.py
exit: 0   result: 5 passed, 0 failed, 0 skipped
artifacts: docs/evidence/E-xx/ (로그, 캡처)

## 확인한 것
## 확인하지 않은 것   ← 반드시 쓴다. Agent와 사람이 함께 찾는다.
```

## 규칙

- 확인하지 않은 것을 확인했다고 쓰지 않는다. "~일 것이다", "아마"로 끝나는 문장은 증빙이 아니다.
- 실패한 결과도 증빙으로 남긴다. 지우지 않는다.
- 증빙 파일에 API Key, 개인 이메일, 로컬 절대 경로를 넣지 않는다.
