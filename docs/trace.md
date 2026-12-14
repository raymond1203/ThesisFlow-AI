# 요구사항 추적표

제출 보고서 ① "요구사항 추적 표"의 원천이다. **요구를 지우지 않는다.** 바뀌거나 빠진 요구는 상태와 까닭으로 남긴다.

- 관리: 코드가 바뀌면 그 코드가 구현한 요구의 행을 갱신한다. 갱신하지 않으면 Stop Hook이 작업 종료를 막는다 (D-26).
- 상태: `검토 전` → `유지` / `수정` / `제외` / `신규` → `구현됨` / `일부 구현` / `미구현`. `변경`은 도중에 요구 자체가 바뀐 것(이전 내용과 까닭을 남김), `미구현 · 다음 반복`은 이번 제출 범위에서 뺀 것(D-49) `(초안)`은 SRS v1.0 초안 기준이며 사람 검토 뒤 뗀다
- 판정 기준(Oracle)과 마일스톤(M1·M2)은 `docs/srs.md`
- 출처: `v0` = 선행 기획(요구분석 문서)의 요구, `D-xx` = 이번 회전의 결정
- 구현: 파일 경로 또는 커밋 해시 / 확인 방법: 테스트 ID·명령·화면 확인 / 증빙: `E-xx`

## 기능 요구 (FR)

