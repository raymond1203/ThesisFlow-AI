# 설계 문서 (분석 모델 + 설계)

- 버전: v1.0 초안 (2026-12-12, 사람 검토 전)
- 근거: SRS v1.0(`docs/srs.md`), 기획 v0의 분석·설계(유스케이스, 클래스, 보고서 상태 모델, MVC·3계층), 조사 기록 R-02·R-03·R-06
- D-35에 따라 분석 모델(유스케이스·클래스·상태·시퀀스)과 설계(아키텍처·데이터·인터페이스)를 이 한 문서에 둔다. 각 요소에 요구 ID를 붙인다.
- **사람 결정이 필요한 설계 선택은 9절에 Agent 추천과 함께 모았다.** 승인 전까지 그 부분은 확정이 아니다.

---

## 1. 유스케이스 (v0 UC01–UC05를 이번 범위로 고침)

```mermaid
flowchart LR
  A([애널리스트]) --- UC1[UC01 공시 등록]
  A --- UC2[UC02 근거 기반 분석]
  A --- UC3[UC03 수치 비교]
  A --- UC4a[UC04 보고서 작성·검토 요청·출력]
  R([검토자]) --- UC4b[UC04 검토·승인·반려]
  A --- UC5[UC05 사용자 전환]
  R --- UC5
  UC1 --- SEC[(SEC EDGAR)]
  UC2 --- LLM[(Claude API)]
```

| UC | 주 액터 | 요구 | v0와 다른 점 |
|---|---|---|---|
| UC01 공시 등록 | 애널리스트 | FR-02, FR-10, IF-02 | 내부 문서 업로드 없음 (D-33) |
| UC02 근거 기반 분석 | 애널리스트 | FR-03, FR-04, FR-06, IF-03 | — |
| UC03 수치 비교 | 애널리스트 | FR-05, IF-04 | — |
| UC04 검토·승인·출력 | 애널리스트, 검토자 | FR-07, FR-08, IF-05 | 출력은 Markdown·인쇄용 HTML (D-36) |
| UC05 사용자 전환 | 둘 다 | FR-01 | 권한 관리 없음, 사용자 전환만 (D-33) |

## 2. 클래스 모델 (v0 분석 클래스 기준)

v0의 `AnalysisRequest`, `Claim`, `Citation`, `Document`, `CalculationRecord`, `Report`, `Approval`, `User`를 쓴다. `Organization`과 ACL은 뺀다(D-33). 검색 단위인 `Passage`와 수치 원자료 `Fact`를 더한다.

```mermaid
classDiagram
  class User { userId; name; role: 애널리스트|검토자 }
  class Company { cik; ticker; name }
  class Document { accession; cik; form; reportDate; availableAt; sourceUrl; amends; status; failReason }
  class Passage { passageId; accession; section; seq; text }
  class Fact { factId; cik; tag; unit; start; end; val; accn; fy; fp; frame; availableAt }
  class AnalysisRequest { requestId; authorId; ciks; cutoffAt; question; hypothesis; mode; model }
  class Claim { claimId; requestId; seq; kind: 사실|해석|가정; text; status: 근거있음|확인필요 }
  class Citation { citationId; claimId; accession; passageId; citedText }
  class CalculationRecord { calcId; requestId; metric; inputs; formula; unit; result; status: 계산됨|보류; reason }
  class Report { reportId; requestId; authorId; state; currentVersion }
  class ReportVersion { reportId; version; content; createdAt }
  class ReviewEvent { reportId; version; actorId; action; reason; at }
  class ExportEvent { reportId; version; actorId; format; at; ok }
  Company "1" --> "0..*" Document
  Document "1" --> "1..*" Passage
  Company "1" --> "0..*" Fact
  AnalysisRequest "1" --> "0..*" Claim
  AnalysisRequest "1" --> "0..*" CalculationRecord
  Claim "1" --> "0..*" Citation
  Citation "0..*" --> "1" Passage
  AnalysisRequest "1" --> "0..*" Report
  Report "1" --> "1..*" ReportVersion
  Report "1" --> "0..*" ReviewEvent
  Report "1" --> "0..*" ExportEvent
  User "1" --> "0..*" AnalysisRequest
```

