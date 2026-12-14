# E-04 M2 확인 기준 M2-K1~K15 판정

commit: `1a407a8` (I-05 2회차 처리까지 한 마지막 제품 코드. 그 전 결과는 `45601f7`(1회차 처리)·`5c3c2a9`·`a4902cd`. 각 결과의 커밋은 아래 표의 코드 칸)   tree: clean (아래 각 명령을 돌린 시점)
contract: C-06   requirements: IF-01, IF-03, FR-02, FR-04, FR-09, FR-11, FR-12, NFR-01, NFR-06, NFR-08, NFR-09
date: 2026-12-14~15 (KST), Claude Code (S-09 대화를 이어 온 세션). I-05 처리 뒤 다시 돌린 결과(1회차 `45601f7`, 2회차 `1a407a8`)를 위 줄에 더했다

| 명령 | 코드 | 종료 코드 | 결과 | 원문 |
|---|---|---|---|---|
| GitHub에서 새로 clone한 폴더에서 README "Docker 없이" 절차 뒤 `uv run pytest -q -rs` (I-05 2회차 처리 뒤) | `1a407a8` | 0 | 187 passed, 6 skipped (건너뛴 6개는 모두 실제 모드 시험). 화면 시험 14개 건너뜀 없음, 빌드 뒤 작업 트리 깨끗 | `E-04/pytest-clone-1a407a8.txt` |
| `clone_offline_check.py` (새 clone, I-05 2회차 처리 뒤) | `1a407a8` | 0 | 통과 (M1 API 스모크 200·주장 8, 브라우저 요청 14건 모두 localhost) | `E-04/clone-offline-1a407a8.txt`, `E-04/m2-k13-offline-1a407a8.png` |
| I-05 2회차 회귀 시험 `tests/regression/test_i05_r2.py` 4개를 처리 전 코드에서 | `191259b` (+ 이 시험 파일만) | 1 | 4 failed. 처리 뒤에는 위 전체 시험에서 통과 | `E-04/regression-i05-r2-before-191259b.txt` |
| 데모 녹화 9건 재생, I-05 2회차 처리 뒤 | `1a407a8` (새 clone) | 0 | 9건 모두 상태 ok, T-04a~d 위반 0건, `a4902cd` 재생과 9건 모두 같음 | `E-04/demo-replay-1a407a8.txt` |
| GitHub에서 새로 clone한 폴더에서 README "Docker 없이" 절차 뒤 `uv run pytest -q -rs` (I-05 처리 뒤) | `45601f7` | 0 | 183 passed, 6 skipped (건너뛴 6개는 모두 실제 모드 시험). 채팅 화면 9·I-05 회귀 화면 3·M1 화면 2 포함, 빌드 뒤 작업 트리 깨끗 | `E-04/pytest-clone-45601f7.txt` |
| `clone_offline_check.py` (새 clone, I-05 처리 뒤. M1 API 스모크와 브라우저 판을 더한 판) | `45601f7` | 0 (2차) | 통과. 1차는 Docker Desktop이 꺼져 있어 `docker compose up`에서 멈춤(이 PC 상태, 켠 뒤 새 폴더에 다시 clone) | `E-04/clone-offline-45601f7.txt`, `E-04/clone-offline-45601f7-try1.txt`, `E-04/m2-k13-offline-45601f7.png` |
| I-05 회귀 시험 `tests/regression/test_i05_r1.py` 10개를 처리 전 코드에서 | `b1b07e0` (+ 이 시험 파일만) | 1 | 8 failed, 2 passed. 통과한 둘은 "시험이 빠졌다"는 지적(Claude F-6, Codex F-3)이라 처리 전에도 통과가 맞음. 처리 뒤에는 위 전체 시험에서 10개 모두 통과 | `E-04/regression-i05-before-b1b07e0.txt` |
| 데모 녹화 9건 재생(채팅 API, 판정 규칙 전체), I-05 처리 뒤 | `45601f7` (새 clone) | 0 | 9건 모두 상태 ok, T-04a~d 위반 0건. 주장·인용·확인 필요·표 유무가 `a4902cd` 재생과 9건 모두 같음 (생성형 UI 표식을 줄 단위로 바꾼 뒤에도) | `E-04/demo-replay-45601f7.txt` |
| GitHub에서 새로 clone한 폴더에서 README "Docker 없이" 절차(`uv sync`, `npm ci`, `npm run build`) 뒤 `uv run pytest -q -rs` | `5c3c2a9` | 0 | 173 passed, 6 skipped (건너뛴 6개는 모두 실제 모드 시험). 채팅 화면 9·M1 화면 2 포함, 빌드 뒤 작업 트리 깨끗 | `E-04/pytest-clone-5c3c2a9.txt` |
| `THESISFLOW_REAL_TESTS=1 uv run pytest -q -s tests/oracle/test_real_chat.py` | `a4902cd` | 0 | 2 passed (162.5초). Claude 호출 14회(질문 7개 × 검색어 변환 1 + 답 1, 다시 요청 0, D-65 한도 14) | `E-04/pytest-real-chat.txt` |
| 실제 모드 시험이 남긴 DB로 판정 규칙 전체 | `a4902cd` | 0 | 답 7개, 주장 50(사실 34), T-04a~d 위반 0건, 검사기가 지운 인용 0·바꾼 수치 0 | `E-04/real-chat-judge.txt` |
| `clone_offline_check.py` (새 clone, README의 `docker compose up -d --build`, Docker 내부 전용 네트워크로 옮긴 뒤 데모 시나리오) | `d7760d4` | 0 (2차) | 통과. 1차는 공개 포트 문제로 시나리오 전에 멈춤(아래) | `E-04/clone-offline-d7760d4.txt`, `E-04/m2-k13-offline.png` |
| `compose_check.py --fake-key` (새 clone) | `d7760d4` | 0 | 통과 | `E-04/compose-fakekey-d7760d4.txt` |
| `compose_check.py` (데모, `a4902cd`를 내보낸 폴더) | `a4902cd` | 0 | 통과 | `E-04/compose-demo-a4902cd.txt` |
| 데모 녹화 9건 재생(채팅 API, 판정 규칙 전체) | `a4902cd` | 0 | 9건 모두 상태 ok, T-04a~d 위반 0건 | `E-04/demo-replay-m2.txt` |
| `scripts/build_demo.py record` (재녹화) | `a4902cd` 직전 작업 트리 | 0 | 9건 녹화, Claude 호출 9회(다시 요청 0, 한도 9) | 녹화 파일 `demo/recordings/*.json`의 `round: M2` |
| `harness.py scan-tree`, `gitleaks`, 커밋 메시지 AI 표기 검사 | push마다, 마지막은 `45601f7` | 0 | 매번 통과. git 이력 전체 비밀값 0건, 커밋 메시지 AI 작성자 표기 0건, 작성자 `raymond1203` 하나. gitleaks 원문은 `5c3c2a9` 무렵 커밋 69개를 본 실행(`gitleaks.txt`)과 `1a407a8`에서 74개를 본 실행(`gitleaks-1a407a8.txt`) 두 개다. 그 사이 push 때의 실행(`45601f7`의 71개 등)은 출력을 남기지 않았다 (I-05 2회차 Claude F-2) | `E-04/gitleaks.txt`, `E-04/gitleaks-1a407a8.txt`, `E-04/scan-tree.txt` |