| ID | 요구 (한 줄) | 출처 | 상태 | 구현 (파일·커밋) | 확인 방법 | 증빙 | 까닭 (수정·제외·미구현일 때) |
|---|---|---|---|---|---|---|---|
| FR-01 | 기관별 계정·역할, 허용된 문서·보고서만 조회 | v0 FR01 | 미구현 · 다음 반복 (D-49) | | T-01a, T-01b (다음 반복) | | 기관 계정·문서 권한은 다음 반복, 로컬 사용자 전환만 (D-33). M2 범위를 채팅 전환(D-46)·생성형 UI·가설 검토로 줄여 다음 반복으로 미룸 (D-49, 이전 M2) |
| FR-02 | 공시·내부 문서 등록 (제목·종목·이용 가능 시각·버전·권한) | v0 FR02 | 일부 구현 (M1 범위 구현, M2 합본 제출 구현, T-02c 다음 반복 D-49) | `app/ingest.py`, `app/sec.py`, `app/text.py`, `app/db.py`, M2: `app/ingest.py`(구간 ID `{cik}-{accession}-p{seq}`, 문서 키 (cik, accession)), `app/db.py`, `app/search.py`, `app/main.py`(DB `thesisflow-v2.db`, 인용에 cik) | T-02a, T-02b, T-02d (M1), T-02c (다음 반복 D-49, 이전 M2), T-02e 합본 제출 `tests/oracle/test_t02e_combined_filing.py` (M2, D-51 (3), 데모 재녹화와 한 커밋 D-73). 합본 제출의 두 기업 인용이 각 CIK 구간을 가리키고, 한 기업의 재등록 보관이 다른 기업의 같은 문서를 건드리지 않음 — `tests/regression/test_i05_r1.py` (I-05 Codex F-3) | E-03, E-04 (T-02e, `a4902cd`) | 공시만 등록, 내부 문서 업로드·권한 메타데이터는 다음 반복 (D-33). M1은 원문 구간을 최신 10-K 1건 + 10-Q 2건만, 정정본 연결 T-02c는 다음 반복 (D-49, 이전 M2 D-37 H-15). SEC 받기 실패의 재시도와 "SEC 접근 실패" T-02d (D-39), 원문 받기 실패도 T-02d (D-40) |
| FR-03 | 권한이 있는 자료 중 분석 기준 시각까지 이용 가능했던 문서 버전만 검색 (availableAt ≤ cutoffAt) | v0 FR03 | 구현됨 | `app/search.py`, `app/calc.py`, `app/timeutil.py` | T-03a~c (M1) | E-03 | 권한 조건은 권한 기능이 없어 뺌 (I-02 F-11로 `수정` 표시, D-39). 데모 기준 시각은 분 단위로 정한 3개 (D-40) |
| FR-04 | 출처가 연결된 분석 초안 생성, 사실·해석·가정 구분 | v0 FR04 | 구현됨 (M1, M2 D-51 (1)(2) 반영) | `app/answer.py`, `app/claims.py`, `app/llm.py` (M2: `app/claims.py` 수치 찾기·비교에 부호·"만"·"달러", `app/answer.py` 지시문 규칙 3에 부호) | T-04a~f (M1), I-03 회귀 시험(여러 주장에 걸친 인용, 표시뿐인 블록의 인용, 빈 인용, 재등록 뒤 인용 구간) `tests/regression/test_i03_r1.py`. M2(D-51 (1)(2)): `tests/oracle/judge.py` T-04d 규칙 고침(C-06 `oracle_edit`), 새 오라클 `tests/oracle/test_t04d_sign_units.py` 20건(명세 예로 판정 규칙 가르기, 양식 이름·연도·분기·날짜 제외, 검사기 고침, 답 지시문) | E-03, E-04 (T-04d D-51, 재녹화·실제 모드 위반 0) | 답의 수치는 그 요청의 계산 기록과 입력값에서만 (G4). 검사기가 원문에 없는 인용을 지우고 틀린 수치를 바꿈, 근거 0건이면 답 없음 (D-39). 주장 = 유형 표시 단위 (D-40), 공백뿐인 첫 글은 주장 아님 (D-41). T-04d에 부호 비교·금액 단위(달러·만)를 더함, C-06 ⑤에서 판정 규칙·검사기·답 지시문에 반영 (D-51, I-03). 합본 제출 등록 오류는 M2 (D-51). 알려진 한계: 띄어 쓴 `달러`·`천`이 붙은 금액·한글 뒤 `-`·범위 표기는 검사기와 판정 규칙 모두 세지 않거나 다르게 셈 — 사람이 다음 반복으로 미룸 (I-05, D-76) |
| FR-05 | 기업·기간별 지표 비교 (입력·출처 버전·계산식·단위·결과 보존) | v0 FR05 | 구현됨 | `app/calc.py` | T-05a~d (M1) | E-03 | T-05c에 기간 불일치·`frame` 없음 사례 추가 (D-39), "값 없음"에 접수 시각을 찾지 못한 값 포함 (D-40) |
| FR-06 | 투자 가설의 지지·반대 근거와 추가 확인 사항 | v0 FR06 | 미구현 · 다음 반복 (D-62) | | T-06a, T-06b (다음 반복) | | M2 일정이 하루 늦어 다음 반복으로 넘김 (D-62, 사람 결정). 입력 경로는 채팅창 (D-49) |
| FR-07 | 검토자(운용역) 승인·반려 (작성자 자기 승인 불가, 미해결 핵심 오류·출처 누락이 있으면 승인 불가) | v0 FR07 | 미구현 · 다음 반복 (D-49) | | T-07a~d (다음 반복) | | M2 범위를 채팅 전환(D-46)·생성형 UI·가설 검토로 줄여 다음 반복으로 미룸 (D-49, 이전 M2) |
| FR-08 | 승인된 현재 버전만 출력, 이력 기록, 수정 시 승인 해제 | v0 FR08 | 미구현 · 다음 반복 (D-49) | | T-08a~c (다음 반복) | | 출력 형식은 SRS Q-10에서 정함 (v0는 PPTX·PDF). M2 범위를 채팅 전환(D-46)·생성형 UI·가설 검토로 줄여 다음 반복으로 미룸 (D-49, 이전 M2) |
| FR-09 | `ANTHROPIC_API_KEY`나 `SEC_USER_AGENT`가 없으면 데모 모드로 동작 (미국 반도체 예시) | D-11, D-13, D-38 | 구현됨 | `app/config.py`, `app/main.py`, `app/ingest.py`, `app/answer.py`, `scripts/build_demo.py`, `demo/` (NVDA·AMD 스냅샷, 녹화 9건. M2에서 동결한 답 지시문으로 다시 녹화, 계산 표 포함 D-73·D-74) | T-09a~d (M1), I-03 회귀 시험(고정 질문 글 바꾸기) `tests/regression/test_i03_r1.py`. M2: T-09a·T-09b 채팅판 — 브라우저 요청과 `web`(Next.js 서버, 연결 감시 `tests/support/node_net_guard.mjs`)의 localhost 밖 연결 0건 `tests/oracle/test_chat_screen.py` (C-06 ②). 데모 채팅 두 턴을 네트워크를 막은 서버 시험으로 바깥 연결 0건 — `tests/regression/test_i05_r1.py` (I-05 Claude F-6) | E-03, E-04 (재녹화 9건 재생, Compose 데모, clone 뒤 네트워크를 끊은 데모) | 데모는 NVDA·AMD와 고정 질문 3개 (D-37). 빠진 설정 이름 표시, 답은 질문 × 기준 시각 3개로 녹화, 예시 밖 티커 안내 (D-39) |
| FR-10 | 실제 모드에서 SEC 공시가 있는 모든 종목을 대상으로 함 | D-13 | 구현됨 | `app/ingest.py` | T-10a, T-10b (M1, 사람이 `.env`를 채운 뒤 실행, D-38), T-10b 실제 SEC 확인 (2026-12-13, Claude 호출 0, E-03), M2 채팅 경로의 없는 티커·새 티커 등록 (`test_chat_api.py`) | E-03 | 실제 모드는 Key와 `SEC_USER_AGENT`가 모두 있을 때 (D-38, R-07) |
| FR-11 | Claude 답변을 글만이 아니라 화면 구성요소(표·카드)로 표시 (생성형 UI, 차트는 다음 반복) | D-24 | 신규 · M2 구현됨 (C-06 ④, 표만. 차트는 다음 반복) · 확인됨 | `app/genui.py`(블록 떼기·검사기·`calc_values`), `app/answer.py`(계산 표 행 번호·지시문 규칙 5·녹화 계산 표 읽기), `app/main.py`(`check`), `app/chat.py`(턴 필드), `frontend/lib/genui.tsx`, `frontend/app/page.tsx`, `scripts/build_demo.py`(녹화에 계산 표) | T-11a~e (SRS v1.1, 설계 10.5): `tests/oracle/test_genui.py` 12건(T-11a 값·다시 열기, T-11c 금지 5종·까닭 저장, T-11d 읽을 수 없음 3종·짝 없는 표시), `tests/oracle/test_chat_screen.py`의 T-11a 화면(칸 글 = 계산 기록 표시값), T-11c·T-11d 화면(표 없음·주장 카드 수 같음·pageerror 0), T-11e(데모 생성형 UI 답, localhost 밖 요청 0·Node 가드 0, 시험용 녹화 `tests/oracle/fixtures/genui_demo/`). T-11b는 ②의 데모 채팅 시험. 긴 행 번호는 UI만 빼고 답은 그대로, 문장 가운데의 표식 글자는 답의 글 — `tests/regression/test_i05_r1.py` (I-05 Codex F-1·F-2). CRLF·NBSP 표식도 표식으로 — `tests/regression/test_i05_r2.py` (I-05 2회차 F-1) | E-04 (T-11a~e, 재녹화 9개 중 6개·실제 모드 7개 중 6개 답에 표, 뺀 표 0), E-04 (I-05 회귀 시험 포함 전체 시험 `pytest-clone-45601f7.txt`) | 방식이 바뀜: D-37 H-07(도구 호출 JSON + 서버 템플릿) → OpenUI(D-48) → Next.js 안의 React 렌더러, 표의 수치는 계산 표 행 번호로만 서버가 채움(D-59, R-10). 차트는 다음 반복(D-62) |
| FR-12 | 채팅창에서 자연어로 묻고 대화로 이어 답함 (이어 묻기, 진행 상태, 대화 다시 보기. 질문에서 종목 찾기는 다음 반복) | D-46 | 신규 · M2 구현됨 (T-12b 종목 찾기는 다음 반복) · 확인됨 | `frontend/app/page.tsx`, `frontend/lib/chat.ts`, `frontend/app/api/[...path]/route.ts`, `app/chat.py`, `app/main.py`(단계 함수 `prepare`·`find`·`write`·`check`, `/api/chat/...`), `app/db.py`(`conversations`·`turns`), `app/answer.py`(앞 턴 맥락) | T-12a(가짜 Claude판 4건: 같은·늦은 기준 시각은 넣음, 이른 기준 시각·다른 종목은 뺌), T-12c·T-12d·T-12e 서버 쪽 — `tests/oracle/test_chat_api.py` (C-06 ①). 화면 쪽 T-12a(메시지 4개 순서)·T-12c·T-12d·T-12e("답 쓰는 중"과 답 전 DOM에 주장 없음) — `tests/oracle/test_chat_screen.py` (C-06 ②). T-12a 실제판 `tests/oracle/test_real_chat.py`: 실제 Claude의 두 번째 답 생성 요청에 첫 답의 주장 글 7개가 모두 들어 있고 두 답 T-04a~d 위반 0건. T-12b 다음 반복. 없는 티커를 보내도 대화가 남음(서버·화면), 흐름이 끊기면 실패 안내 — `tests/regression/test_i05_r1.py` (I-05 Claude F-1·F-5) | E-04 (`docs/evidence/E-04/pytest-real-chat.txt`, `pytest-clone-5c3c2a9.txt`), E-04 (I-05 회귀 시험 포함 전체 시험 `pytest-clone-45601f7.txt`) | 사람이 M1 화면을 보고 원래 원한 제품이 채팅창 서비스였다고 지적 (D-46). 이어 묻기는 기준 시각·종목이 맞는 앞 턴만(P3, 타당성 평가). 진행 상태만 흘림(D-58). 종목 찾기는 다음 반복(D-62) |

