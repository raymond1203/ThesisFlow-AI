# ThesisFlow AI

미국 SEC 공시(10-K·10-Q)를 읽고, 채팅창에서 묻는 질문에 **출처가 달린 답**을 쓰고, 재무 수치를 **코드로 계산해** 표로 비교하는 AI 리서치 보조 도구입니다.
API Key가 없어도 저장소에 든 예시(NVDA·AMD)로 바로 체험할 수 있습니다(데모 모드). `docker compose up` 하나로 뜹니다.

![M2 채팅창(데모 모드): 질문에 대한 출처 달린 주장 카드, 계산 기록 값만 채운 생성형 UI 표, 인용을 눌러 연 공시 원문 패널](docs/images/m2-chat.png)

## Why — 왜 만들었나

범용 생성형 AI로 공시 분석을 줄이려 하면 네 가지가 걸립니다 (`docs/00-problem-definition.md`).

| 문제 | 이 도구가 하는 일 |
|---|---|
| 수치를 지어내거나 단위·기간을 섞음 | 수치는 SEC XBRL 값으로 **코드가 계산**하고, 답이 계산 기록에 없는 수치를 쓰면 "(수치 확인 필요)"로 바꿈 |
| 문장이 어디서 왔는지 모름 | 사실 주장마다 **공시 원문 구간 인용**. 인용을 누르면 원문이 열리고 인용한 구간이 형광펜으로 보임(문장 단위 형광펜은 다음 반복). 원문에 없는 인용은 화면에 내기 전에 지움 |
| 분석 기준일 뒤 정보가 섞임 | 모든 검색·계산에 **기준 시각 조건**(SEC 접수 시각 ≤ 기준 시각) |
| AI 결과를 믿어도 되는지 확인하는 비용 | 주장을 사실·해석·가정으로 나누고, 근거 없는 사실 주장은 "확인 필요"로 표시. 검사기가 지운 인용 수와 바꾼 수치 수를 답 위에 보임 |

## What — 무엇을 하나

1. **채팅창** (M2): 입력칸 위의 칩으로 종목과 분석 기준 시각을 정하고 질문합니다. 답을 쓰는 동안 진행 상태(검색 중 → 답 쓰는 중 → 검사 중)가 보이고, 같은 대화에서 이어 물으면 앞 질문과 검사를 마친 앞 답을 맥락으로 씁니다. 대화는 저장되어 페이지를 다시 열어도 그대로 보입니다.
2. **공시 등록**: 처음 보는 티커는 SEC에서 최신 10-K 1건과 10-Q 2건의 원문을 받아 구간으로 나누고, 재무 수치(XBRL)를 저장합니다. 두 회사가 한 문서를 함께 낸 합본 제출도 회사마다 따로 등록됩니다.
3. **기준 시각 검색**: 분석 기준 시각(KST)까지 공개된 공시만 검색합니다.
4. **출처 달린 답**: Claude가 검색된 공시 구간과 계산 표만 근거로 한국어로 답합니다. 답은 `[사실]`·`[해석]`·`[가정]` 주장 카드로 나뉘고, 인용을 누르면 원문 패널이 열립니다.
5. **생성형 UI 표** (M2, OpenUI): 답이 수치를 비교하면 표를 함께 그립니다. 표의 칸에는 수치를 직접 쓰지 못하고 계산 기록 번호만 쓸 수 있으며, 값은 서버가 계산 기록에서 채웁니다. 검사를 통과하지 못한 표는 빼고 주장 카드만 보입니다.
6. **검사기**: 원문에 없는 인용은 지우고, 계산 기록과 맞지 않는 수치(부호, "만"·"달러" 금액 포함)는 "(수치 확인 필요)"로 바꿉니다. 지우고 바꾼 수는 답 위에 보입니다.
7. **두 가지 모드**

