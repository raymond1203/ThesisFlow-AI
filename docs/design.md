# 설계 문서 (분석 모델 + 설계)

- 버전: v1.0 (2026-12-12). 9절의 설계 선택은 사람이 추천안대로 승인(D-37). 기준선 확정은 C-01 Inspection 뒤
- 근거: SRS v1.0(`docs/srs.md`), 기획 v0의 분석·설계(유스케이스, 클래스, 보고서 상태 모델, MVC·3계층), 조사 기록 R-02·R-03·R-06~R-08
- D-35에 따라 분석 모델(유스케이스·클래스·상태·시퀀스)과 설계(아키텍처·데이터·인터페이스)를 이 한 문서에 둔다. 각 요소에 요구 ID를 붙인다.
- 사람 결정이 필요한 설계 선택은 9절에 Agent 추천과 함께 모았고, 모두 추천대로 정해졌다(D-37).
- M1 타당성 평가(`docs/milestones/M1-feasibility.md`)의 지적을 반영했다: SEC 접근 조건(R-07), 정정본 연결, 구간 분할, 한국어 질문과 영어 공시의 검색(H-14), 범위 축소안(H-15), 화면 기술(H-11 수정).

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
  Document "1" --> "0..*" Passage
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

클래스와 요구의 대응 (I-02 F-1)
| 클래스 | 요구 | 마일스톤 |
|---|---|---|
| `User` | FR-01 | M2 (M1은 사용자 1명 고정) |
| `Company` | FR-02, FR-10, IF-02 | M1 |
| `Document` | FR-02, FR-03, IF-02 (`amends`는 T-02c, 다음 반복 D-49) | M1 |
| `Passage` | FR-02, FR-03, FR-04 | M1 |
| `Fact` | FR-03, FR-05, IF-04 | M1 |
| `AnalysisRequest` | FR-03, FR-04, FR-06, NFR-07, IF-03 | M1 (가설 `hypothesis`는 FR-06, M2) |
| `Claim` | FR-04, FR-06, NFR-03 | M1 |
| `Citation` | FR-04, NFR-03 | M1 |
| `CalculationRecord` | FR-05, IF-04, NFR-07 | M1 |
| `Report`, `ReportVersion` | FR-07, FR-08, NFR-07 | M2 |
| `ReviewEvent` | FR-01, FR-07, NFR-07 | M2 |
| `ExportEvent` | FR-08, IF-05, NFR-07 | M2 |