## 비기능 요구 (NFR)

| ID | 요구 (한 줄) | 출처 | 상태 | 구현 (파일·커밋) | 확인 방법 | 증빙 | 까닭 |
|---|---|---|---|---|---|---|---|
| NFR-01 | 응답성 (v0: 검색 P95 ≤ 3초, 초안 생성 P95 ≤ 60초, 동시 15명) | v0 NFR01 | 수정 · M2 확인됨 (검색 20회·실제 모드 답 5회) | `app/search.py`, `app/main.py`(`/api/search`, `/api/chat/...`) | 검색: `/api/search` 데모 고정 질문 검색어 20회 ≤ 3초 `tests/oracle/test_nfr01_search_speed.py` (가장 긴 0.059초). 답: 실제 모드 채팅 답 5회 ≤ 60초 `tests/oracle/test_real_chat.py` (`THESISFLOW_REAL_TESTS=1`, 호출 한도 D-65): 18.1~26.7초, T-04a~d 위반 0건 | E-04 (`docs/evidence/E-04/pytest-real-chat.txt`, `real-chat-judge.txt`) | 동시 15명 부하는 로컬 1인 제품이라 제외 |
| NFR-02 | 수치 정확성 (초안 수치·기간·단위 일치율 95% 이상, 수치 100개 이상을 정답표와 대조) | v0 NFR02 | 미구현 · 다음 반복 (D-49) | | 정답표 대조, Q-11 (다음 반복) | | M2 범위를 채팅 전환(D-46)·생성형 UI·가설 검토로 줄여 다음 반복으로 미룸 (D-49, 이전 M2) |
| NFR-03 | 출처 정합성 (핵심 사실·수치에 유효 출처, 누락·허위 인용 0건) | v0 NFR03 | 일부 구현 (자동 판정만) | `app/claims.py` (자동 판정) | T-04b·c 자동 (M1), 사람 표본 20개 (다음 반복, D-49) | E-03 (자동 판정만) | 지지 여부는 자동 판정이 안 되어 사람 표본으로 (I-02 F-11로 `수정` 표시, D-39) |
| NFR-04 | 보안 (기관·문서 권한, 전송·저장 암호화) | v0 NFR04 | 제외 (D-33) | | — | | 기관·문서 권한이 다음 반복 (D-33). Key 보호는 NFR-09 |
| NFR-05 | 운영 신뢰성 (월 가용률 99.5%, 실패 기록) | v0 NFR05 | 미구현 · 다음 반복 (D-49) | | T-05R (다음 반복) | | 월 가용률은 운영 단계 요구라 다음 반복. 실패 기록·중복 방지만. M2 범위를 채팅 전환(D-46)·생성형 UI·가설 검토로 줄여 다음 반복으로 미룸 (D-49, 이전 M2) |
| NFR-06 | 사용 환경·사용성 (v0: Windows·macOS의 Chrome 최신·이전 1개 버전, 한국어 GUI, 대표 사용자 5명 중 4명 이상이 5분 안에 원문 확인) | v0 NFR06 | 수정 · M2 확인됨 (Windows, Chrome 158) | `frontend/app/page.tsx`, `frontend/lib/chat.ts`, `frontend/app/globals.css`, `tests/support/web.py`(Chrome으로 `next start` 화면 시험) | M2 화면 시험(Playwright, Windows Chrome) 통과와 Chrome 판 기록, T-11b 클릭 1번 (SRS v1.1). `tests/oracle/test_chat_screen.py` 9건 (C-06 ②, Chrome 판은 E-04에) | E-04 (화면 시험 11개 건너뜀 없음 `pytest-clone-5c3c2a9.txt`). I-05 뒤 새 clone `45601f7`에서 화면 시험 14개(채팅 9, I-05 회귀 3, M1 2) 건너뜀 없이 통과 (`pytest-clone-45601f7.txt`) | macOS 확인 장비 없음, 5명 평가는 다음 반복 후보 |
| NFR-07 | 재현성·감사 (입력·문서·계산식·모델 버전·승인·출력 이력 보존) | v0 NFR07 | 일부 구현 (계산·모델 이름) | `app/db.py`, `app/main.py` | T-05d, T-N07 모델 이름 저장 (M1, M2 채팅 답 `test_chat_api.py`), T-08c (다음 반복, D-49) | E-03 (계산·모델 이름) | |
| NFR-08 | 처음 쓰는 사람이 README만 보고 설치·실행 | G6, C-02 A-02 | 구현됨 (M1, clone 실행 M1-K9 2026-12-14 충족) / M2 Compose 구현됨, clone 실행 M2-K13 충족 (2026-12-14) | `README.md`, `app/__main__.py`, `scripts/capture_readme.py`, `compose.yaml`, `docker/api.Dockerfile`, `frontend/Dockerfile`, `.dockerignore` | 새 폴더 clone 실행 기록 (M1·M2 모두 Agent, D-66). M2: `.env` 없이 `docker compose up -d --build` → 데모 채팅 시나리오 (SRS v1.1, D-56). 증빙 스크립트 `docs/evidence/E-04/compose_check.py`(작업 트리 사본에서 api healthy·web running, `web`을 거친 데모 채팅 흐름과 M1 API 스모크, 브라우저 데모 시나리오 localhost 밖 요청 0건, C-06 ③) | E-03 (push 뒤 M1-K9 확인), E-04 (M2-K13 `clone-offline-d7760d4.txt`, I-05 뒤 M1 API 스모크까지 `clone-offline-45601f7.txt`, 2회차 처리 뒤 `clone-offline-1a407a8.txt`) | |
| NFR-09 | API Key·개인정보를 저장소에 두지 않음 (`.env`로만 주입) | D-02, C-02 A-09 | 구현됨 (M2 Compose 검사 포함) | `app/config.py`, `app/sec.py`, `compose.yaml`(Key는 `api`의 `env_file`만), `.dockerignore` | scan-tree, gitleaks, 로그 검사 (M1) M2(`compose_check.py --fake-key`, C-06 ③): 가짜 Key로 Compose를 띄워 `web` 환경·컨테이너 안 `.next`·응답·로그 0건, 두 이미지에 `.env`·`private/`·`data/` 없음 (SRS v1.1, 설계 10.7) | E-03, E-04 (M2-K12 `compose-fakekey-d7760d4.txt`, `gitleaks.txt`) | |