| 모드 | 언제 | 동작 |
|---|---|---|
| 데모 모드 | `ANTHROPIC_API_KEY`나 `SEC_USER_AGENT`가 없을 때 | 저장소의 NVDA·AMD 공시 스냅샷(`demo/sec/`)과 미리 녹화한 답(`demo/recordings/`)으로 동작. 네트워크 없이 뜸. 고정 질문 3개 × 기준 시각 3개 |
| 실제 모드 | 두 값이 모두 있을 때 | SEC EDGAR와 Claude API에 실제로 요청. SEC 공시가 있는 모든 종목 |

요구사항 전체와 판정 기준은 `docs/srs.md`, 설계는 `docs/design.md`, 요구 → 구현 → 확인 방법은 `docs/trace.md`에 있습니다.

### 마일스톤

| 마일스톤 | 화면 | 상태 |
|---|---|---|
| M1 최소기능제품 | 입력 폼(종목·기준 시각·질문) → 출처 달린 답 → 수치 비교 표 | 완료. 계획 `docs/milestones/M1-plan.md`, 결과 `docs/milestones/M1-result.md`. 화면은 아래 "M1 화면으로 실행" |
| M2 최종 | **채팅창**에서 대화로 묻고, 답에 **OpenUI 생성형 UI 표**와 주장 카드, `docker compose up` 실행 | 완료 (검토 I-05를 2회차로 닫음). 계획 `docs/milestones/M2-plan.md`, 결과 `docs/milestones/M2-result.md`. 막대 차트·질문에서 종목 찾기·투자 가설 검토·PostgreSQL은 다음 반복 (D-62), 승인 흐름·보고서 출력도 다음 반복 (D-49) |

**실습 과제와의 관계**: 실습 과제 1·2는 과제 취지를 잘못 이해해 이 프로젝트와 다른 주제로 진행했습니다. 담당자와 상의한 뒤 기말 프로젝트는 선행 기획(v0)의 주제인 ThesisFlow로 진행했습니다 (`docs/decisions.md` D-18). **실습 과제 1·2를 이 주제로 다시 한 결과는 [`practice/`](practice/) 폴더에 과제 양식 그대로 있습니다**: 과제 1(조사 보고서·구현 계획, Ledger 실습)은 `practice/assignment-1/`, 과제 2(첫 마일스톤 MVP의 기준과 결과·증빙·Inspection 요약, Inspection 원문)는 `practice/assignment-2/`. 내용은 이 저장소에서 12-12~13에 실제로 한 계획과 M1 구현의 기록을 옮긴 것이고 (D-78), 원천은 위 표의 M1 계획·결과 문서입니다.

## How — 설치와 실행

### 방법 1: Docker Compose (권장)