M2의 Claude 실제 호출: 재녹화 9 + 실제 모드 채팅 시험 14 + 개발 확인 0 = **23회** (사람이 허락한 29회 안, D-50·D-65).
시험 파일별 개수(`45601f7`, 모두 189개): 채팅 API 34, 수집 23, 입력·Claude 실패 21, T-04d 부호·단위 20, 수치 계산 16, 생성형 UI 12, I-05 회귀 10(서버 7·화면 3), 채팅 화면 9, I-03 회귀 8, 데모 스냅샷 8, 데모 모드 6, 답 6, M1 실제 모드 4, 감사·비밀 3, 기준 시각 3, M1 화면 2, M2 실제 모드 2, T-02e 1, NFR-01 검색 1.

## 확인한 것

| 기준 | 판정 | 근거 |
|---|---|---|
| M2-K1 설정 파일 없이 `docker compose up -d --build` → api(healthy)·web running, 화면에 입력칸과 "데모 모드"·빠진 설정 이름 둘 | 충족 | 새 clone에서 README 명령 그대로. `docker compose ps` api `running/healthy`, web `running`. 모드 띠 "데모 모드 … 빠진 설정: ANTHROPIC_API_KEY, SEC_USER_AGENT", 입력칸 있음 (`clone-offline-d7760d4.txt`). 같은 Compose에서 `web`을 거친 M1 API `POST /api/analyses` → 200: 처음에는 `compose-demo-a4902cd.txt`(주장 8)에만 있었고, I-05 Claude F-7 뒤 clone 확인 스크립트에 더해 새 clone에서도 200·주장 8 (`clone-offline-45601f7.txt`) |
| M2-K2 데모 채팅: 제안을 골라 칩이 채워지고 출처 달린 답과 생성형 UI 표, 다른 제안으로 이어 묻기, 자유 입력은 안내만 | 충족 | 네트워크를 끊은 Compose에서: q1을 고르자 종목 칩 NVDA·기준 시각 칩 가장 늦은 녹화 시각, 답 주장 8·인용 6·표 값 칸 8, q2 이어 묻기 뒤 메시지 4, 자유 입력은 안내만 나오고 메시지·저장된 답이 늘지 않음. 외부 요청: (a) api·web 컨테이너에서 바깥 TCP 연결 막힘 확인 뒤 진행, 서버 시험 T-09b 통과 (b) 브라우저 요청 14건 모두 localhost (c) 화면 시험의 `web` 연결 감시 기록 0건(T-12c 통과), Compose `web` 환경에 `NEXT_TELEMETRY_DISABLED=1`. 채팅 API를 `NetworkBlocker` 아래에서 두 턴 보내는 서버 시험은 I-05 Claude F-6 뒤 더함(`test_F6_…`) |
| M2-K3 M1 오라클이 그대로 통과, 바뀐 기존 오라클은 `judge.py`의 T-04d 규칙뿐 | 충족 | 전체 시험 통과(위 표). `git diff --diff-filter=M --name-only c6a720e..HEAD -- tests/oracle/` → `tests/oracle/judge.py` 하나. 나머지 8개는 새 파일 |
| M2-K4 한 대화 두 질문: 두 번째 답 생성 호출에 첫 질문·첫 답 주장 글, 화면 메시지 4개 순서, 새로고침 뒤 같음, 이른 기준 시각이면 빠짐, 진행 상태 순서 | 충족 | T-12a 가짜 Claude판 4건, T-12d(서버·화면), T-12e(흐름 순서, 답 전 DOM에 주장 없음) 통과. T-12a 실제판: 실제 Claude의 두 번째 답 생성 요청에 첫 답 주장 글이 모두 들어 있음 |
| M2-K5 | 판정 안 함 | 다음 반복 (D-62) |
| M2-K6 생성형 UI 프로그램 안 수치 리터럴 0개, 표 값 = 계산 기록 표시값, 금지·해석 불가 프로그램은 UI가 빠지고 주장 카드 수 같음, pageerror 0 | 충족 | T-11a(서버·화면), T-11c 5종과 T-11d 3종·닫히지 않은 블록(서버), 수치 리터럴 1종과 T-11d 3종(화면) 통과 (처음에 "T-11c 5종·T-11d 3종(서버·화면)"이라 쓴 것을 I-05 Claude F-7로 고침). I-05 뒤 더한 것: 아주 긴 행 번호와 문장 가운데의 표식 글자(Codex F-1·F-2), UI 블록만 온 응답(Claude F-4). 재녹화 9건 중 6건과 실제 모드 7개 답 중 6개에 표가 붙었고, 검사기가 뺀 표는 0개(나머지는 블록이 없었음) |
| M2-K7 출처 표시를 한 번 누르면 구간·제목·공개 시각(KST)·원문 링크 | 충족 | T-11b·T-04f 화면 시험 통과, Compose에서 원문 패널 "NVDA 10-K (보고 기간 2026-01-25) / 공개 시각 … KST" |
| M2-K8 | 판정 안 함 | 다음 반복 (D-62, D-57) |
| M2-K9 부호·"달러"·"만 달러" 대조, 합본 제출 두 기업 등록·문서 목록·구간 CIK | 충족 | `test_t04d_sign_units.py` 20건, `test_t02e_combined_filing.py` 통과. 구간 ID 변경·T-02e는 재녹화와 같은 커밋 `a4902cd`. I-05 Codex F-3 뒤 두 기업이 합본 문서를 각각 인용한 분석의 저장된 인용이 각 CIK 구간을 가리키고, 한 기업을 재등록해도 다른 기업 쪽 같은 문서가 남는 회귀 시험을 더함. 알려진 한계: 띄어 쓴 `달러`·`천`이 붙은 금액·범위 표기는 판정 밖 (D-76, 다음 반복) |
| M2-K10 NFR-01: 검색 20회 ≤ 3초, 실제 모드 답 5회 ≤ 60초, 그 답들 위반 0, 이어 묻기 실제판, 호출 14회 안 | 충족 | 검색 20회 가장 긴 0.059초. 답 5회 20.9·24.6·18.1·22.8·26.7초. T-04a~d 위반 0건. 호출 14회 |
| M2-K11 화면 시험이 Windows의 Chrome에서 통과, 인용에서 원문까지 클릭 1번 | 충족 | Windows 11, Google Chrome 158.0.8127.109(headless, Playwright 1.66.0). 화면 시험 파일: `tests/oracle/test_chat_screen.py` 9건, `tests/oracle/test_screen.py` 2건(M1). 건너뜀 없이 통과(clone 시험 원문의 `-rs`에 건너뛴 화면 시험 없음) |
| M2-K12 가짜 Key로 `web` 환경·`.next`·브라우저 응답·`compose logs`에서 그 값 0건, 두 이미지에 설정 파일·`private/`·`data/` 없음, `scan-tree`·`gitleaks` 0건 | 충족 | 최신 코드의 새 clone에서 모두 0건 (`compose-fakekey-d7760d4.txt`). ③ 단계(`4905993`)에서 한 번, 생성형 UI·D-51 뒤 코드로 다시 한 번 |
| M2-K13 push 뒤 Agent가 새 폴더에 clone해 README 절차로 K1, 이미지 빌드 뒤 네트워크를 끊고 K2 화면 시나리오 | 충족 | 위 K1·K2 근거. 네트워크 끊기: 이 PC의 네트워크는 건드리지 않고 두 컨테이너를 Docker 내부 전용 네트워크(`--internal`)로만 옮김. api(python)·web(node)에서 1.1.1.1:443 TCP 연결이 막힘을 확인한 뒤 시나리오 진행. 처음 실행(`d7760d4`)에는 K1의 M1 API 스모크가 없었고(I-05 Claude F-7), I-05 처리 뒤 `45601f7`의 새 clone에서 스모크까지 포함해 다시 통과 |
| M2-K14 기준 시각 칩에 형식 오류·미래 시각 → 이유, 요청 0건. 데모의 기준 시각 칩은 녹화 시각 3개, 기본은 가장 늦은 것 | 충족 | IF-01 채팅판·T-09d 채팅판 화면 시험 통과, Compose에서 q1 기본값이 가장 늦은 녹화 시각 |
| M2-K15 채팅 경로에서 거절·시간 초과·형식 오류 → 1회 다시 요청 뒤 실패 안내, 저장 0. 저장된 답에 모델 이름 | 충족 | `test_chat_api.py`의 IF-03 채팅판(실패 4종, 변환 호출 포함)·T-N07 채팅판 통과. 실제 모드 7개 답 모두 `claude-opus-5-5` 저장 |

