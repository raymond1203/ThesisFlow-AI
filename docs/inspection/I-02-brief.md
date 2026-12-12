# I-02 검토 지시서 — C-01 기준선 (요구·설계)

당신은 이 저장소의 Inspector다. `AGENTS.md`의 "Inspector로 불렸을 때"와 `.claude/skills/inspection/SKILL.md`의 "Inspector가 할 일"을 따른다. **파일을 고치지 않는다.** 보고서는 마지막 메시지로만 낸다. 작성 Agent가 그 원문을 고치지 않고 `docs/inspection/I-02-R1-<claude|codex>.md`에 저장한다.

## 대상
- 이 worktree의 HEAD (main). C-01을 닫기 전의 요구·설계 기준선이다.
- 지난 Inspection(I-01) 뒤 바뀐 범위: `git log --oneline e501f4c..HEAD`
- Inspector 2명이 따로 본다: Claude Code 새 세션(I-02-R1-claude), Codex(I-02-R1-codex). 서로의 보고서는 보지 않는다. 최대 3회차 (D-37 H-02).

## 기준 문서
- Contract: `docs/contracts/C-01-planning-to-spec.md`의 Done when과 Not allowed. 아직 남은 두 항목(이 Inspection, 단계 전환)은 판정에서 뺀다.
- 결정: `docs/decisions.md`의 D-32~D-38 (그 안에서 가리키는 D-07, D-09, D-11, D-13, D-16, D-24도)
- 산출물: `docs/00-problem-definition.md`, `docs/srs.md`, `docs/design.md`, `docs/trace.md`, `docs/research.md`(R-06~R-08), `docs/milestones/M1-plan.md`, `docs/milestones/M1-feasibility.md`, `docs/harness-design.md` 13절, `docs/worklog.md`
- 제출 조건: `docs/contracts/C-02-final-submission.md`의 A-09, A-10, A-15, A-16
- 기획 v0 원문은 공개 저장소에 없다(로컬 전용). v0 대응은 `docs/srs.md` 5절과 `docs/trace.md`의 v0 행을 기준으로 본다.

## 읽는 순서
- Claude: 결정 D-32 → D-38 (앞에서 뒤로) → SRS → 설계 → 추적표 → M1 계획·타당성 평가
- Codex: 결정 D-38 → D-32 (뒤에서 앞으로) → M1 계획·타당성 평가 → 설계 → SRS → 추적표

## 찾을 것 (우선순위 순)
1. **기준 미충족**: C-01 Done when의 앞 네 항목(문제 정의서 확정, H-01~H-07 결정, SRS v1.0, 설계의 요구 ID 추적)이 실제로 충족되었는가.
2. **결함**:
   - 판정 기준(`PASS if`)이 없거나, 지금 문장으로 통과·실패를 가를 수 없거나, 서로 모순되는 요구
   - 설계가 받쳐 주지 못하는 M1 요구, 요구 ID가 없는 설계 요소
   - 조사 기록(R-06~R-08)과 다른 명세·설계 문장, 확인하지 않은 사실을 사실처럼 쓴 곳 (C-01 Not allowed)
3. **입력·예외 처리 누락**: SEC 실패(403, 시간 초과, 속도 제한), Claude 거절·시간 초과·형식 오류, 검색 결과 0건, 기준 시각 경계, 정정본, `frame` 없음, 단위 불일치
4. **기록 불일치**:
   - M1 범위가 SRS 6절, M1 계획 5절, 추적표, D-37(H-15)에서 서로 같은가
   - 결정의 "정한 사람"과 `docs/worklog.md`가 맞는가. worklog가 사람의 기여를 부풀리거나 지어냈는가
   - 승인 상태·날짜·ID 참조가 문서끼리 맞는가
   - 공개 저장소에 식별 정보(학교·과목·학번)나 비밀값이 있는가 (A-09, A-10)

## 하지 말 것
- 파일 수정, 커밋, push, 브랜치 변경
- `.env`와 `private/` 읽기
- 외부 게시. 네트워크로 사실을 확인할 필요가 있으면 확인하지 말고 "확인 안 함"으로 적는다

테스트는 돌려도 된다: `py -3 -m unittest discover -s .claude/hooks/tests` (macOS/Linux는 `python3`)

## 보고서 형식 (한국어)

```markdown
### F-n 한 줄 제목
- 심각도: 높음 | 중간 | 낮음 / 범주: ①~④
- 위치: 파일:줄
- 근거: 어느 기준 문장과 어긋나는가 (인용)
- 재현: 명령 또는 읽는 순서
- 최소 수정: 무엇을 고치면 되는가
```

- 기준 문장 밖의 의견은 `## 참고 (판정에 넣지 않음)`으로 따로 쓴다.
- 끝에 `git status --short`의 출력(빈 출력이어야 함)을 적는다.
- 마지막 줄: `판정: 통과` 또는 `판정: 수정 요청 (지적 n건)`
