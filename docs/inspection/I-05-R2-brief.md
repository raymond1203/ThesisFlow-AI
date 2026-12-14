# I-05 2회차 검토 지시서 — M2 구현 (C-06)

당신은 이 저장소의 Inspector다. 1회차 지시서 `docs/inspection/I-05-brief.md`의 규칙을 그대로 따른다: 읽기만 하고, `.env`·`private/`는 읽지 않고, 실제 모드 시험·Docker·npm 명령은 돌리지 않으며, Claude 실제 호출을 하지 않는다. 이 문서는 2회차에서 달라지는 것만 적는다. 최대 3회차다 (D-64). 사람이 2026-12-15에 "고친 부분만" 2회차를 돌리기로 정했다.

## 대상
- 이 worktree의 HEAD (main).
- 1회차 대상은 커밋 `b1b07e0`였다. 그 뒤 바뀐 것: `git log --oneline b1b07e0..HEAD`, `git diff b1b07e0..HEAD`
- 1회차 보고서: `docs/inspection/I-05-R1-claude.md`, `I-05-R1-codex.md`. 처리 표: `docs/inspection/I-05-R1-response.md`
- 바뀐 제품 코드: `app/answer.py`, `app/genui.py`, `app/main.py`, `frontend/app/page.tsx`
- 새 시험: `tests/regression/test_i05_r1.py` (10개, 처리 전 코드에서 8개 실패한 원문은 `docs/evidence/E-04/regression-i05-before-b1b07e0.txt`)
- 바뀐 증빙·기록: `docs/evidence/E-04-m2-check.md`와 `docs/evidence/E-04/`의 `*45601f7*`·`regression-i05-*` 파일, `clone_offline_check.py`, `docs/milestones/M2-result.md`, `docs/trace.md`, `docs/design.md` 10.3·10.5, `README.md`, `docs/decisions.md` D-74~D-76, `docs/srs.md` T-03b, `docs/worklog.md`, `docs/sessions.md`

## 할 일 (우선순위 순)
1. 1회차 지적마다 처리 표의 처리가 실제로 되었는지 판정한다(해결 / 해결 안 됨 / 새 문제). 자기 보고서의 지적부터 하고, 다른 Inspector의 지적도 본다.
2. `b1b07e0..HEAD`의 코드 변경이 새 결함을 만들지 않았는지 본다. 특히:
   - UI 표식을 줄 단위로만 알아보게 바꾼 뒤, 정상 답(데모 녹화 9건 포함)의 주장·표가 그대로인지, 표식 앞뒤 공백·CRLF에서 어떻게 되는지
   - "UI 블록 밖 글이 없으면 형식 오류"가 글이 있는 정상 답을 잘못 실패시키지 않는지, 다시 요청 횟수(1회)와 맞는지
   - 행 번호를 `C` 뒤 1~6자리로 제한한 것이 정상 표를 빼지 않는지
   - 화면의 404 구분(`kind: "conversation"`), 끊긴 흐름 처리, 상태 조회 실패 처리가 다른 오류에서 대화를 지우거나 질문을 잃지 않는지
3. 새 회귀 시험의 기대 결과가 파일 머리의 SRS·설계 문장에서 나왔는지, 구현에 맞춘 흔적이 없는지 본다. `tests/oracle/`이 `b1b07e0` 뒤 바뀌지 않았는지 본다 (C-06 `oracle_edit: no`).
4. 사람이 정한 것(D-76: 금액 표기 범위는 다음 반복, D-74 승인)은 결정 내용을 판정하지 말고, 처리 표·E-04·M2 결과·추적표·SRS에 맞게 적혔는지만 본다.
5. 1회차에서 놓친 문제는 심각도 "높음"만 지적으로 세고, 나머지는 "참고"에 둔다.

## 알아 둘 것
- 시험은 돌려도 된다: `uv run pytest -q -rs`. Claude 쪽 worktree에는 작성 Agent가 `uv sync`와 `frontend`의 `npm ci`·`npm run build`를 미리 해 두어 화면 시험도 돌 수 있다(무시되는 파일이라 `git status`에 나오지 않는다). Codex 쪽은 읽기 전용이라 시험을 못 돌릴 수 있다. 그때는 E-04의 원문으로 대신 본다.
- 마감은 2026-12-15다.

## 보고서
- 첫 줄: `# I-05 2회차 검토 보고서 — <Claude|Codex>`
- 맨 앞 표: "1회차 지적별 판정" (자기 지적 전부, 그리고 다른 Inspector 지적 가운데 본 것)
- 지적 형식, 참고, 마지막 줄(`판정: 통과` 또는 `판정: 수정 요청 (지적 n건)`)은 1회차와 같다.
- 작성 Agent가 이 원문을 고치지 않고 `docs/inspection/I-05-R2-<claude|codex>.md`에 저장한다.
