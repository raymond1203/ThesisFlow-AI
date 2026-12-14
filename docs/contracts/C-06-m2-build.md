# C-06 M2 구현 — 채팅창과 생성형 UI 표, Compose 실행
status: 완료
opened: 2026-12-14
owner: Agent (Claude Code, 새 폴더 clone 실행 포함 D-66) / 사람 (승인·Key·실제 호출 허락)
approved_by: 사람 (D-68)
links: IF-01, IF-03, FR-02, FR-04, FR-09, FR-11, FR-12, NFR-01, NFR-06, NFR-08, NFR-09, D-50, D-51, D-52, D-56, D-58, D-59, D-62, D-63, D-65, D-66, D-67, D-68, D-69
oracle_edit: no (2026-12-14 새 오라클을 다 써서 되돌림. 열려 있던 동안의 범위: D-51, D-68)

## Goal
M2 계획(`docs/milestones/M2-plan.md`)을 D-62로 줄인 범위대로 구현한다. Next.js 채팅창에서 종목·기준 시각 칩과 질문으로 묻고, 진행 상태를 본 뒤 검사를 마친 출처 달린 답과 계산 기록에서만 값을 채운 생성형 UI 표를 받고, 같은 대화에서 이어 묻는다. `docker compose up` 하나로 실행되고 Key가 없으면 데모 모드다. 설계는 `docs/design.md` 10절.

## 시작 조건
- C-05 완료(I-04 처리, 사람 승인)
- 작업 트리 깨끗, `uv run pytest -q` 종료 코드 0

## Done when
- M2-K1~K4, K6, K7, K9~K15(`M2-plan.md` 6.3)마다 판정 결과가 증빙 `docs/evidence/E-04-*`에 있다. M2-K5·K8은 다음 반복(D-62)이라 판정하지 않는다
- `uv run pytest -q` 종료 코드 0. 새 화면 시험(`tests/oracle/test_chat_screen.py`)이 건너뛰지 않고 통과한 출력이 E-04에 있다
- 오라클: `git diff c6a720e..HEAD -- tests/oracle/`에서 바뀐 기존 파일은 `judge.py`의 T-04d 규칙(D-51)뿐이고 나머지는 새 파일이다. 새 오라클 파일 머리에 요구 ID와 T-xx가 있다
- README가 Compose 실행(준비물 Docker Desktop, `.env` 없이 데모 모드), M2 화면 캡처 1장 이상, M1 실행 방법(`uv run python -m app`)을 담는다
- `docs/trace.md`의 M2 요구 행에 구현 파일·확인 방법·E-04가 있다
- `docs/milestones/M2-result.md`(실습 과제 2 양식, M1 기준 ↔ M2 기준 ↔ 최종 비교, 검사기가 지운 인용 수·바꾼 수치 수·뺀 생성형 UI 수)가 있다
- M2 끝 Inspection(I-05, Claude 새 세션 + Codex) 원문과 처리 결과가 `docs/inspection/`에 있다

## 순서와 점검 (M2 계획 7절)
① 채팅 API(대화 표, 진행 상태 흐름, 이어 묻기, 종목 등록) → ② `frontend/` 채팅창 → ③ Compose → ④ OpenUI 표와 서버 검사기 (D-69) → ⑤ D-51 (1)(2) 부호·금액 단위(`judge.py` T-04d) → 답 지시문 동결 → D-51 (3) 구간 ID 변경·T-02e와 데모 재녹화 9회를 한 커밋으로 → 실제 모드 시험. 재녹화를 못 하면 (3)과 T-02e는 다음 반복 (I-04 Claude F-1). 단계마다 시험 전체가 통과한 커밋과 비밀값 검사 뒤 push(D-63). **12-15 06:00 점검**에서 남은 단계를 사람에게 묻는다(절단선 D-69: OpenUI 표 → M1 수치 표를 채팅 메시지에 그대로. 그래도 모자라면 Compose → README의 `uv`·`npm` 두 명령).