불변 규칙 (v0 + SRS)
- 인용은 `availableAt ≤ cutoffAt`인 문서의 구간만 가리킨다 (FR-03, T-03b, T-04c).
- 사실 주장은 인용이 있거나 `확인필요`다 (FR-04, T-04b).
- 계산 기록은 입력의 출처(`accn`, 태그)와 계산식을 가진다 (FR-05, NFR-07).

## 3. 상태 모델: 보고서 (v0 그대로, FR-07·FR-08)

```mermaid
stateDiagram-v2
  [*] --> 초안: 초안 생성
  초안 --> 검토대기: 검토 요청 [형식 검증 통과]
  검토대기 --> 승인완료: 승인 [검토자, 작성자 아님, 미해결 0건]
  검토대기 --> 수정중: 반려 / 사유 기록
  수정중 --> 검토대기: 수정 완료·재요청
  승인완료 --> 출력완료: 출력 성공 [승인 유효]
  승인완료 --> 승인완료: 출력 실패 / 불완전 파일 없음
  승인완료 --> 수정중: 내용 수정 / 승인 해제·버전 증가
  출력완료 --> 수정중: 내용 수정 / 승인 해제·버전 증가
  출력완료 --> 출력완료: 다시 출력
```

모든 전이는 행위자·시각·대상 버전을 `ReviewEvent`/`ExportEvent`에 남긴다. 표에 없는 전이는 거부한다 (T-07d).

## 4. 아키텍처 (v0의 MVC·3계층을 로컬 웹 앱으로)

```mermaid
flowchart TB
  subgraph UI[사용자 인터페이스 계층]
    V[브라우저 화면 View<br/>React]
  end
  subgraph PD[처리 로직 계층]
    C[웹 Controller<br/>FastAPI 라우터]
    S1[공시 수집 IngestService]
    S2[검색 SearchService<br/>기준 시각 필터]
    S3[답 생성 AnswerService<br/>Claude 또는 데모 재생]
    S4[계산 CalcService]
    S5[보고서·승인 ReportService]
    S6[출력 ExportService]
    VF[검증기 Verifier<br/>인용·수치 성질 검사]
  end
  subgraph DM[데이터 관리 계층]
    DB[(SQLite<br/>+ FTS5 검색 색인)]
    FX[(데모 스냅샷<br/>저장소 안 JSON)]
  end
  V <-->|JSON| C
  C --> S1 & S2 & S3 & S4 & S5 & S6
  S3 --> S2
  S3 --> S4
  S3 --> VF
  S1 --> DB
  S2 --> DB
  S4 --> DB
  S5 --> DB
  S6 --> DB
  S1 -.실제 모드.-> SEC[(SEC EDGAR)]
  S3 -.실제 모드.-> CL[(Claude API)]
  S1 -.데모 모드.-> FX
  S3 -.데모 모드.-> FX
```