관계 `Company → Document → Passage`, `Company → Fact`는 FR-02·FR-03, `AnalysisRequest → Claim → Citation → Passage`는 FR-04, `AnalysisRequest → CalculationRecord`는 FR-05, `Report → ReportVersion·ReviewEvent·ExportEvent`는 FR-07·FR-08을 받친다. `Document`의 `Passage`가 0개면 그 문서는 `등록 실패`(FR-02 조건 (2))다 (I-02 F-10).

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
    V[브라우저 화면 View<br/>H-11]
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
| View | 종목·기준 시각(KST)·질문·가설 입력, 주장 카드와 인용, 수치 표·차트, 보고서 상태, 사용자 전환, 데모 모드와 빠진 설정 이름 표시 | IF-01, FR-01, FR-09, FR-11 |
| Controller | 필수값 검사(빠진 항목 이름), 기준 시각 형식·미래 시각 검사, KST → UTC 변환, 데모 모드의 종목(NVDA·AMD)과 기준 시각(녹화한 3개) 제한, 역할 확인, 오류를 화면 응답으로 (I-02 F-1, F-14) | IF-01, FR-01, FR-09 |
| IngestService | SEC `submissions`·`companyfacts`·원문을 받아 `Document`·`Passage`·`Fact` 저장. 초당 10회 이하. User-Agent는 사람이 넣은 `SEC_USER_AGENT`(연락처 포함)만 쓰고, 없으면 수집하지 않음(R-07). 원문은 태그를 지운 본문을 문단·길이(약 1,500자)로 잘라 구간을 만들고, "Item N" 제목을 찾으면 섹션 이름으로 붙임. 정정본은 같은 기업·같은 양식·같은 `reportDate`의 먼저 접수된 원본에 연결(R-07). 실패는 Q-15의 사유와 함께 `등록 실패`. SEC 요청이 403·429·5xx·시간 초과(30초)면 1·2·4초 뒤 최대 3번 다시 요청하고, 티커 목록·`submissions`·`companyfacts`가 끝내 실패하면 `SEC 접근 실패`(사유 포함, "찾을 수 없음"과 구분). 모든 요청을 SEC 요청 기록(6절)에 남김 (I-02 F-6) | FR-02, FR-10, IF-02, NFR-05 |
| SearchService | FTS5(BM25)로 구간 검색. 모든 질의에 `availableAt ≤ cutoffAt` 조건을 넣음. 같은 기간 수치는 기준 이전 최신 제출만 | FR-03, NFR-01 |
| AnswerService | 검색 구간이 0개면 Controller가 AnswerService를 부르지 않고 "근거를 찾지 못함"과 검색 범위를 돌려줌 (5.1, I-02 F-8). 실제 모드에서는 검색 전에 질문을 영어 검색어로 바꾸는 짧은 Claude 호출을 함(데모는 고정 질문 파일의 검색어, H-14). 구간이 있으면 Claude의 `search_result` 블록으로 보내 인용을 받음. 답을 주장 단위로 나누고 유형 표시. 거절·시간 초과·형식 오류는 변환 호출과 답 생성 호출 모두 1회 다시 요청한 뒤 실패(IF-03, D-40). 변환이 끝내 실패하면 검색과 답 생성 호출을 하지 않음 (D-41). 데모 모드에서는 (질문, 기준 시각)이 같은 녹화 응답만 재생 | FR-04, FR-06, FR-09, IF-03 |
| CalcService | 지표 대응표(태그 목록)로 값을 골라 계산. 같은 단위·기간만, 아니면 보류. `frame` 기준 기업 간 비교 | FR-05, IF-04, NFR-07 |
| Verifier | 답이 화면에 나가기 전 T-04a~d 성질을 검사하고 고침: 구간 본문에 그대로 없거나(Q-16 정규화) 기준 시각 뒤 문서를 가리키는 인용은 지우고, 인용이 남지 않은 사실 주장은 `확인필요`. 그 요청의 계산 기록·입력값과 맞지 않는 수치는 `(수치 확인 필요)`로 바꾸고 그 주장은 `확인필요`. 유형 표시가 없는 주장(첫 표시 앞의 글, SRS 1.4)은 `사실`·`확인필요`. 지우거나 바꾼 것은 화면에 알림 (I-02 F-2) | FR-04, NFR-02, NFR-03 |
| ReportService | 3절 상태 모델, 승인 조건 검사, 버전 증가 | FR-07, FR-08, NFR-07 |
| ExportService | 승인본만 Markdown·인쇄용 HTML로. 임시 파일에 쓰고 끝나면 옮겨 불완전 파일 없음 | FR-08, IF-05 |

