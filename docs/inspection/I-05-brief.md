# I-05 검토 지시서 — M2 구현 (C-06)

당신은 이 저장소의 Inspector다. `.claude/skills/inspection/SKILL.md`의 "Inspector가 할 일"만 한다. 파일을 고치지 않는다. `.env`와 `private/`는 읽지 않는다. 회차는 최대 3회차다(D-64: I-05는 정상 절차). 이번은 1회차다.

## 대상
- 이 worktree의 HEAD (main).
- M2 구현은 C-06이 열린 커밋 `89525d0` 뒤의 변경이다: `git log --oneline 89525d0..HEAD`, `git diff 89525d0..HEAD`. M2 전체(기획 포함)는 `c6a720e`(태그 `m1`) 뒤.
- 제품 코드: `app/`(특히 `chat.py`, `genui.py`, `main.py`, `answer.py`, `claims.py`, `ingest.py`, `search.py`, `db.py`), `frontend/`(`app/page.tsx`, `lib/genui.tsx`, `lib/chat.ts`, `app/api/[...path]/route.ts`), `compose.yaml`, `docker/api.Dockerfile`, `frontend/Dockerfile`, `.dockerignore`, `scripts/build_demo.py`, `scripts/capture_m2.py`, `demo/recordings/`
- 시험: `tests/oracle/`(새 파일과 `judge.py`), `tests/support/`, `tests/regression/`

## 기준 문서
- Contract `docs/contracts/C-06-m2-build.md`의 Done when (I-05 자신에 관한 마지막 줄은 대상 아님)
- `docs/milestones/M2-plan.md` 6.3의 M2-K1~K15 (K5·K8은 다음 반복, D-62)
- `docs/srs.md` v1.1의 M2 문장 (7.6절에 모은 변경: FR-02 T-02e, FR-04 T-04d(D-51), FR-11, FR-12, IF-01, IF-03, NFR-01, NFR-06, NFR-08, NFR-09)
- `docs/design.md` 10절, 결정 `docs/decisions.md` D-66~D-74, `AGENTS.md`의 절대 규칙
- 결과와 증빙: `docs/evidence/E-04-m2-check.md`와 `docs/evidence/E-04/`, `docs/milestones/M2-result.md`, `docs/trace.md`, `README.md`

## 알아 둘 것
- 마감은 2026-12-15다. "더 하면 좋은 것"보다 "기준을 못 지켰거나, 틀리거나, 기록이 사실과 다른 것"을 먼저 짚어 달라.
- 시험은 돌려도 된다: `uv sync`, `uv run pytest -q -rs` (가짜 SEC·가짜 Claude, 네트워크·비용 없음). 이 worktree에는 `frontend/node_modules`와 빌드가 없어 채팅 화면 시험은 까닭을 적고 건너뛴다. 건너뛴 것은 증빙(E-04)의 출력으로 대신 본다.
- 실제 모드 시험(`THESISFLOW_REAL_TESTS=1`), Docker, npm 명령은 돌리지 않는다 (비용·사람 허락).
- Claude 실제 호출은 M2에서 23회 썼다(재녹화 9, 실제 모드 시험 14). 다시 부르지 않는다.

## 할 일 (우선순위 순)
1. **기준 충족**: E-04가 "충족"이라고 쓴 M2-K마다, 그 근거(시험·증빙 원문)가 기준 문장을 정말 가르는지. 시험이 기준보다 약하게 판정하는 곳, 증빙 원문과 판정표가 다른 곳.
2. **결함**: 특히 생성형 UI 검사기(`app/genui.py`)를 지나는 수치·식, 렌더러가 계산 기록 밖 값을 그릴 길, 이어 묻기 맥락에 기준 시각 뒤 정보나 다른 종목이 섞일 길, 합본 제출 키 변경(`cik`) 뒤 인용·재등록·보관 처리, 부호·"만"·"달러" 수치 찾기의 잘못 잡기·놓치기, Compose에서 Key가 `web`이나 기록으로 새는 길.
3. **입력·예외 처리**: 채팅 경로의 Claude 실패, 끊긴 흐름, 빈 답, 잘못된 대화 ID.
4. **기록**: 추적표·README·M2 결과·E-04·결정의 "정한 사람"·worklog가 코드와 사실에 맞는지. README만 보고 처음 보는 사람이 실행할 수 있는지(C-02 A-02, A-05, A-07, A-08). 비밀값·개인 정보·식별 정보가 저장소에 들어간 흔적.

읽는 순서: Claude는 결정 목록을 앞(D-66)에서 뒤로, Codex는 뒤(D-74)에서 앞으로 읽는다.

## 보고서
- 첫 줄: `# I-05 1회차 검토 보고서 — <Claude|Codex>`
- 맨 앞에 표: C-06 Done when마다(마지막 줄 제외) "충족 / 미충족(지적 번호)"
- 지적은 스킬의 형식(F-n: 심각도·범주·위치·근거·재현·최소 수정)을 따른다.
- 기준 문장 밖의 의견은 `## 참고 (판정에 넣지 않음)`
- 마지막 줄: `판정: 통과` 또는 `판정: 수정 요청 (지적 n건)`
- 작성 Agent가 이 원문을 고치지 않고 `docs/inspection/I-05-R1-<claude|codex>.md`에 저장한다.