## 확인하지 않은 것

- **이미지를 처음부터 만드는 시간**: clone 확인 때 이 PC에 받아 둔 베이스 이미지와 빌드 캐시를 썼다(빌드 46초·10초). 새 PC에서 베이스 이미지를 받는 데 걸리는 시간은 재지 않았다. ③ 단계의 첫 빌드는 83초였다.
- **K13의 중계 컨테이너**: 내부 전용 네트워크의 컨테이너에는 공개 포트로 들어갈 수 없어서(1차 실행에서 관찰), 시험용 중계 컨테이너(`node:24-slim`, 바깥 네트워크에도 붙음)가 브라우저 요청을 `web`으로 넘겼다. 제품 컨테이너 api·web은 바깥으로 못 나간다. 중계 컨테이너 자체의 연결은 감시하지 않았다.
- **빈 인용 응답의 원인**: 재녹화 9건 중 2건(q2 06:41, q3 02:54)에서 Claude 응답의 인용 글(`cited_text`)이 빈 문자열로 왔다(16개 중 13개). 같은 구간이 다른 녹화에서는 인용 글을 온전히 받았고, 응답을 옮기는 코드(`app/llm.py`)는 값을 그대로 옮긴다. API 쪽에서 왜 비었는지는 확인하지 못했다. 검사기가 설계대로 13개를 지우고 해당 사실 주장 7개를 "확인 필요"로 내렸다. 녹화 몫(9회)을 다 써서 다시 녹화하지 않았다.
- **T-11e 시험용 녹화의 구간 ID**: `tests/oracle/fixtures/genui_demo/`의 녹화는 M1 녹화에 UI 블록을 붙여 만든 것이라 인용이 M1 형식 구간 ID(`#p=0001045810-…`)를 가리킨다. 구간 ID를 바꾼 뒤(D-51 (3)) 이 인용은 저장된 구간이 아니어서 검사기가 지운다. T-11e가 판정하는 것(표가 그려지고 바깥 요청 0건)에는 영향이 없어 통과한다. 오라클 폴더라 고치지 않았다(`oracle_edit: no`).
- **OpenUI 설치 원격 수집**: D-72 전의 ② `npm install`과 ③ `npm ci`에서 `@openuidev/lang-core`의 설치 통계가 나갔을 가능성이 있다. 확인하지 않았다.
- **답 해석의 정확성**: 자동 판정은 인용 문장이 원문에 있는지, 수치가 계산 기록과 맞는지만 본다. 실제 모드 답이 원문을 바르게 해석했는지 사람이 보지 않았다(NFR-03 사람 표본은 다음 반복, D-49).
- **판정 규칙과 검사기의 독립성**: T-04d 자동 판정은 검사기와 같은 수치 찾기 규칙을 쓴다(M1과 같음, I-03 Claude F-3 (3)).
- 화면은 Windows의 Chrome(headless)에서만 돌렸다. macOS·Linux와 다른 브라우저는 보지 않았다.
- **답 수치 검사의 범위 (D-76)**: 수와 `달러` 사이를 띄어 쓴 금액, `천`·`백`·`십`이 붙은 금액, 한글 바로 뒤의 `-` 부호, 범위 표기(`10-12%`)는 검사기와 판정 규칙이 모두 세지 않거나 다르게 센다(I-05 Claude F-2·F-3, Codex 참고). 지금 녹화 9건과 실제 모드 답 7개에는 이런 표기가 없었다. 사람이 다음 반복으로 미뤘다.
- **증빙 원문의 글자 인코딩**: `E-03/pytest-all*.txt` 3개와 `E-04/pytest-clone-5c3c2a9.txt`, `E-04/pytest-real-chat.txt`에 cp949로 저장된 줄이 섞여 있어 `45601f7`에서 UTF-8로 바꿨다(글자는 같음). 새 원문은 처음부터 UTF-8로 저장했다.
- **실제 모드 답의 표 수**: "실제 모드 7개 답 중 6개에 표"는 UI 표식을 줄 단위로 바꾸기 전 코드(`a4902cd`)로 잰 값이다. 실제 모드 원문 응답은 저장소에 없어 새 규칙(`45601f7`·`1a407a8`)으로 다시 보지 않았다. 같은 지시문으로 녹화한 데모 9건은 새 규칙에서도 같았다 (I-05 2회차 Claude 참고 4).