### 답 생성의 핵심 설계 (FR-04, P1·P2·P3 대응)
0. 질문은 한국어, 공시는 영어라 어휘 검색이 맞지 않는다(타당성 평가 3절). 실제 모드는 질문을 영어 검색어로 바꾸는 짧은 Claude 호출을 먼저 하고, 데모 모드의 고정 질문은 영어 검색어를 고정 질문 파일에 함께 적어 둔다(녹화 때도 변환 호출을 하지 않음. D-39의 녹화 호출 9회 한도에 맞춘 Agent의 선택) (H-14).
1. SearchService가 기준 시각 이전 구간만 골라 상위 k개를 준다.
2. AnswerService는 각 구간을 `search_result` 블록(`source` = 원문 링크 + `#p=<passageId>`로 구간마다 다르게, `title` = 문서·섹션, `content` = 구간 본문, `citations.enabled = true`)으로 보낸다 (R-03). 응답의 텍스트 블록에 인용(`cited_text`, `source`)이 붙어 온다. 인용 안에서 구간 위치를 알려 주는 필드는 확인되지 않았으므로(R-08) `source`의 `passageId`로 구간을 찾는다 (I-02 F-4).
3. 수치는 LLM이 만들지 않게, CalcService가 미리 계산한 결과를 별도 블록으로 주고 "수치는 이 표에서만 쓴다"고 지시한다.
4. 주장 유형은 각 주장 앞의 유형 표시(`[사실]`, `[해석]`, `[가정]`)로 받는다. 인용 기능은 구조화된 출력 형식(`output_config.format`)과 함께 쓸 수 없어서 JSON 대신 이 방식을 쓴다. 응답의 텍스트 블록들을 차례로 이어 붙인 뒤 유형 표시 위치에서 주장으로 나누고(첫 표시 앞의 글은 유형 표시가 없는 주장이고 공백뿐이면 주장이 아님, SRS 1.4, D-40·D-41), 인용이 붙은 블록은 그 블록의 첫 글자가 속한 주장에 붙인다(블록이 여러 주장에 걸쳐도 첫 주장에만). 그래서 인용을 받지 못한 사실 주장은 5에서 `확인필요`가 된다 (I-02 F-4).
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
  C->>C: 필수값·기준 시각 검사, KST→UTC
  alt 실제 모드
    C->>G: 영어 검색어 변환(질문)
    G-->>C: 검색어 (Claude, 강도 low)
  else 데모 모드
    C->>C: 고정 질문 파일의 검색어
  end
  C->>S: 검색(검색어, 종목, cutoffAt)
  S->>D: FTS5 질의 + availableAt ≤ cutoffAt
  D-->>S: 구간 k개
  alt 구간 0개
    C-->>V: 근거를 찾지 못함 + 검색 범위(문서 수, 기준 시각)
  else 구간 1개 이상
    C->>K: 관련 지표 계산(종목, cutoffAt)
    K->>D: Fact 조회(기준 이전 최신 제출)
    K-->>C: 계산 기록(계산됨/보류)
    C->>G: 질문 + 구간 + 계산 기록
    G-->>C: 주장·인용 (실제: Claude / 데모: 같은 질문·기준 시각의 녹화)
    C->>F: 성질 검사(T-04a~d), 인용·수치 고침
    F-->>C: 통과 또는 확인필요 표시
    C->>D: 요청·주장·인용·계산 기록·모델 이름 저장
    C-->>V: 결과
  end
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
- 데모 스냅샷: 저장소의 `demo/` 아래 JSON. SEC 응답에서 필요한 부분(제출 목록, 대상 공시의 구간, 지표 값), 고정 질문 3개(한국어 질문, 영어 검색어, 데모 기준 시각 3개), 실제 모드로 돌려 녹화한 Claude 응답 9개(질문 × 기준 시각, 녹화 기준 시각·모델 이름 포함). 재생은 (질문, 기준 시각)이 같은 녹화만 쓴다 (I-02 F-1). SEC 자료는 미국 정부 공개 자료다.
- 실행 기록(커밋 안 함): SEC 요청 기록 `data/logs/sec-requests.jsonl`(시각, 요청 경로, HTTP 상태, 다시 요청한 차례. IF-02의 요청 간격 판정에 씀), 앱 로그 `data/logs/app.log`(NFR-09의 Key 문자열 검사 대상). Key 값과 `SEC_USER_AGENT` 값은 어느 기록에도 쓰지 않는다 (I-02 F-10)
- 시각: 저장은 모두 UTC ISO 8601, 화면은 KST. 수치의 `availableAt`은 SRS 1.4 정의대로 `accn`으로 찾은 제출의 `acceptanceDateTime`이다. 제출 목록(`filings.recent`와 `filings.files`)에서 그 `accn`을 찾지 못한 값은 저장하지만 검색·계산에 쓰지 않고, 계산은 FR-05의 "값 없음" 보류(사유: 접수 시각 미확인)가 된다. (R-06의 `filed` 날짜 대체안은 쓰지 않음, I-02 F-2)
- 테이블과 요구 (I-02 F-1)