| 구성요소 | 책임 | 요구 |
|---|---|---|
| View | 종목·기준 시각(KST)·질문·가설 입력, 주장 카드와 인용, 수치 표·차트, 보고서 상태, 사용자 전환, 데모 모드 표시 | IF-01, FR-01, FR-09, FR-11 |
| Controller | 필수값 검사(빠진 항목 이름), KST → UTC 변환, 역할 확인, 오류를 화면 응답으로 | IF-01, FR-01 |
| IngestService | SEC `submissions`·`companyfacts`·원문을 받아 `Document`·`Passage`·`Fact` 저장. 초당 10회 이하, User-Agent는 설정값. 실패는 사유와 함께 `등록 실패` | FR-02, FR-10, IF-02, NFR-05 |
| SearchService | FTS5(BM25)로 구간 검색. 모든 질의에 `availableAt ≤ cutoffAt` 조건을 넣음. 같은 기간 수치는 기준 이전 최신 제출만 | FR-03, NFR-01 |
| AnswerService | 검색한 구간을 Claude의 `search_result` 블록으로 보내 인용을 받음. 답을 주장 단위로 나누고 유형 표시. 데모 모드에서는 저장된 응답을 재생 | FR-04, FR-06, FR-09, IF-03 |
| CalcService | 지표 대응표(태그 목록)로 값을 골라 계산. 같은 단위·기간만, 아니면 보류. `frame` 기준 기업 간 비교 | FR-05, IF-04, NFR-07 |
| Verifier | 답이 화면에 나가기 전 T-04a~d 성질을 검사. 인용 문장이 구간 본문에 없거나 수치가 계산 기록과 다르면 그 주장을 `확인필요`로 | FR-04, NFR-02, NFR-03 |
| ReportService | 3절 상태 모델, 승인 조건 검사, 버전 증가 | FR-07, FR-08, NFR-07 |
| ExportService | 승인본만 Markdown·인쇄용 HTML로. 임시 파일에 쓰고 끝나면 옮겨 불완전 파일 없음 | FR-08, IF-05 |

### 답 생성의 핵심 설계 (FR-04, P1·P2·P3 대응)
1. SearchService가 기준 시각 이전 구간만 골라 상위 k개를 준다.
2. AnswerService는 각 구간을 `search_result` 블록(`source` = 원문 링크, `title` = 문서·섹션, `content` = 구간 본문, `citations.enabled = true`)으로 보낸다 (R-03). 응답의 텍스트 블록에 인용(`cited_text`, `source` 등)이 붙어 온다.
3. 수치는 LLM이 만들지 않게, CalcService가 미리 계산한 결과를 별도 블록으로 주고 "수치는 이 표에서만 쓴다"고 지시한다.
4. 주장 유형은 문장 앞 표시(`[사실]`, `[해석]`, `[가정]`)로 받는다. 인용 기능은 구조화된 출력 형식(`output_config.format`)과 함께 쓸 수 없어서 JSON 대신 이 방식을 쓴다.
5. Verifier가 성질을 검사한 뒤에만 저장·표시한다. 검사 결과는 화면에 그대로 보인다(통과 / 확인 필요).

## 5. 시퀀스

### 5.1 질문 → 출처 달린 답 (UC02, M1)

```mermaid
sequenceDiagram
  actor A as 애널리스트
  participant V as View
  participant C as Controller
  participant S as SearchService
  participant K as CalcService
  participant G as AnswerService
  participant F as Verifier
  participant D as SQLite
  A->>V: 종목, 기준 시각(KST), 질문
  V->>C: POST /api/analyses
  C->>C: 필수값 검사, KST→UTC
  C->>S: 검색(질문, 종목, cutoffAt)
  S->>D: FTS5 질의 + availableAt ≤ cutoffAt
  D-->>S: 구간 k개
  C->>K: 관련 지표 계산(종목, cutoffAt)
  K->>D: Fact 조회(기준 이전 최신 제출)
  K-->>C: 계산 기록(계산됨/보류)
  C->>G: 질문 + 구간 + 계산 기록
  G-->>C: 주장·인용 (실제: Claude / 데모: 저장 응답)
  C->>F: 성질 검사(T-04a~d)
  F-->>C: 통과 또는 확인필요 표시
  C->>D: 요청·주장·인용·계산 기록 저장
  C-->>V: 결과
  V-->>A: 주장 카드, 인용 클릭 → 원문 구간
```

### 5.2 검토 요청 → 승인 → 출력 (UC04, M2)

