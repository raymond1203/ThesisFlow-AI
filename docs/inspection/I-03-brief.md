# I-03 검토 지시서 — M1 구현 (C-04)

당신은 이 저장소의 Inspector다. `.claude/skills/inspection/SKILL.md`의 "Inspector가 할 일"만 한다. 파일을 고치지 않는다. `.env`와 `private/`는 읽지 않는다. 1회차다 (최대 3회차, D-37 H-02).

## 대상
- 이 worktree의 HEAD (main).
- M1 구현은 C-01을 닫은 커밋 `25ef150` 뒤의 변경이다: `git log --oneline 25ef150..HEAD`, `git diff 25ef150..HEAD`
- 제품 코드 `app/`, 데모 자료 `demo/`, 스크립트 `scripts/`, 시험 `tests/`(판정 기준 `tests/oracle/`, 측정 도구 `tests/support/`), `README.md`, `DESIGN.md`, 그리고 `docs/` 변경.

## 기준 문서
- Contract `docs/contracts/C-04-m1-build.md`의 Done when, M1 확인 기준 `docs/milestones/M1-plan.md` 5.3절 M1-K1~K12
- `docs/srs.md`: FR-02, FR-03, FR-04, FR-05, FR-09, FR-10, NFR-03(자동), NFR-07, NFR-08, NFR-09, IF-01~IF-04와 1.3·1.4절
- `docs/design.md`, `DESIGN.md`, 결정 `docs/decisions.md` D-37~D-50, `AGENTS.md`의 절대 규칙
- 증빙 `docs/evidence/E-03-m1-check.md`와 `docs/evidence/E-03/`, 추적표 `docs/trace.md`

## 알아 둘 것
- D-46~D-50으로 M2에서 화면(IF-01)이 채팅창으로 바뀌고 생성형 UI는 OpenUI로 하기로 했다. **M1은 입력 폼 화면으로 판정한다** (D-47). 채팅창이 없는 것은 M1의 결함이 아니다. 다만 그 변경이 SRS·추적표·결정·Contract에 서로 맞게 기록됐는지는 본다.
- 시험은 돌려도 된다: `uv run pytest -q` (가짜 SEC·가짜 Claude, 네트워크·비용 없음). 실제 모드 시험(`THESISFLOW_REAL_TESTS=1`)은 비용이 들어 돌리지 않는다.
- 데모 자료(`demo/`)는 실제 SEC 응답과 실제 Claude 응답을 녹화한 것이다. 손으로 고치면 안 된다.

## 할 일 (우선순위 순)
1. **기준 미충족**: C-04 Done when과 M1-K1~K12마다 E-03의 판정이 저장소 내용과 맞는지. "충족"이라 적었는데 근거가 모자라면 지적한다.
2. **오라클의 독립성**: `tests/oracle/`의 기대값이 SRS 판정 기준 문장에서 나왔는지, 구현에 맞춰진 흔적이 없는지. `tests/support/`의 가짜(SEC·Claude·시계)가 판정을 약하게 만들 여지가 있는지.
3. **결함**: 기준 시각 뒤 자료가 검색·계산·답에 섞일 수 있는 경로, 검사기(`app/claims.py`)가 SRS 1.4·T-04a~d 규칙과 다른 곳, 수치 계산(`app/calc.py`)이 FR-05 규칙과 다른 곳, SEC 재시도·요청 간격(IF-02), 입력 검사(IF-01), Claude 실패 처리(IF-03).
4. **입력·예외 처리 누락**: 위 밖에서 사용자가 만날 수 있는 실패.
5. **기록 불일치**: README·DESIGN.md·설계와 코드가 어긋난 곳(C-02 A-08), 추적표의 구현·확인 칸, 비밀값·개인 정보·식별 정보가 저장소에 들어간 흔적.

읽는 순서: Claude는 결정 목록을 앞(D-37)에서 뒤로, Codex는 뒤(D-50)에서 앞으로 읽는다.

## 보고서
- 첫 줄: `# I-03 1회차 검토 보고서 — <Claude|Codex>`
- 맨 앞에 표: M1-K1~K12마다 "E-03 판정에 동의 / 동의 안 함(지적 번호)"
- 지적은 스킬의 형식(F-n: 심각도·범주·위치·근거·재현·최소 수정)을 따른다.
- 기준 문장 밖의 의견은 `## 참고 (판정에 넣지 않음)`
- 마지막 줄: `판정: 통과` 또는 `판정: 수정 요청 (지적 n건)`
- 작성 Agent가 이 원문을 고치지 않고 `docs/inspection/I-03-R1-<claude|codex>.md`에 저장한다.