| 테이블 | 담는 것 | 요구 |
|---|---|---|
| `users` | 사용자와 역할 | FR-01 |
| `companies` | CIK, 티커, 이름 | FR-02, FR-10 |
| `documents` | 공시 메타데이터 8항목, 상태, 실패 사유 | FR-02, FR-03, IF-02 |
| `passages`, `passages_fts` | 본문 구간과 FTS5 검색 색인 | FR-02, FR-03, FR-04 |
| `facts` | XBRL 값, `accn`, 기간, `frame`, `availableAt` | FR-03, FR-05, IF-04 |
| `analysis_requests` | 질문, 기준 시각, 종목, 동작 방식, 모델 이름 | FR-03, FR-04, NFR-07, IF-03 |
| `claims`, `citations` | 주장·유형·상태, 인용 문서·구간·인용 문장 | FR-04, NFR-03 |
| `calc_records` | 입력값·출처·계산식·단위·결과·보류 사유 | FR-05, IF-04, NFR-07 |
| `reports`, `report_versions` | 보고서 상태와 버전별 내용 | FR-07, FR-08 (M2) |
| `review_events`, `export_events` | 검토·승인·반려·출력 이력 | FR-01, FR-07, FR-08, NFR-07 (M2) |
| `job_failures` | 가져오기·LLM 호출·출력 실패 기록 | FR-02, IF-03, NFR-05 |

## 7. 인터페이스

### 7.1 화면 ↔ 서버 (REST, JSON)
| 메서드·경로 | 하는 일 | 요구 |
|---|---|---|
| `GET /api/status` | 동작 방식(데모/실제), 데모 모드면 빠진 설정 이름, 현재 사용자 | FR-09, FR-01 |
| `GET /api/demo/questions` | 데모 고정 질문과 질문마다 고를 수 있는 기준 시각 3개 | FR-09 |
| `GET /api/users`, `POST /api/session/user` | 사용자 목록, 현재 사용자 바꾸기 | FR-01 |
| `POST /api/companies` | 티커 등록(공시 가져오기) | FR-02, FR-10 |
| `GET /api/companies/{cik}/documents` | 공시 목록과 상태(등록 실패 사유 포함) | FR-02 |
| `POST /api/analyses` | 질문·가설 → 주장·인용·계산 기록 | FR-03~FR-06 |
| `GET /api/passages/{id}` | 원문 구간, 문서 제목·공개 시각·링크 | FR-04 |
| `GET /api/companies` | 등록된 기업 목록 | FR-02, FR-10 |
| `GET /api/search?q=&tickers=&cutoff=` | 기준 시각 이전 구간 검색(영어 검색어), 검색한 문서 수 | FR-03, NFR-01 |
| `GET /api/analyses`, `GET /api/analyses/{id}` | 저장된 분석(답·모델 이름) 목록과 한 건. 실패한 분석은 저장하지 않음 | FR-04, NFR-07, IF-03 |
| `GET /api/calcs/{id}` | 저장된 계산 기록 한 건 | FR-05, NFR-07 |
| `POST /api/comparisons` | 지표 비교 → 계산 기록 | FR-05 |
| `POST /api/reports`, `PATCH /api/reports/{id}` | 보고서 작성·수정(새 버전, 승인 해제) | FR-07, FR-08 |
| `POST /api/reports/{id}/review-request`, `/approve`, `/reject` | 상태 전이 | FR-07 |
| `POST /api/reports/{id}/export` | 승인본 출력 | FR-08, IF-05 |