## Not allowed
- D-62로 다음 반복에 넘긴 것 구현: PostgreSQL 이전, 막대 차트, 질문에서 종목 찾기(T-12b), 가설 검토(FR-06). M1 계획·M2 계획의 제외 범위
- 기존 오라클의 기대 결과 고치기. 허용은 `judge.py`의 T-04d 규칙에 D-51(부호, "달러"·"만")을 넣는 것과 새 오라클 파일 쓰기뿐. 새 오라클을 다 쓰면 `oracle_edit: no`로 되돌린다
- M1 화면(`/`)과 M1 API(`/api/analyses` 등)의 계약을 바꾸기
- 사람이 허락한 수를 넘는 Claude 실제 호출: M2 합계 29회 = 데모 재녹화 9 + 실제 모드 채팅 시험 14 + 개발 확인 6 (D-50, D-65, 다시 하는 호출 포함). 넘을 것 같으면 멈추고 묻는다. 답 지시문 동결 전에는 녹화하지 않는다
- Key·`SEC_USER_AGENT` 값·개인 정보를 코드·로그·커밋·증빙에 넣기, `.env`를 읽거나 쓰기(앱이 실행 중에 읽는 것은 제외), Key 값을 출력하는 명령(`docker compose config`, 컨테이너 안 `env`)
- 비밀값 검사(`scan-tree`, `gitleaks`, AI 표기 검사) 없이 push

## Evidence
- E-04 (`docs/evidence/E-04-m2-check.md`): M2-K1~K4, K6, K7, K9~K15 판정과 원문(`docs/evidence/E-04/`). 새 clone `5c3c2a9`에서 전체 시험 173 passed·6 skipped(실제 모드), 화면 시험 건너뜀 없음. I-05 처리 뒤 새 clone `45601f7`에서 183 passed·6 skipped, 오프라인 Compose 확인(M1 API 스모크 포함) 통과. 실제 모드 채팅 시험 `a4902cd` 2 passed, Claude 23회(재녹화 9 + 실제 모드 14)
- M2 결과: `docs/milestones/M2-result.md`. README M2: `d7760d4`, `5c3c2a9`
- I-05: 지시서 `docs/inspection/I-05-brief.md`, 1회차 보고서 `I-05-R1-claude.md`(9건)·`I-05-R1-codex.md`(5건), 처리 표 `I-05-R1-response.md`. 고침은 `45601f7`, 사람 결정 D-76(금액 표기 범위는 다음 반복)·D-74 승인. 2회차 보고서 `I-05-R2-claude.md`(3건)·`I-05-R2-codex.md`(2건), 처리 표 `I-05-R2-response.md`, 고침 `1a407a8`, D-75 사람 승인. 사람이 3회차 없이 닫음
- Done when 확인 (2026-12-15, `1a407a8`): (1) M2-K 판정 E-04 (2) 새 clone 전체 시험 187 passed·6 skipped, 화면 시험 건너뜀 없음 `E-04/pytest-clone-1a407a8.txt` (3) `git diff --diff-filter=M c6a720e..HEAD -- tests/oracle/` → `judge.py`뿐 (4) README Compose·화면·M1 실행 (5) 추적표 M2 행 (6) `M2-result.md` (7) I-05 원문·처리 표

## 변경 이력
- 2026-12-14: Agent가 제안 (C-05 끝, D-62 범위). `oracle_edit`의 범위는 D-51과 새 오라클 파일
- 2026-12-14: I-04 1회차 처리 반영: 순서에서 D-51 (3)을 재녹화와 한 커밋으로 옮김 (I-04 Claude F-1)
- 2026-12-14: 사람이 승인해 열림 (D-68). 순서는 Compose를 OpenUI 표보다 먼저 (D-69)
- 2026-12-14: 답 지시문 동결(D-73), D-51 (3)·T-02e·재녹화 9회(`a4902cd`), 실제 모드 채팅 시험(14회) 뒤 새 오라클을 다 써서 `oracle_edit: no`로 되돌림. 이 Contract에서 쓴 새 오라클: `test_chat_api.py`, `test_chat_screen.py`, `test_genui.py`, `test_t04d_sign_units.py`, `test_t02e_combined_filing.py`, `test_nfr01_search_speed.py`, `test_real_chat.py`, `fixtures/genui_demo/`. 고친 기존 오라클: `judge.py`의 T-04d 규칙(D-51)
- 2026-12-15: I-05 2회차 처리(`1a407a8`)와 새 clone 확인 뒤, 사람이 3회차 없이 I-05를 닫고 C-06을 끝내기로 정함. Done when 7개를 확인하고 완료