## 인터페이스 요구 (IF)

| ID | 요구 (한 줄) | 출처 | 상태 | 구현 (파일·커밋) | 확인 방법 | 증빙 | 까닭 |
|---|---|---|---|---|---|---|---|
| IF-01 | 사용자 GUI (종목·질문·기준 시각 입력, 주장–원문 연결, 검토 상태) → M2: 채팅창 (D-46) | v0 IF01 | 구현됨 (M1 입력 폼) → 변경 (M2, D-46, 채팅창 구현됨) | `app/main.py`, `app/templates/index.html`, `app/static/app.js`, `app/static/app.css` (M1), `frontend/app/page.tsx`, `frontend/lib/chat.ts`(보내기 전 칩 검사), `frontend/app/globals.css` (M2) | 화면 시험: 빠진 항목·형식 오류·미래 시각 (M1), M2: 같은 검사를 채팅창 칩에서(빈 종목 칩은 실제 모드만), T-12a·c·d·e (SRS v1.1, 설계 10.6). 서버 쪽 채팅 입력 검사(빠진 항목·형식·미래 시각, 데모 녹화 기준 시각, 데모 밖 종목)는 `test_chat_api.py` (C-06 ①). 칩 검사(빈 종목·빈 질문·형식·미래 시각, 요청 0건, 기본 지금)와 데모 칩(녹화 기준 시각 3개, 기본 가장 늦은 것), 실패 안내는 `test_chat_screen.py` (C-06 ②) | E-03 (M1 입력 폼), E-04 (채팅 입력 검사, M2-K14) | 권한 거부 구분 → 역할 거부. M1은 입력 폼으로 구현해 MVP로 남김 (D-47). M2에서 채팅창으로 바뀜: 사람의 원래 의도(채팅창 서비스)가 D-24 기록과 IF-01 문장에서 빠졌던 것을 M1 화면 검토에서 발견 (D-46). 검토 상태 표시는 FR-07과 함께 다음 반복 (D-49) |
| IF-02 | 공시·문서 입력 연계 | v0 IF02 | 구현됨 | `app/sec.py`, `app/ingest.py` | SEC 요청 기록의 간격, T-02b, T-02d (M1), 실제 요청 기록의 1초 안 최대 요청 수, I-03 회귀 시험(동시 요청: 가짜 SEC가 받은 시각, 늦게 보내는 스레드 포함, 요청 기록 24줄 모두 남음) `tests/regression/test_i03_r1.py` | E-03 | PDF·TXT 업로드는 다음 반복 (D-33). 요청 사이 간격은 앞 요청의 응답 시각부터 잼 (D-71). 요청 기록 시각은 실제로 보낸 시각(I-03 2회차), 동시 요청의 기록 쓰기는 잠금으로 줄 단위를 지킴(I-03 2회차 Claude 참고 2) |
| IF-03 | 생성 서비스 연계 (허용된 발췌문만 전달, 구조화된 주장·출처 수신) | v0 IF03 | 구현됨 | `app/answer.py`, `app/llm.py`, `app/genui.py`(생성형 UI 블록 떼기), `app/chat.py`·`app/main.py`(채팅 경로) | T-03b, 거절·시간 초과·형식 오류 주입(답 생성 호출과 변환 호출) (M1) M2: 채팅 경로 실패 주입(거절·시간 초과·형식 오류, 답 생성과 변환 각각)·이어 묻기 맥락은 `test_chat_api.py` (C-06 ①), 생성형 UI 블록 분리(블록 글은 주장으로 세지 않음, 주장 카드 수 같음)는 `test_genui.py`, 블록만 온 응답은 형식 오류로 1회 다시 요청 `tests/regression/test_i05_r1.py` (I-05 Claude F-4) (SRS v1.1, 설계 10.4·10.5). CRLF·NBSP로 쓴 블록만 온 응답도 다시 요청 1회 뒤 실패 — `tests/regression/test_i05_r2.py` | E-03, E-04 (채팅 경로 실패 처리, M2-K15), E-04 (I-05 회귀 시험 포함 전체 시험 `pytest-clone-45601f7.txt`) | 기관별 원문 분리는 기관 기능이 없어 뺌 (I-02 F-11로 `수정` 표시, D-39). 영어 검색어 변환 호출도 같은 실패 규칙 (D-40), 변환이 끝내 실패하면 답 생성 안 함 (D-41) |
| IF-04 | 계산 모듈 (수치·단위·기간·계산식 → 결과·기록 ID) | v0 IF04 | 구현됨 | `app/calc.py` | T-05a~d (M1) | E-03 | |
| IF-05 | 보고서 출력 (승인본, 출처·기준 시각·버전 유지) | v0 IF05 | 미구현 · 다음 반복 (D-49) | | T-08a~c, 실패 주입 (다음 반복) | | 형식은 Q-10. M2 범위를 채팅 전환(D-46)·생성형 UI·가설 검토로 줄여 다음 반복으로 미룸 (D-49, 이전 M2) |