### 7.2 외부
| 대상 | 내용 | 요구 |
|---|---|---|
| SEC EDGAR | `https://data.sec.gov/submissions/CIK##########.json`, `/api/xbrl/companyfacts/CIK##########.json`, 원문 `https://www.sec.gov/Archives/edgar/data/{cik}/{accession}/{primaryDocument}`. 티커 → CIK는 `https://www.sec.gov/files/company_tickers.json`. `www.sec.gov`는 연락처 없는 User-Agent로 보낸 요청에 403을 줬으므로(R-07, 원인은 확인 안 함) `.env`의 `SEC_USER_AGENT`를 씀. 초당 10회 이하. 실패 때 다시 요청하는 규칙은 4절 IngestService | IF-02 |
| Claude API | Python SDK `anthropic`. 사용자 메시지에 `search_result` 블록들과 질문. 응답 텍스트 블록의 `citations`(`search_result_location`: `cited_text`, `source`)를 읽음(R-08). 거절(`stop_reason: refusal`)·시간 초과·형식 오류(글 없음, `max_tokens`로 잘림)는 영어 검색어 변환 호출까지 모두 1회 다시 요청한 뒤 실패 처리(답 저장 안 함, `job_failures`에 기록). 서버 측 대체 모델 `fallbacks: "default"`(베타 `server-side-fallback-2026-07-01`)를 켬: R-08의 참고 자료에만 있어 첫 실제 호출에서 쓸 수 없으면 끄고 위 규칙만 씀. 저장하는 모델 이름은 실제로 답한 `response.model`. Key는 `.env`의 `ANTHROPIC_API_KEY` | IF-03, NFR-07, NFR-09 |
| 설정 (`.env`, 커밋 안 함, 사람이 채움) | `ANTHROPIC_API_KEY`, `SEC_USER_AGENT`(둘 다 있어야 실제 모드, Q-20), `THESISFLOW_MODEL` | NFR-09 |

### 7.3 화면 요소 약속 (화면 시험이 찾는 이름, C-04)
| 요소 | 뜻 | 요구 |
|---|---|---|
| `#mode-banner` | 동작 방식. 데모 모드면 "데모 모드"와 빠진 설정 이름 | FR-09 |
| `#tickers`, `#question`, `#cutoff` | 종목(쉼표로 여럿), 질문, 기준 시각(KST `YYYY-MM-DD HH:MM`). 실제 모드 입력 | IF-01 |
| `#demo-question`, `#cutoff-select` | 데모 고정 질문과 그 질문의 녹화 기준 시각 3개 | FR-09 |
| `#run`, `#form-error` | 분석 실행, 입력 오류(빠진 항목 이름, 형식 오류, 미래 시각)와 실행 실패 표시 | IF-01, IF-03 |
| `.claim`, `.citation` | 주장 카드와 그 인용 단추 | FR-04 |
| `#passage-panel` (`.passage-text`, `.passage-title`, `.passage-time`, `a.passage-link`) | 인용을 누르면 열리는 원문 구간, 문서 제목, 공개 시각(KST), 원문 링크 | FR-04 T-04f |
| `#compare`, `#calc-table` | 수치 비교 실행과 계산 기록 표 | FR-05 |

## 8. 시험 설계

- 오라클은 SRS의 T-xx를 그대로 `tests/oracle/`에 둔다(파일 머리에 요구 ID와 기준 출처). Hook이 보호하므로 구현에 맞춰 고칠 수 없다.
- `tests/oracle/`에는 판정 규칙(`judge.py`)·오라클 시험·고정 자료(`fixtures/`)만 둔다. 가짜 SEC·가짜 Claude·가짜 시계·네트워크 차단 같은 측정 도구는 `tests/support/`에 둔다 (기대 결과를 담지 않음, C-04).
- 실제 모드 시험(`tests/oracle/test_real_mode.py`)은 `THESISFLOW_REAL_TESTS=1`일 때만 돌고, Claude 호출이 D-43의 10회에 닿으면 호출하지 않고 실패한다.
- M1의 "최신 10-Q 2건"은 원본 양식(`10-K`, `10-Q`)만 센다. 정정본은 T-02c와 함께 다음 반복 (D-49, 이전 M2 H-15).
- 결정론적 부분(FR-02·03·05·07·08, Verifier)은 단위·통합 시험. 생성 부분(FR-04·06)은 데모 스냅샷과 실제 모드 표본에 성질 오라클.
- 화면 시험은 Playwright(`webapp-testing` 스킬)로 Windows Chrome에서 (NFR-06). README 화면 캡처도 같은 도구로.
- README만 보고 새 폴더에 clone해 설치·실행하는 시험은 push 승인 뒤 Agent가, M2 전에 사람이 한 번 더 한다 (NFR-08). NFR-04는 제외된 요구라 설계 요소가 없다.
- M1 끝과 M2 끝에 `docs/evidence/`에 증빙, `docs/inspection/`에 Inspection 원문.

