# ThesisFlow AI

미국 SEC 공시(10-K·10-Q)를 읽고, 질문에 **출처가 달린 답**을 쓰고, 재무 수치를 **코드로 계산해** 비교하는 AI 리서치 보조 도구입니다.
API Key가 없어도 저장소에 든 예시(NVDA·AMD)로 바로 체험할 수 있습니다(데모 모드).

![데모 모드 실행 화면: 출처 달린 답의 주장과, 인용을 눌러 연 공시 원문 구간](docs/images/demo.png)

## Why — 왜 만들었나

범용 생성형 AI로 공시 분석을 줄이려 하면 네 가지가 걸립니다 (`docs/00-problem-definition.md`).

| 문제 | 이 도구가 하는 일 |
|---|---|
| 수치를 지어내거나 단위·기간을 섞음 | 수치는 SEC XBRL 값으로 **코드가 계산**하고, 답이 계산 기록에 없는 수치를 쓰면 "(수치 확인 필요)"로 바꿈 |
| 문장이 어디서 왔는지 모름 | 사실 주장마다 **공시 원문 구간 인용**. 인용을 누르면 원문이 열리고 인용 문장이 형광펜으로 보임. 원문에 없는 인용은 화면에 내기 전에 지움 |
| 분석 기준일 뒤 정보가 섞임 | 모든 검색·계산에 **기준 시각 조건**(SEC 접수 시각 ≤ 기준 시각) |
| AI 결과를 믿어도 되는지 확인하는 비용 | 주장을 사실·해석·가정으로 나누고, 근거 없는 사실 주장은 "확인 필요"로 표시. 검사기가 지운 인용 수와 바꾼 수치 수를 답 위에 보임 |

## What — 무엇을 하나 (M1)

1. **공시 등록**: 티커를 넣으면 SEC에서 최신 10-K 1건과 10-Q 2건의 원문을 받아 구간으로 나누고, 재무 수치(XBRL)를 저장합니다.
2. **기준 시각 검색**: 분석 기준 시각(KST)을 정하면 그때까지 공개된 공시만 검색합니다.
3. **출처 달린 답**: Claude가 검색된 공시 구간과 계산 표만 근거로 한국어로 답합니다. 답은 `[사실]`·`[해석]`·`[가정]` 주장으로 나뉩니다.
4. **수치 비교**: 매출·영업이익·순이익·설비투자의 3년 추이와 성장률, 이익률, 분기 비교, 기업 간 비교를 계산식·출처(XBRL 태그와 공시 번호)와 함께 보입니다.
5. **두 가지 모드**

| 모드 | 언제 | 동작 |
|---|---|---|
| 데모 모드 | `ANTHROPIC_API_KEY`나 `SEC_USER_AGENT`가 없을 때 | 저장소의 NVDA·AMD 공시 스냅샷(`demo/sec/`)과 미리 녹화한 답(`demo/recordings/`)으로 동작. 네트워크 없이 뜸. 고정 질문 3개 × 기준 시각 3개 |
| 실제 모드 | 두 값이 모두 있을 때 | SEC EDGAR와 Claude API에 실제로 요청. SEC 공시가 있는 모든 종목 |

요구사항 전체와 판정 기준은 `docs/srs.md`, 설계는 `docs/design.md`, 요구 → 구현 → 확인 방법은 `docs/trace.md`에 있습니다.

### 마일스톤

| 마일스톤 | 화면 | 상태 |
|---|---|---|
| M1 최소기능제품 | 입력 폼(종목·기준 시각·질문) → 출처 달린 답 → 수치 비교 표 | 이 README의 화면. 계획 `docs/milestones/M1-plan.md` |
| M2 최종 | Claude 같은 **채팅창**에서 대화로 묻고, 답을 **OpenUI 생성형 UI**(표·차트·카드)로 보이고, 투자 가설을 검토 | 진행 중 (D-46~D-49). 승인 흐름·보고서 출력은 다음 반복 |

## How — 설치와 실행

### 필요한 것

