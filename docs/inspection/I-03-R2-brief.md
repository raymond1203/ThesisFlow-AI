# I-03 2회차 검토 지시서 — M1 구현 (C-04)

당신은 이 저장소의 Inspector다. 1회차 지시서 `docs/inspection/I-03-brief.md`의 규칙(읽기만, `.env`·`private/` 읽지 않음, 실제 모드 시험 돌리지 않음, 보고서 형식)을 그대로 따른다. 이 문서는 2회차에서 달라지는 것만 적는다. 최대 3회차다 (D-37 H-02).

## 대상
- 이 worktree의 HEAD (main).
- 1회차 대상은 커밋 `58b6e29`였다. 그 뒤 바뀐 것: `git log --oneline 58b6e29..HEAD`, `git diff 58b6e29..HEAD`
- 1회차 보고서: `docs/inspection/I-03-R1-claude.md`, `I-03-R1-codex.md`. 처리 표: `docs/inspection/I-03-R1-response.md`
- 새로 생긴 것: 회귀 시험 `tests/regression/test_i03_r1.py`, M1 결과 `docs/milestones/M1-result.md`, E-03의 "I-03 1회차 뒤 추가 확인"

## 할 일
1. 1회차 지적마다 처리 표의 처리가 실제로 되었는지 판정한다(해결 / 해결 안 됨 / 새 문제). 자기 보고서의 지적부터 하고, 다른 Inspector의 지적도 본다.
2. `58b6e29..HEAD`의 코드 변경(`app/claims.py`, `app/sec.py`, `app/ingest.py`, `app/main.py`)이 새 결함을 만들지 않았는지 본다. 특히: 주장 나누기가 녹화 답의 결과를 바꾸지 않는지, 요청 간격 잠금이 재시도 대기(1·2·4초)와 맞는지, "보관됨" 문서가 검색·계산·기준 시각 필터에 섞이지 않는지.
3. 회귀 시험의 기대 결과가 파일 머리의 SRS 문장에서 나왔는지, 구현에 맞춘 흔적이 없는지 본다.
4. "사람 결정 대기"인 항목(부호, 금액 단위, 합본 제출)은 결정 내용을 판정하지 말고, 처리 표·E-03·M1 결과에 대기 상태가 맞게 적혔는지만 본다.
5. 1회차에서 놓친 문제는 심각도 "높음"만 지적으로 세고, 나머지는 "참고"에 둔다.

## 보고서
- 첫 줄: `# I-03 2회차 검토 보고서 — <Claude|Codex>`
- 맨 앞 표: "1회차 지적별 판정" (자기 지적 전부, 그리고 다른 Inspector 지적 가운데 본 것)
- 지적 형식, 참고, 마지막 줄은 1회차와 같다.
- 작성 Agent가 이 원문을 고치지 않고 `docs/inspection/I-03-R2-<claude|codex>.md`에 저장한다.