## 9. 사람이 정한 설계 선택 (Agent 추천 → 사람 승인, D-37)

| ID | 질문 | Agent 추천 (= 결정, D-37) | 까닭 |
|---|---|---|---|
| H-02 | Inspector 구성 | Claude Code **새 세션**(앱에서 별도 세션, 별도 worktree, 읽기만) 1명 + Codex 1명(로그인돼 있으면), 최대 3회차. C-01 기준선 검토와 M1·M2 끝 | 강의의 "새 세션·worktree·회차 제한". Codex는 이 PC에 설치돼 있음(`~/.local/bin/codex.cmd`), 로그인 여부는 미확인 |
| H-03 | Ledger 도구 | 쓰지 않음. 마크다운 기록(decisions·contracts·evidence·sessions·worklog)으로 대신 | 기존 안 그대로 |
| H-04 | 주석 정책 | 채택: 코드 주석 없음, 이름과 구조로 드러냄. 공개 함수 docstring에 요구 ID만 허용 | 기존 안 그대로 |
| H-05 | 강제 규칙 변경 | 지금은 바꾸지 않음. 알려진 한계(F-E1 Bash 경로, F-E2 읽기 전용 git config 거절, `git commit`과 같은 줄의 `-n` 오탐)는 하네스 설계 문서에 적어 둠 | 남은 시간. 하네스 변경 절차(D-27 뒤 미정)를 새로 정해야 함 |
| H-06 | 화면 디자인 기준(DESIGN.md) | 자체 `DESIGN.md` 작성: 밝은 바탕, 정보 밀도 높은 금융 리서치 화면, 한국어 글꼴, 출처 표시를 가장 눈에 띄게. 특정 회사 브랜드는 따라 하지 않음 | 공개 저장소, 저작권 |
| H-07 | 생성형 UI 방식 | **D-48로 바뀜 → OpenUI 브라우저 번들 (M2에서 설계)**. 바꾸기 전: **자체 방식**: Claude가 화면 구성(어느 계산 기록을 표·차트로, 어느 주장을 카드로)을 도구 호출의 JSON으로 고르고, 값은 코드가 계산 기록에서 채움. OpenUI는 쓰지 않음(로컬 스킬은 참고만) | 수치를 LLM이 만들지 않는다는 FR-04·G4를 화면에서도 지킬 수 있고, 시험하기 쉬움 |
| H-11 | 기술 스택 | 백엔드 Python 3.12(uv가 자동 설치), FastAPI, SQLite+FTS5, httpx, BeautifulSoup, `anthropic` SDK, pytest. **화면은 서버가 그리는 HTML(Jinja2)과 작은 JS**로, Node·빌드 단계 없이 `uv run` 한 번으로 뜸. (처음 추천했던 React+TypeScript+Vite는 Node 설치나 빌드 결과물 커밋이 필요하고 3~5시간이 더 듦) | 타당성 평가: 공수가 하루의 약 2배, README 실행에 Node 의존(위험 5). FR-11의 구성요소는 서버 쪽 부분 템플릿으로도 만들 수 있음 |
| H-12 | Claude 모델 | 기본 `claude-opus-5-5`(설정 `THESISFLOW_MODEL`로 변경 가능). 거절 응답에 대비한 서버 측 대체 모델 설정을 켬. 이 설정은 R-08의 참고 자료에만 있어 확인 전 가정이고, 첫 실제 호출에서 쓸 수 없으면 끄고 IF-03의 다시 요청 규칙만 씀 (D-39) | 현행 기본 모델. 더 싼 모델(Sonnet 5.5 등)로 바꿀지는 비용 부담자(사람)가 정함 (C5) |
| H-13 | 데모 스냅샷 만들기 | 실제 모드로 돌려 SEC 자료와 Claude 응답을 저장해 만든다. 순서: 사람이 `.env`에 `SEC_USER_AGENT`와 Key를 넣음 → SEC 스냅샷 먼저(비용 없음) → Claude 응답 녹화: 고정 질문 3개 × 데모 기준 시각 3개 = 답 생성 호출 9회(D-39에서 사람이 허락한 횟수. 실패해 다시 하는 호출도 세고, 넘으면 다시 물음). 데모 재생 코드는 녹화 코드와 따로 두어 녹화 전에도 시험 가능 | 데모 답을 손으로 지어내지 않기 위함. 데모가 실제 모드 완성에 묶이는 위험(타당성 평가 위험 2) |
| H-14 | 한국어 질문과 영어 공시 | 실제 모드: 질문을 영어 검색어로 바꾸는 짧은 Claude 호출(강도 `low`) 뒤 검색. 데모: 고정 질문에 영어 검색어를 함께 저장. 검색 결과가 없으면 "근거를 찾지 못함"을 보이고 답을 만들지 않음 (FR-04·T-04e로 요구에 올림, D-39). 변환 호출에도 IF-03의 실패 규칙을 쓰고, 실제 모드 시험의 Claude 호출 수에 셈 (D-40) | 어휘 검색(FTS5)은 언어가 다르면 찾지 못함(타당성 평가 위험 3). 의미 검색(임베딩)은 의존성과 시간이 더 듦 |
| H-15 | M1 범위 축소 | (1) 원문 구간은 기업마다 최신 10-K 1건 + 최신 10-Q 2건만 M1에서 수집, 수치(XBRL)는 3개 회계연도 그대로. 원문 3개 회계연도는 M2 (D-36의 Q-07을 M1에서만 줄임) (2) T-02c(정정본 연결)는 M2 (3) 데모는 반도체 2개 기업(NVDA, AMD)과 고정 질문 3개 (4) 수치 비교는 표만, 차트는 M2(FR-11) (5) 화면은 한 페이지 | 타당성 평가 3절: 지금 범위로는 약 16~26시간 |

