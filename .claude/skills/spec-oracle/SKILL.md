---
name: spec-oracle
description: Use when turning a requirement (FR/NFR/IF in docs/srs.md) into tests, and before writing any expected value in a test. Derives the test requirement and the oracle (pass/fail rule) from the specification sentence instead of letting the agent invent the expected result.
---

# Spec → Test Oracle

Test Oracle은 "어떤 결과가 나와야 맞는지"를 정하는 기준이다. Agent에게 "테스트 만들어 줘"만 하면 무엇을 시험할지도, 정답도 Agent가 정하게 된다. 이 스킬은 정답의 출처를 **명세 문장**으로 고정한다.

## 순서

1. **요구 문장 인용**: SRS에서 요구 ID와 문장을 그대로 옮긴다.
2. **시험할 것(Test Requirement)** 뽑기: 입력, 조건, 관찰할 출력을 나눈다.
3. **Oracle 쓰기**: `PASS if <측정값> <비교> <기준>`, 아니면 FAIL. 기준값의 출처(요구 문장, 공시 원문, 공식 문서)를 적는다.
4. **판정 불가 지점 찾기**: 문장에 숫자가 있어도 경계(포함/제외), 단위, 시간대, 반올림이 정해지지 않았으면 **멈추고 사람에게 묻는다**. 묻고 받은 답은 SRS에 반영(D-xx)한 뒤에 쓴다.
5. **종류 고르기**
   - 값 오라클: "이 입력에는 이 출력" (사례 하나에만 쓰임)
   - 성질 오라클: "어떤 입력에도 늘 참" (예: 인용된 문서의 공개 시각 ≤ 기준 시각)
   - 화면 오라클: 화면에 무엇이 보여야 하는가, 요청이 나가는가
6. 오라클은 `tests/oracle/` 아래에 둔다. 파일 머리에 요구 ID와 출처를 적는다. 이 폴더는 Hook이 보호한다: 바꾸려면 Contract에 `oracle_edit: approved (D-xx)`가 있어야 한다.

## 표 형식 (SRS 또는 테스트 계획에 남김)

| 요구 | 시험할 것 | Oracle | 기준의 출처 | 테스트 ID |
|---|---|---|---|---|
| FR-03 | 기준 시각 직후 공개 문서 | PASS if 검색 결과에 없음 | FR-03 문장, 경계 규칙 D-xx | T-03a |

## 하지 말 것

- 구현을 먼저 돌려서 나온 값을 기대값으로 적기 (오라클이 구현을 따라가게 됨)
- 실패하는 테스트를 통과시키려고 기대값을 고치기
- LLM 출력 문장을 그대로 기대값으로 쓰기 (생성 결과는 성질 오라클로 검사)