```mermaid
sequenceDiagram
  actor A as 애널리스트
  actor R as 검토자
  participant C as Controller
  participant P as ReportService
  participant E as ExportService
  A->>C: 검토 요청(보고서 v3)
  C->>P: 형식 검증 → 검토대기
  R->>C: 승인(v3)
  C->>P: 역할=검토자? 작성자 아님? 미해결 0건? 현재 버전=v3?
  P-->>C: 승인완료 + ReviewEvent
  A->>C: 출력(v3)
  C->>E: 승인 유효 재확인 → Markdown·HTML 생성(임시 파일 → 이동)
  E-->>C: 파일 + ExportEvent
```

## 6. 데이터 설계

- 저장소: SQLite 파일 하나(`data/thesisflow.db`, 커밋 안 함). 검색 색인은 SQLite FTS5 가상 테이블.
- 데모 스냅샷: 저장소의 `demo/` 아래 JSON. SEC 응답에서 필요한 부분(제출 목록, 대상 공시의 구간, 지표 값)과, 실제 모드로 한 번 돌려 저장한 Claude 응답. SEC 자료는 미국 정부 공개 자료다.
- 시각: 저장은 모두 UTC ISO 8601, 화면은 KST. 수치의 `availableAt`은 `accn`으로 찾은 제출의 `acceptanceDateTime`, 못 찾으면 `filed` 날짜의 미국 동부 23:59:59 (R-06).
- 테이블: `users`, `companies`, `documents`, `passages`(+`passages_fts`), `facts`, `analysis_requests`, `claims`, `citations`, `calc_records`, `reports`, `report_versions`, `review_events`, `export_events`, `job_failures`.

## 7. 인터페이스

### 7.1 화면 ↔ 서버 (REST, JSON)
| 메서드·경로 | 하는 일 | 요구 |
|---|---|---|
| `GET /api/status` | 동작 방식(데모/실제), 현재 사용자 | FR-09, FR-01 |
| `GET /api/users`, `POST /api/session/user` | 사용자 목록, 현재 사용자 바꾸기 | FR-01 |
| `POST /api/companies` | 티커 등록(공시 가져오기) | FR-02, FR-10 |
| `GET /api/companies/{cik}/documents` | 공시 목록과 상태(등록 실패 사유 포함) | FR-02 |
| `POST /api/analyses` | 질문·가설 → 주장·인용·계산 기록 | FR-03~FR-06 |
| `GET /api/passages/{id}` | 원문 구간, 문서 제목·공개 시각·링크 | FR-04 |
| `POST /api/comparisons` | 지표 비교 → 계산 기록 | FR-05 |
| `POST /api/reports`, `PATCH /api/reports/{id}` | 보고서 작성·수정(새 버전, 승인 해제) | FR-07, FR-08 |
| `POST /api/reports/{id}/review-request`, `/approve`, `/reject` | 상태 전이 | FR-07 |
| `POST /api/reports/{id}/export` | 승인본 출력 | FR-08, IF-05 |

### 7.2 외부
| 대상 | 내용 | 요구 |
|---|---|---|
| SEC EDGAR | `https://data.sec.gov/submissions/CIK##########.json`, `/api/xbrl/companyfacts/CIK##########.json`, 원문 문서. 티커 → CIK는 SEC 티커 목록. User-Agent는 `.env`의 설정값, 초당 10회 이하 | IF-02 |
| Claude API | Python SDK `anthropic`. 사용자 메시지에 `search_result` 블록들과 질문. 응답 텍스트 블록의 인용을 읽음. 시간 초과·형식 오류는 1회 재시도 후 실패 처리. Key는 `.env`의 `ANTHROPIC_API_KEY` | IF-03, NFR-09 |
| 설정 (`.env`, 커밋 안 함) | `ANTHROPIC_API_KEY`(없으면 데모), `SEC_USER_AGENT`, `THESISFLOW_MODEL` | NFR-09 |

## 8. 시험 설계