필요한 것: [Docker Desktop](https://www.docker.com/products/docker-desktop/) (Windows는 WSL2 기반, macOS) 또는 Docker Engine + Compose 플러그인 (Linux). Compose는 2.24 이상(`.env`가 없어도 되는 설정을 씀). 처음 빌드할 때는 베이스 이미지와 패키지를 받으므로 인터넷이 필요합니다.

```sh
git clone https://github.com/raymond1203/ThesisFlow-AI.git
cd ThesisFlow-AI
docker compose up -d --build
```

처음에는 이미지 두 개(`api`: Python, `web`: Next.js)를 만드느라 몇 분 걸립니다. 끝나면 브라우저에서 http://localhost:3000 을 엽니다.
`.env` 파일이 없으면 **데모 모드**로 뜨고, 머리의 모드 띠에 "데모 모드"와 빠진 설정 이름이 보입니다. 입력칸 위의 제안(고정 질문 3개)을 골라 보내면 미리 녹화한 답이 재생되고, 다른 제안을 골라 같은 대화에서 이어 물을 수 있습니다. 이미지를 만든 뒤 데모 모드는 네트워크 없이 동작합니다.

```sh
docker compose ps      # api(healthy)·web 두 컨테이너
docker compose down    # 끄기. 데모 모드는 다시 띄우면 빈 대화로 시작 (실제 모드의 대화·공시 저장까지 지우려면 down -v)
```

### 실제 모드 (Key가 있을 때)

저장소 맨 위에 `.env` 파일을 만들고 두 값을 넣습니다 (`.env`는 `.gitignore`·`.dockerignore`에 있어 커밋되지도, 이미지에 들어가지도 않습니다).

```sh
ANTHROPIC_API_KEY=발급받은_Claude_API_Key
SEC_USER_AGENT=이름 연락처이메일
```

- `SEC_USER_AGENT`에는 SEC 안내대로 이름과 연락처 이메일을 넣습니다. 이메일(`@`)이 없으면 빠진 설정으로 보고 데모 모드로 뜹니다.
- 선택: `THESISFLOW_MODEL` (기본 `claude-opus-5-5`)
- Compose는 이 값을 `api` 컨테이너에만 넘깁니다. 화면을 그리는 `web`에는 넘기지 않습니다.

같은 명령 `docker compose up -d --build`로 띄우면 "실제 모드"로 뜹니다. 종목 칩에 티커를 넣고 질문하면, 처음 보는 티커는 SEC에서 자동으로 등록합니다.
기록은 `api` 컨테이너의 `data/`(볼륨 `thesisflow-data`)에 남습니다: SQLite DB, SEC 요청 기록 `logs/sec-requests.jsonl`, 앱 로그 `logs/app.log`. Key와 `SEC_USER_AGENT` 값은 어느 기록에도 쓰지 않습니다.

### 방법 2: Docker 없이 (uv + Node.js)

필요한 것: [uv](https://docs.astral.sh/uv/) (Python 3.12는 uv가 알아서 받습니다), Node.js 24

```sh
uv sync
uv run python -m app                      # api: http://127.0.0.1:8000 (모드 판정은 위와 같음)
```

다른 터미널에서:

```sh
cd frontend
export OPENUI_TELEMETRY_DISABLED=1 DO_NOT_TRACK=1 NEXT_TELEMETRY_DISABLED=1
npm ci
npm run build
API_ORIGIN=http://127.0.0.1:8000 npm start
```

PowerShell에서는 첫 두 줄 대신 `cd frontend; $env:OPENUI_TELEMETRY_DISABLED=1; $env:DO_NOT_TRACK=1; $env:NEXT_TELEMETRY_DISABLED=1`, 마지막 줄 대신 `$env:API_ORIGIN="http://127.0.0.1:8000"; npm start`를 씁니다. http://127.0.0.1:3000 을 엽니다.
- 세 변수는 OpenUI 패키지(`@openuidev/lang-core`)가 설치하면서, Next.js가 빌드하면서 바깥 서버로 보내는 사용 통계를 끕니다 (D-72, Compose의 `web`과 같은 설정).
- `next dev`(개발 서버)는 쓰지 않습니다. 개발 도구를 CDN에서 받아 데모 모드의 "네트워크 없이" 약속이 깨집니다. `npm run build` 뒤 `npm start`로 띄웁니다.

### M1 화면으로 실행 (입력 폼)

M1의 입력 폼 화면과 API는 M2에서도 그대로 남아 있습니다. 방법 2의 `uv run python -m app`만 띄우고 http://127.0.0.1:8000 을 엽니다. 고정 질문과 기준 시각을 고르고 **근거 찾고 답하기**, 인용을 눌러 원문 확인, **수치 비교**로 계산 표를 봅니다.

![M1 화면(데모 모드): 출처 달린 답의 주장과, 인용을 눌러 연 공시 원문 구간](docs/images/demo.png)

### 시험

```sh
uv sync
uv run pytest -q
```

- `tests/oracle/`: SRS 판정 기준 문장에서 뽑은 시험(기대 결과). 가짜 SEC·가짜 Claude로 돌아 네트워크와 비용이 들지 않습니다.
- 채팅창 화면 시험(`tests/oracle/test_chat_screen.py`)은 Google Chrome과 `frontend/`의 빌드(`npm ci`, `npm run build`)가 있어야 돕니다. 없으면 그 까닭을 적고 건너뜁니다.
- 실제 모드 시험은 `.env`를 넣고 `THESISFLOW_REAL_TESTS=1`을 줄 때만 돕니다 (실제 SEC·Claude 호출). M1 시험 `test_real_mode.py`는 호출 한도 `THESISFLOW_CALL_BUDGET`(기본 10), M2 채팅 시험 `test_real_chat.py`는 14회 안에서 돕니다.
- Compose 확인: `uv run python docs/evidence/E-04/compose_check.py --dir <clone한 폴더>` (데모 모드 확인), `--fake-key`(가짜 Key가 `web`·로그·화면에 새지 않는지 확인)

### 데모 스냅샷 다시 만들기 (개발자용)

```sh
uv run python scripts/build_demo.py sec      # SEC에서 NVDA·AMD 받기 (Claude 호출 없음)
uv run python scripts/build_demo.py plan     # 질문별 기준 시각과 검색 결과 확인 (호출 없음)
uv run python scripts/build_demo.py record   # 답 녹화: Claude 호출 9회 (이미 있는 녹화는 건너뜀)
uv run python scripts/capture_m2.py          # README 화면 캡처 (데모 모드 채팅창이 떠 있을 때)
```

## 구조

```
compose.yaml    api·web 두 컨테이너 (docker/api.Dockerfile, frontend/Dockerfile)
app/            api: 제품 코드 (FastAPI)
  main.py       웹 경로·입력 검사·단계 함수        config.py   모드 판정(.env)
  chat.py       채팅 대화·진행 상태 흐름            genui.py    생성형 UI 블록 검사기
  ingest.py     SEC 수집·데모 스냅샷 읽기           sec.py      SEC 요청(간격·다시 요청·기록)
  text.py       공시 HTML → 구간                    search.py   SQLite FTS5 검색 + 기준 시각 조건
  calc.py       수치 계산·계산 기록                  answer.py   Claude 호출·데모 재생
  claims.py     주장 나누기·검사기(인용·수치)         llm.py      Claude API 연결
  templates/, static/   M1 화면 (규칙: DESIGN.md)
frontend/       web: M2 채팅창 (Next.js, OpenUI 렌더러 lib/genui.tsx)
demo/           데모 스냅샷(SEC 자료)과 녹화한 답
scripts/        데모 스냅샷 만들기, README 화면 캡처
tests/oracle/   판정 기준 시험 (Agent가 고치지 못하는 보호 폴더)
tests/support/  가짜 SEC·Claude·시계 (측정 도구)
tests/regression/  검토(Inspection) 지적을 고칠 때 더한 회귀 시험
docs/           문제 정의, SRS, 설계, 결정, Contract, 증빙, Inspection, 추적표
practice/       실습 과제 1·2를 이 주제로 다시 한 결과 (과제 양식의 문서와 PDF)
```

## 이 저장소의 Agent·Harness 설정

이 프로젝트는 사람이 결정하고 코딩 Agent(Claude Code, 검토는 Codex도. 첫날의 착수 문서와 하네스 초안은 Claude Cowork 대화)가 문서·코드를 쓰는 방식으로 만들었습니다. Agent가 지켜야 할 것을 부탁(지침)과 강제(Hook)로 나눠 저장소에 두었습니다. 설계는 `docs/harness-design.md`.

| 층 | 파일 | 하는 일 |
|---|---|---|
| 운영 지침 | `AGENTS.md` | 모든 코딩 Agent 공용 지침: 절대 규칙(AI 작성자 표기 금지, Key·`.env` 금지, 식별 정보 금지, 단계 전 제품 코드 금지, 승인 없는 push 금지, 오라클 고치기 금지), 일하는 순서, 기록 규칙 |
| Claude Code Hook | `.claude/settings.json` → `.claude/hooks/harness.py` | 세션 시작에 단계·열린 Contract·최근 결정을 넣음 / 사람의 지시를 로컬 `private/prompt-log.md`에 남기고, 지시에 나온 ID(D-07, C-02, FR-03 …)의 기록을 찾아 붙임 / 도구 실행 전에 위험 명령·`.env`·보호 파일·오라클 수정·Key 문자열·식별 단어를 막음 / 제품·시험의 `.py` 파일을 고친 뒤 시험 자동 실행(화면의 `.ts`·`.tsx`는 이때 돌지 않음) / 세션을 끝낼 때 제품·시험 파일이 바뀌었으면 전체 시험을 돌려, 실패하거나 추적표가 그대로면 종료를 막고, 대화 원본을 로컬 `private/transcripts/`에 보관 |
| git hook | `.githooks/` (pre-commit, commit-msg, pre-push) | 커밋 메시지에 추적 ID 필수, AI 작성자 표기 거부, Key·식별 단어 검사, 단계 관문, `private/` 커밋 거부, 보호 파일을 바꾸는 커밋은 메시지에 결정 ID(D-xx) 필요 / push 전 전체 시험 |
| 권한·작성자 표기 | `.claude/settings.json`의 `permissions`(허용 7·거부 8), `attribution`·`includeCoAuthoredBy` | Claude Code가 묻지 않고 쓸 명령과 막을 명령, 커밋·PR에 AI 작성자 줄을 붙이지 않는 설정 (D-21) |
| 단계·보호 설정 | `.claude/harness.json` | 지금 단계(`build`)와 보호 경로. 사람만 바꿈 |
| 스킬 | `.claude/skills/` | contract, spec-oracle, evidence, inspection, trace, submission-report(자체) + test-driven-development, systematic-debugging, verification-before-completion, using-git-worktrees, frontend-design, webapp-testing, claude-api, mcp-builder, diagram-design(외부, 출처·라이선스는 `.claude/skills/THIRD_PARTY.md`). OpenUI 스킬(openui)은 라이선스 파일이 없어 저장소에 넣지 않고 로컬에만 설치해 썼습니다 (같은 파일) |
| 미리보기 | `.claude/launch.json` | Claude Code 데스크톱 앱의 옆 브라우저 창에 개발 서버(`uv run python -m app`)를 띄우는 설정 |
| MCP | 저장소 설정 없음 | 프로젝트 MCP 서버(추적 기록 조회 등, `docs/harness-design.md` 9절)는 계획만 하고 만들지 않았습니다. Agent가 실제로 쓴 MCP는 사용자 계정·앱 쪽 연결이라 저장소에 설정 파일이 없습니다: Claude Code 데스크톱 앱이 붙여 주는 도구(내장 브라우저로 실행 화면 확인, 새 세션 시작으로 I-02~I-04 Claude Inspector), 첫날 Cowork 대화의 사용자 PC PowerShell(사람이 설치한 MCP). Context7(라이브러리 문서)은 12-13에 불렀으나 월 한도 초과로 쓰지 못했습니다(`docs/research.md` R-10). 화면 시험은 MCP가 아니라 Playwright 라이브러리로 합니다(`tests/oracle/test_screen.py`) |
| 로컬 전용 (커밋 안 함) | `.claude/harness.local.json`, `.claude/settings.local.json`, `private/` | 식별 단어 목록은 `harness.local.json`에만 있어(`harness.json`의 `forbidden_words`는 비어 있음), clone한 저장소에서는 식별 단어 검사가 하는 일이 없습니다. `private/`는 사람의 지시 기록·대화 원본·과제 원문 (D-23) |

하네스를 켜려면 clone 뒤 한 번: `git config core.hooksPath .githooks`
하네스 시험: `py -3 -m unittest discover -s .claude/hooks/tests` (macOS/Linux는 `python3`)

### 기록

| 기록 | 위치 |
|---|---|
| 결정(정한 사람: 사람 / Agent / Agent 제안 → 사람 승인) | `docs/decisions.md` |
| 작업 약속(Goal·Done when·Not allowed) | `docs/contracts/` |
| 증빙(요구–시험–결과–커밋) | `docs/evidence/` |
| 독립 검토(Inspection) 원문과 처리 | `docs/inspection/` |
| 사람이 한 일 / Agent 세션 | `docs/worklog.md` / `docs/sessions.md` |