## 변경 이력
- 2026-12-12: v1.0 초안 (C-01, D-35)
- 2026-12-12: M1 타당성 평가 반영 (R-07, R-08, H-11 수정, H-14·H-15 추가)
- 2026-12-12: 9절 설계 선택 승인 (D-37)
- 2026-12-13: I-02 1회차 지적 반영: 클래스·테이블의 요구 대응표(F-1), 수치 `availableAt`을 SRS 정의에 맞춤(F-2)
- 2026-12-13: I-02 2회차 반영(D-40): 주장 경계, 변환 호출의 실패 규칙, 4절 그림의 `S3 --> S2` 삭제와 AnswerService 행을 5.1에 맞춤
- 2026-12-13: I-02 1회차 Claude 지적 반영(D-39): 데모 녹화·재생(F-1), 검사기(F-2), 인용 → 구간(F-4), SEC 실패(F-6), Claude 실패·대체 모델(F-7), 근거 0건과 5.1 시퀀스(F-8), 실행 기록·다중도(F-10), 입력 검사(F-14)
- 2026-12-13: I-02 3회차 반영: 4절 AnswerService 행에 영어 검색어 변환 호출과 그 실패 규칙, 4번의 "문장 앞 표시"를 "각 주장 앞의 유형 표시"로
- 2026-12-13: I-02 3회차 처리(D-41): 변환이 끝내 실패하면 검색·답 생성을 하지 않음, 공백뿐인 첫 글은 주장이 아님
- 2026-12-13: C-01 완료 확인 중 8절에 NFR-06·NFR-08의 ID를 적고 NFR-04(제외)를 밝힘 (설계 내용은 그대로)
- 2026-12-13: 7.1에 조회용 경로 4개, 7.3 화면 요소 약속, 8절에 시험 폴더 나눔·실제 모드 시험·M1 수집 양식 (C-04, Agent)