- 오라클은 SRS의 T-xx를 그대로 `tests/oracle/`에 둔다(파일 머리에 요구 ID와 기준 출처). Hook이 보호하므로 구현에 맞춰 고칠 수 없다.
- 결정론적 부분(FR-02·03·05·07·08, Verifier)은 단위·통합 시험. 생성 부분(FR-04·06)은 데모 스냅샷과 실제 모드 표본에 성질 오라클.
- 화면 시험은 Playwright(`webapp-testing` 스킬)로 Windows Chrome에서. README 화면 캡처도 같은 도구로.
- M1 끝과 M2 끝에 `docs/evidence/`에 증빙, `docs/inspection/`에 Inspection 원문.

## 9. 사람 결정이 필요한 설계 선택 (Agent 추천)

| ID | 질문 | Agent 추천 | 까닭 |
|---|---|---|---|
| H-02 | Inspector 구성 | Claude Code **새 세션**(앱에서 별도 세션, 별도 worktree, 읽기만) 1명 + Codex 1명(로그인돼 있으면), 최대 3회차. C-01 기준선 검토와 M1·M2 끝 | 강의의 "새 세션·worktree·회차 제한". Codex는 이 PC에 설치돼 있음(`~/.local/bin/codex.cmd`), 로그인 여부는 미확인 |
| H-03 | Ledger 도구 | 쓰지 않음. 마크다운 기록(decisions·contracts·evidence·sessions·worklog)으로 대신 | 기존 안 그대로 |
| H-04 | 주석 정책 | 채택: 코드 주석 없음, 이름과 구조로 드러냄. 공개 함수 docstring에 요구 ID만 허용 | 기존 안 그대로 |
| H-05 | 강제 규칙 변경 | 지금은 바꾸지 않음. 알려진 한계(F-E1 Bash 경로, F-E2 읽기 전용 git config 거절, `git commit`과 같은 줄의 `-n` 오탐)는 하네스 설계 문서에 적어 둠 | 남은 시간. 하네스 변경 절차(D-27 뒤 미정)를 새로 정해야 함 |
| H-06 | 화면 디자인 기준(DESIGN.md) | 자체 `DESIGN.md` 작성: 밝은 바탕, 정보 밀도 높은 금융 리서치 화면, 한국어 글꼴, 출처 표시를 가장 눈에 띄게. 특정 회사 브랜드는 따라 하지 않음 | 공개 저장소, 저작권 |
| H-07 | 생성형 UI 방식 | **자체 방식**: Claude가 화면 구성(어느 계산 기록을 표·차트로, 어느 주장을 카드로)을 도구 호출의 JSON으로 고르고, 값은 코드가 계산 기록에서 채움. OpenUI는 쓰지 않음(로컬 스킬은 참고만) | 수치를 LLM이 만들지 않는다는 FR-04·G4를 화면에서도 지킬 수 있고, 시험하기 쉬움 |
| H-11 | 기술 스택 | 백엔드 Python 3.12+(uv), FastAPI, SQLite+FTS5, httpx, BeautifulSoup, `anthropic` SDK, pytest. 화면 React+TypeScript+Vite. 실행은 `uv run`이 빌드된 화면까지 함께 띄움 | 검사 Hook·시험이 Python. SQLite는 설치가 필요 없음. React는 FR-11 구성요소에 맞음 |
| H-12 | Claude 모델 | 기본 `claude-opus-5-5`(설정 `THESISFLOW_MODEL`로 변경 가능). 거절 응답에 대비한 서버 측 대체 모델 설정을 켬 | 현행 기본 모델. 더 싼 모델(Sonnet 5.5 등)로 바꿀지는 비용 부담자(사람)가 정함 (C5) |
| H-13 | 데모 스냅샷 만들기 | 실제 모드로 한 번 돌려 SEC 자료와 Claude 응답을 저장해 만든다. 이때 사람의 API Key가 한 번 필요 | 데모 답을 손으로 지어내지 않기 위함 |

## 변경 이력
- 2026-12-12: v1.0 초안 (C-01, D-35)