## v0 유스케이스·인수 시험

기획 v0의 유스케이스와 인수 시험 ID를 지우지 않고 남긴다 (I-01 F-B3). 처리는 SRS v1.0 초안 5절. 시험의 판정 기준은 SRS의 T-xx로 이어진다.

| ID | 이름 / 검증 내용 (v0) | 연결 요구 (v0) | 판정 기준 (v0) | 상태 |
|---|---|---|---|---|
| UC01 | 자료 등록·버전 관리 | FR-02 | — | 수정 → FR-02, FR-03 (SRS v1.0 초안) |
| UC02 | 근거 기반 분석 작성 | FR-03, FR-04, FR-06 | — | 유지 (SRS v1.0 초안) |
| UC03 | 수치 비교·검증 | FR-05 | — | 유지 (SRS v1.0 초안) |
| UC04 | 보고서 검토·승인·출력 | FR-07, FR-08 | — | 유지 (출력 형식 Q-10) (SRS v1.0 초안) |
| UC05 | 사용자·권한 관리 | FR-01 | — | 수정 → FR-01 (사용자 전환만) (SRS v1.0 초안) |
| T01 | 권한 밖 문서·보고서 접근 거부 | FR-01 | — | 수정 → T-01a (SRS v1.0 초안) |
| T02 | 정상·손상·정정 문서 등록 | FR-02 | — | 유지 → T-02a~c (SRS v1.0 초안) |
| T03 | 기준 시각 경계·정정 버전 차단 | FR-03 | 예: 기준 18:00이면 18:00 공개 자료는 포함, 18:01 자료와 그 뒤 정정본은 제외 | 유지 → T-03a~c (SRS v1.0 초안) |
| T04 | 핵심 주장과 유효 원문 위치 연결 | FR-04 | — | 유지 → T-04a~f (SRS v1.0 초안) |
| T05 | 단위·기간·0 나눗셈 검증 | FR-05 | — | 유지 → T-05a~d (SRS v1.0 초안) |
| T06 | 지지·반대·없음 결과 표시 | FR-06 | — | 유지 → T-06a, b (SRS v1.0 초안) |
| T07 | 오류·자가 승인 거부와 승인 기록 | FR-07 | — | 유지 → T-07a~d (SRS v1.0 초안) |
| T08 | 승인본 출력·수정 후 출력 차단 | FR-08 | — | 유지 → T-08a~c (SRS v1.0 초안) |
| T09 | 고정 문서·질문, 동시 15명 부하로 시간 측정 | NFR-01 | 검색 P95 ≤ 3초 / 초안 P95 ≤ 60초 | 수정 → NFR-01 (1인 측정) (SRS v1.0 초안) |
| T10 | 초안 핵심 수치를 정답표·실제 원문과 대조 | NFR-02, NFR-03 | 수치 일치 ≥ 95% / 출처 누락·허위 ID 0건 | 유지 → NFR-02, NFR-03 (SRS v1.0 초안) |
| T11 | 다른 기관·문서 권한의 검색·링크·출력 시험 | NFR-04 | 권한 위반 100사례에서 원문 노출 0건 | 제외 (NFR-04, D-33) (SRS v1.0 초안) |
| T12 | 월 운영 로그 계산, 작업 실패·재시도 시험 | NFR-05 | 월 가용률 ≥ 99.5% / 중복 확정 0건 | 수정 → T-05R (재시도 중복만) (SRS v1.0 초안) |
| T13 | 지원 OS·브라우저, 사용자 과제 수행 평가 | NFR-06, IF-01 | 5명 중 4명 이상이 5분 안에 원문 확인 | 수정 → NFR-06, Q-12 (SRS v1.0 초안) |
| T14 | 저장한 입력으로 계산·승인 버전·이력 대조 | NFR-07 | 수치 재현 / 승인·출력 버전 일치 | 유지 → T-05d, T-08c (SRS v1.0 초안) |
| T15 | 손상 파일·응답 오류·단위 오류·출력 실패 주입 | IF-02~IF-05 | 오류·보류 표시 / 불완전 배포 0건 | 유지 → T-02b, T-02d, IF-03, IF-05, T-05R (SRS v1.0 초안) |