- [uv](https://docs.astral.sh/uv/) (Python 패키지 관리자). Python 3.12는 uv가 알아서 받습니다.
- 화면 시험을 돌리려면 Google Chrome (없으면 그 시험만 건너뜀)

### 데모 모드로 실행 (Key 없이)

```sh
git clone https://github.com/raymond1203/ThesisFlow-AI.git
cd ThesisFlow-AI
uv sync
uv run python -m app
```

브라우저에서 http://127.0.0.1:8000 을 엽니다. 머리 띠에 "데모 모드"와 빠진 설정 이름이 보입니다.
고정 질문과 기준 시각을 고르고 **근거 찾고 답하기**, 인용을 눌러 원문 확인, **수치 비교**로 계산 표를 봅니다.

### 실제 모드로 실행

저장소 맨 위에 `.env` 파일을 만들고 두 값을 넣습니다 (`.env`는 `.gitignore`에 있어 커밋되지 않습니다).

```sh
ANTHROPIC_API_KEY=발급받은_Claude_API_Key
SEC_USER_AGENT=이름 연락처이메일
```

- `SEC_USER_AGENT`에는 SEC 안내대로 이름과 연락처 이메일을 넣습니다. 이메일(`@`)이 없으면 빠진 설정으로 보고 데모 모드로 뜹니다.
- 선택: `THESISFLOW_MODEL` (기본 `claude-opus-5-5`)

같은 명령 `uv run python -m app`으로 띄우면 "실제 모드"로 뜹니다. 처음 보는 티커는 질문할 때 SEC에서 자동으로 등록합니다.
기록은 `data/`(커밋 안 함)에 남습니다: SQLite DB, SEC 요청 기록 `data/logs/sec-requests.jsonl`, 앱 로그 `data/logs/app.log`. Key와 `SEC_USER_AGENT` 값은 어느 기록에도 쓰지 않습니다.

### 시험

```sh
uv run pytest -q
```

- `tests/oracle/`: SRS 판정 기준 문장에서 뽑은 시험(기대 결과). 가짜 SEC·가짜 Claude로 돌아 네트워크와 비용이 들지 않습니다.
- 실제 모드 시험은 `THESISFLOW_REAL_TESTS=1`을 줄 때만 돕니다 (실제 SEC·Claude 호출, 호출 횟수 한도 `THESISFLOW_CALL_BUDGET`, 기본 10).

### 데모 스냅샷 다시 만들기 (개발자용)

```sh
uv run python scripts/build_demo.py sec      # SEC에서 NVDA·AMD 받기 (Claude 호출 없음)
uv run python scripts/build_demo.py plan     # 질문별 기준 시각과 검색 결과 확인 (호출 없음)
uv run python scripts/build_demo.py record   # 답 녹화: Claude 호출 9회
```

## 구조

```
app/            제품 코드 (FastAPI)
  main.py       웹 경로·입력 검사·분석 흐름        config.py   모드 판정(.env)
  ingest.py     SEC 수집·데모 스냅샷 읽기           sec.py      SEC 요청(간격·다시 요청·기록)
  text.py       공시 HTML → 구간                    search.py   SQLite FTS5 검색 + 기준 시각 조건
  calc.py       수치 계산·계산 기록                  answer.py   Claude 호출·데모 재생
  claims.py     주장 나누기·검사기(인용·수치)         llm.py      Claude API 연결
  templates/, static/   화면 (규칙: DESIGN.md)
demo/           데모 스냅샷(SEC 자료)과 녹화한 답
scripts/        데모 스냅샷 만들기
tests/oracle/   판정 기준 시험 (Agent가 고치지 못하는 보호 폴더)
tests/support/  가짜 SEC·Claude·시계 (측정 도구)
docs/           문제 정의, SRS, 설계, 결정, Contract, 증빙, Inspection, 추적표
```

## 이 저장소의 Agent·Harness 설정

이 프로젝트는 사람이 결정하고 코딩 Agent(Claude Code, 검토는 Codex도)가 문서·코드를 쓰는 방식으로 만들었습니다. Agent가 지켜야 할 것을 부탁(지침)과 강제(Hook)로 나눠 저장소에 두었습니다. 설계는 `docs/harness-design.md`.

| 층 | 파일 | 하는 일 |
|---|---|---|
| 운영 지침 | `AGENTS.md` | 모든 코딩 Agent 공용 지침: 절대 규칙(AI 작성자 표기 금지, Key·`.env` 금지, 식별 정보 금지, 단계 전 제품 코드 금지, 승인 없는 push 금지, 오라클 고치기 금지), 일하는 순서, 기록 규칙 |
| Claude Code Hook | `.claude/settings.json` → `.claude/hooks/harness.py` | 세션 시작에 단계·열린 Contract·최근 결정을 넣음 / 도구 실행 전에 위험 명령·`.env`·보호 파일·오라클 수정·Key 문자열을 막음 / 코드 수정 뒤 시험 자동 실행 / 시험이 실패하거나 추적표가 그대로면 세션 종료를 막음 |
| git hook | `.githooks/` (pre-commit, commit-msg, pre-push) | 커밋 메시지에 추적 ID 필수, AI 작성자 표기 거부, Key·식별 단어 검사, 단계 관문 |
| 단계·보호 설정 | `.claude/harness.json` | 지금 단계(`build`)와 보호 경로. 사람만 바꿈 |
| 스킬 | `.claude/skills/` | contract, spec-oracle, evidence, inspection, trace, submission-report(자체) + test-driven-development, systematic-debugging, verification-before-completion, using-git-worktrees, frontend-design, webapp-testing, claude-api, mcp-builder, diagram-design(외부, 출처·라이선스는 `.claude/skills/THIRD_PARTY.md`) |
| 미리보기 | `.claude/launch.json` | Claude Code 데스크톱 앱의 옆 브라우저 창에 개발 서버(`uv run python -m app`)를 띄우는 설정 |
| MCP | (계획) | 추적 기록 조회용 프로젝트 MCP는 `docs/harness-design.md` 9절의 계획 단계이며 아직 저장소에 없습니다 |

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
