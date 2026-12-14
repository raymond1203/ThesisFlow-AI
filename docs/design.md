# 설계 문서 (분석 모델 + 설계)

- 버전: v1.1 (2026-12-14). M2 설계는 10절(C-05). v1.0 (2026-12-12): 9절의 설계 선택은 사람이 추천안대로 승인(D-37). 기준선 확정은 C-01 Inspection 뒤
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
| Verifier | 답이 화면에 나가기 전 T-04a~d 성질을 검사하고 고침: 구간 본문에 그대로 없거나(Q-16 정규화) 기준 시각 뒤 문서를 가리키는 인용은 지우고, 인용이 남지 않은 사실 주장은 `확인필요`. 그 요청의 계산 기록·입력값과 맞지 않는 수치는 `(수치 확인 필요)`로 바꾸고 그 주장은 `확인필요`. 유형 표시가 없는 주장(첫 표시 앞의 글, SRS 1.4)은 `사실`·`확인필요`. 지우거나 바꾼 것은 화면에 알림 (I-02 F-2). M2(D-51 (1)(2), C-06 ⑤): 수치 찾기에 금액 단위 "만"·"달러"(수 바로 뒤)와 붙여 쓴 부호(−, -, +)를 더하고, 부호를 붙인 수치는 부호까지 비교한다. 하이픈은 글자·숫자 바로 뒤면(10-K, 10-12%) 부호로 세지 않고, "만"은 글자·숫자 바로 뒤에서 시작하지 않는다(FY2025만) | FR-04, NFR-02, NFR-03 |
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
- README만 보고 새 폴더에 clone해 설치·실행하는 시험은 push 승인 뒤 Agent가 한다. M2도 Agent가 한다(사람 지시 D-66, 바꾸기 전: "M2 전에 사람이 한 번 더") (NFR-08). NFR-04는 제외된 요구라 설계 요소가 없다.
- M1 끝과 M2 끝에 `docs/evidence/`에 증빙, `docs/inspection/`에 Inspection 원문.

## 9. 사람이 정한 설계 선택 (Agent 추천 → 사람 승인, D-37)

| ID | 질문 | Agent 추천 (= 결정, D-37) | 까닭 |
|---|---|---|---|
| H-02 | Inspector 구성 | Claude Code **새 세션**(앱에서 별도 세션, 별도 worktree, 읽기만) 1명 + Codex 1명(로그인돼 있으면), 최대 3회차. C-01 기준선 검토와 M1·M2 끝. I-05부터 Claude 쪽은 맥락 없는 하위 Agent (D-75) | 강의의 "새 세션·worktree·회차 제한". Codex는 이 PC에 설치돼 있음(`~/.local/bin/codex.cmd`), 로그인 여부는 미확인 |
| H-03 | Ledger 도구 | 쓰지 않음. 마크다운 기록(decisions·contracts·evidence·sessions·worklog)으로 대신 | 기존 안 그대로 |
| H-04 | 주석 정책 | 채택: 코드 주석 없음, 이름과 구조로 드러냄. 공개 함수 docstring에 요구 ID만 허용 | 기존 안 그대로 |
| H-05 | 강제 규칙 변경 | 지금은 바꾸지 않음. 알려진 한계(F-E1 Bash 경로, F-E2 읽기 전용 git config 거절, `git commit`과 같은 줄의 `-n` 오탐)는 하네스 설계 문서에 적어 둠 | 남은 시간. 하네스 변경 절차(D-27 뒤 미정)를 새로 정해야 함 |
| H-06 | 화면 디자인 기준(DESIGN.md) | 자체 `DESIGN.md` 작성: 밝은 바탕, 정보 밀도 높은 금융 리서치 화면, 한국어 글꼴, 출처 표시를 가장 눈에 띄게. 특정 회사 브랜드는 따라 하지 않음 | 공개 저장소, 저작권 |
| H-07 | 생성형 UI 방식 | **D-48로 바뀜 → OpenUI (M2 설계는 10.5: Next.js 안의 React 렌더러, 수치는 계산 표 행 번호로만, D-59)**. 바꾸기 전: **자체 방식**: Claude가 화면 구성(어느 계산 기록을 표·차트로, 어느 주장을 카드로)을 도구 호출의 JSON으로 고르고, 값은 코드가 계산 기록에서 채움. OpenUI는 쓰지 않음(로컬 스킬은 참고만) | 수치를 LLM이 만들지 않는다는 FR-04·G4를 화면에서도 지킬 수 있고, 시험하기 쉬움 |
| H-11 | 기술 스택 | **M2부터 화면은 Next.js (D-52, 10.1). DB 이전(D-53)은 다음 반복 (D-62).** M1: 백엔드 Python 3.12(uv가 자동 설치), FastAPI, SQLite+FTS5, httpx, BeautifulSoup, `anthropic` SDK, pytest. **화면은 서버가 그리는 HTML(Jinja2)과 작은 JS**로, Node·빌드 단계 없이 `uv run` 한 번으로 뜸. (처음 추천했던 React+TypeScript+Vite는 Node 설치나 빌드 결과물 커밋이 필요하고 3~5시간이 더 듦) | 타당성 평가: 공수가 하루의 약 2배, README 실행에 Node 의존(위험 5). FR-11의 구성요소는 서버 쪽 부분 템플릿으로도 만들 수 있음 |
| H-12 | Claude 모델 | 기본 `claude-opus-5-5`(설정 `THESISFLOW_MODEL`로 변경 가능). 거절 응답에 대비한 서버 측 대체 모델 설정을 켬. 이 설정은 R-08의 참고 자료에만 있어 확인 전 가정이고, 첫 실제 호출에서 쓸 수 없으면 끄고 IF-03의 다시 요청 규칙만 씀 (D-39) | 현행 기본 모델. 더 싼 모델(Sonnet 5.5 등)로 바꿀지는 비용 부담자(사람)가 정함 (C5) |
| H-13 | 데모 스냅샷 만들기 | 실제 모드로 돌려 SEC 자료와 Claude 응답을 저장해 만든다. 순서: 사람이 `.env`에 `SEC_USER_AGENT`와 Key를 넣음 → SEC 스냅샷 먼저(비용 없음) → Claude 응답 녹화: 고정 질문 3개 × 데모 기준 시각 3개 = 답 생성 호출 9회(D-39에서 사람이 허락한 횟수. 실패해 다시 하는 호출도 세고, 넘으면 다시 물음). 데모 재생 코드는 녹화 코드와 따로 두어 녹화 전에도 시험 가능 | 데모 답을 손으로 지어내지 않기 위함. 데모가 실제 모드 완성에 묶이는 위험(타당성 평가 위험 2) |
| H-14 | 한국어 질문과 영어 공시 | 실제 모드: 질문을 영어 검색어로 바꾸는 짧은 Claude 호출(강도 `low`) 뒤 검색. 데모: 고정 질문에 영어 검색어를 함께 저장. 검색 결과가 없으면 "근거를 찾지 못함"을 보이고 답을 만들지 않음 (FR-04·T-04e로 요구에 올림, D-39). 변환 호출에도 IF-03의 실패 규칙을 쓰고, 실제 모드 시험의 Claude 호출 수에 셈 (D-40) | 어휘 검색(FTS5)은 언어가 다르면 찾지 못함(타당성 평가 위험 3). 의미 검색(임베딩)은 의존성과 시간이 더 듦 |
| H-15 | M1 범위 축소 | (1) 원문 구간은 기업마다 최신 10-K 1건 + 최신 10-Q 2건만 M1에서 수집, 수치(XBRL)는 3개 회계연도 그대로. 원문 3개 회계연도는 M2 (D-36의 Q-07을 M1에서만 줄임) (2) T-02c(정정본 연결)는 M2 (3) 데모는 반도체 2개 기업(NVDA, AMD)과 고정 질문 3개 (4) 수치 비교는 표만, 차트는 M2(FR-11) (5) 화면은 한 페이지 | 타당성 평가 3절: 지금 범위로는 약 16~26시간 |

## 10. M2 설계 (나선형 2회전, C-05)

M2에서 더하거나 바꾸는 것만 적는다. 1~9절(M1)은 그대로 유효하다. 근거: SRS v1.1 7.6절, M2 계획(`docs/milestones/M2-plan.md`), 사람 결정 D-52(Next.js), D-56(Compose), D-58(진행 상태만 흘림), D-59(생성형 UI 수치는 계산 기록으로), D-62(범위 조정: SQLite 유지, PostgreSQL·차트·종목 찾기·FR-06은 다음 반복). 각 요소의 요구 ID를 표에 붙였다.

### 10.1 배치 (3계층과 실행 단위, Ch9 배치 다이어그램)

3계층(4절)은 그대로 두고, 화면 계층을 `web` 컨테이너로 떼어 낸다. 처리 로직과 데이터 관리는 `api` 컨테이너 하나와 그 볼륨이다. 그림은 `docs/milestones/img/m2-architecture.svg`.

```mermaid
flowchart LR
  BR[Chrome<br/>사용자 PC]
  subgraph HOST[사용자 PC · Docker Desktop]
    subgraph CMP[docker compose]
      WEB[web 컨테이너<br/>Node.js 24 · Next.js 16<br/>화면 계층]
      API[api 컨테이너<br/>Python 3.12 · FastAPI<br/>처리 로직 계층]
      VOL[(볼륨 thesisflow-data<br/>SQLite 파일 · 실행 기록<br/>데이터 관리 계층)]
    end
  end
  BR -->|HTTP 127.0.0.1:3000| WEB
  WEB -->|HTTP api:8000<br/>Compose 내부망만| API
  API --- VOL
  API -.실제 모드만 HTTPS.-> CL[(Claude API)]
  API -.실제 모드만 HTTPS.-> SEC[(SEC EDGAR)]
```

| 실행 단위 | 계층 | 하는 일 | 호스트에 여는 포트 | 요구 |
|---|---|---|---|---|
| `web` | 사용자 인터페이스 | 채팅창, 주장 카드·인용, 원문 패널, OpenUI 렌더러, 모드 띠. `/api/*` 요청은 Next.js가 `api`로 넘김(10.4) | `127.0.0.1:3000` | IF-01, FR-12, FR-11, FR-09 |
| `api` | 처리 로직 | M1의 모든 서비스(4절) + 대화 서비스(10.4) + 생성형 UI 검사기(10.5). M1 입력 폼 화면(`/`)과 M1 API도 그대로 냄. Compose에서 M1 API는 `web`의 `/api/*` 넘김으로 닿고, M1 화면은 호스트에 열지 않는다(아래 `uv run` 실행으로 연다, I-04 Codex F-3) | 없음 (Compose 내부망) | FR-02~FR-05, FR-09, FR-10, FR-11, FR-12, IF-02, IF-03 |
| 볼륨 `thesisflow-data` | 데이터 관리 | `api`의 `/app/data`: SQLite 파일과 실행 기록(6절). 데모 스냅샷 `demo/`는 이미지 안 | 없음 | FR-02, FR-12, NFR-07 |
| 외부 | — | Claude API, SEC EDGAR. 실제 모드에서 `api`만 부름 | — | IF-02, IF-03 |

- Key는 `api`만 받는다. `web`에는 어떤 비밀값도 주지 않는다 (NFR-09).
- `uv run python -m app`으로 M1처럼 `api` 하나만 띄우는 방법도 남는다(개발·M1 화면 확인용). README의 기본 실행은 Compose다 (NFR-08).

### 10.2 기술 환경 명세 (Ch9)

| 구성 | 기술과 판 | 고정 방법 | 확인 |
|---|---|---|---|
| 화면 프레임워크 | Next.js 16.5.1 (App Router), React 19.3.1 | `frontend/package-lock.json`, 판을 정확히 적음 | npm 레지스트리 2026-12-13 (R-10) |
| 생성형 UI | `@openuidev/react-lang` 1.3.0, `zod` 4.6.7 (MIT) | 위와 같음 | npm 레지스트리, 시험 앱에서 렌더러 동작 확인 2026-12-13 (R-10) |
| 화면 실행 환경 | Node.js 24 (이 PC v24.19.0), npm 11 | 이미지 `node:24.24.0-slim`(C-06에서 `docker pull node:24-slim`의 `NODE_VERSION`을 읽어 고정, 2026-12-14). `frontend/package-lock.json` | 이 PC 2026-12-13 |
| 처리 로직 | Python 3.12, FastAPI 0.168.0, uvicorn 0.56.0, anthropic 2.20.0, httpx 0.29.0 | `uv.lock` (M1 그대로), 이미지에서 `uv sync --frozen --no-dev`. 이미지 `python:3.12.16-slim` + `ghcr.io/astral-sh/uv:0.11.21`(이 PC의 uv와 같은 판, 2026-12-14 확인) | M1 (E-03) |
| 데이터 | SQLite (Python 표준 `sqlite3`, FTS5) | Python 이미지에 들어 있음. FTS5가 있는지 `api` 이미지 빌드 뒤 시험으로 확인 | M1 |
| 컨테이너 | Docker Engine 29.9.2, Compose v5.6.1. Windows는 Docker Desktop + WSL2 | README 준비물 | 이 PC 2026-12-13 |
| 시험 | pytest 9.2.0, Playwright(Python, 설치된 Chrome 채널) | `uv.lock` dev 그룹 | M1 |
| 사용 환경 | Windows 11의 Chrome 최신 (NFR-06) | — | — |

### 10.3 데이터 설계 (더하는 것)

- 저장소는 M1의 SQLite + FTS5 그대로다 (D-62). 파일 이름을 `data/thesisflow-v2.db`로 바꿔 M1 파일과 섞이지 않게 한다(아래 문서 키 변경 때문).
- 표 추가

| 테이블 | 담는 것 | 요구 |
|---|---|---|
| `conversations` | `conversation_id`, 만든 시각, 동작 방식(데모/실제) | FR-12 |
| `turns` | `turn_id`, `conversation_id`, 순번, 만든 시각, 질문, 고정 질문 ID(데모), 종목, 기준 시각(UTC·KST), 상태(`ok` / `no_evidence` / `failed`), `analysis_id`(→ `analysis_requests`), 생성형 UI 프로그램(검사 통과한 것만)과 그 `calc_values`(`C<n>` → `calc_id`·표시값, 새로고침 때 그대로 씀), 생성형 UI를 뺀 까닭, 안내 글 | FR-12, FR-11, NFR-07 |

- 채팅 답의 주장·인용·계산 기록·모델 이름은 M1 표(`analysis_requests`, `claims`, `citations`, `calc_records`)에 그대로 저장한다. 그래서 검사기(4절 Verifier)와 T-N07이 채팅 경로에도 같게 걸린다.
- 합본 제출 (D-51 (3), T-02e): `documents`의 키를 `accession` 하나에서 (`cik`, `accession`)으로, 구간 ID를 `{accession}-p{seq}`에서 `{cik}-{accession}-p{seq}`로 바꾼다. `citations`도 `cik`를 함께 저장한다. 구간 ID가 바뀌므로 데모 녹화는 다시 한다(계획대로 9회, D-50). 이 키 변경과 T-02e는 답 지시문 동결 뒤 데모 재녹화와 **같은 커밋**에서 한다. 먼저 바꾸면 녹화 안의 옛 구간 ID(`#p=` 뒤)가 저장되지 않은 구간이 되어 데모 인용이 모두 지워지고, M1 오라클(데모 모드 시험, 화면 시험)이 깨져 하네스가 push와 세션 종료를 막는다. 재녹화를 못 하면 이 키 변경과 T-02e는 다음 반복으로 넘긴다 (I-04 Claude F-1).
- 브라우저는 마지막 대화 ID만 `localStorage`(`thesisflow.conversation`)에 둔다. 대화 내용은 서버에만 있다 (T-12d). `GET /api/chat/conversations/{id}`가 404면 그 값을 지우고 빈 대화로 시작한다. 대화가 없을 때의 404는 본문에 `kind: "conversation"`을 넣어, 턴 요청의 다른 404(없는 티커)와 가른다. 화면은 턴 요청이 `kind: "conversation"` 404일 때만 대화 ID를 지우고 새 대화로 다시 보내고, 그 밖의 오류는 안내만 하고 대화를 그대로 둔다 (I-05 Claude F-1). 데모 모드는 `api`가 뜰 때마다 저장소를 새로 만들므로(M1 그대로) FR-12의 "다시 열면"은 같은 `api` 실행 안을 뜻한다 (I-04 Claude F-8).

### 10.4 채팅 API와 응답 방식 (D-58)

| 메서드·경로 | 하는 일 | 요구 |
|---|---|---|
| `POST /api/chat/conversations` | 새 대화 → `conversation_id` | FR-12 |
| `GET /api/chat/conversations/{id}` | 대화의 턴 목록(질문, 종목, 기준 시각, 상태, 답) | FR-12 T-12d |
| `POST /api/chat/conversations/{id}/turns` | 질문 하나 → 진행 상태와 답의 흐름(아래) | FR-12, FR-03~FR-05, FR-11, IF-03 |
| M1 경로 전부 (7.1) | 그대로. `web`은 `/api/status`, `/api/demo/questions`, `/api/passages/{id}`를 다시 씀 | M1 오라클 |

- **입력 검사**: 턴 요청 본문은 `{question, question_id?, tickers[], cutoff}`(기준 시각은 KST `YYYY-MM-DD HH:MM`). 빠진 값, 형식 오류, 미래 시각, 데모 모드의 고정 질문 밖 입력·녹화 밖 기준 시각은 M1 `analyze`와 같은 규칙으로 흐름을 열기 전에 HTTP 400과 JSON 오류를 준다. 턴은 저장하지 않는다 (IF-01, T-12c). 데모 모드에서는 고른 고정 질문이 종목을 정하므로 `tickers`가 비어도 된다(빈 종목 칩 검사는 실제 모드만, I-04 Claude F-2). 종목 등록(M1 `ensure_companies`)도 흐름을 열기 전에 하고, 실패는 M1과 같은 상태 코드와 문구로 돌려준다: 없는 티커 404 "찾을 수 없음", SEC 접근 실패 502, 데모의 예시 밖 티커 400 (`app/main.py`의 `STATUS_BY_KIND`, FR-10, FR-02, T-09c, I-04 Claude F-7).
- **흐름 형식**: 응답은 `application/x-ndjson`, 한 줄에 사건 하나. `{"type":"stage","stage":"searching"}` → `{"type":"stage","stage":"writing"}` → `{"type":"stage","stage":"checking"}` → 마지막 한 줄이 `{"type":"answer","turn":{…}}` 또는 `{"type":"error","stage":…,"message":…}`. 근거 0건이면 `searching` 다음 바로 `answer`(상태 `no_evidence`). 답의 주장 글은 `answer` 줄에만 있다. 화면은 `answer`를 받기 전까지 주장을 그리지 않는다 (D-58, T-12e).
- **처리 순서**: M1 `App.analyze`를 단계 함수(`prepare` 입력 검사·종목 등록, `find` 검색, `write` 계산·답, `check` 검사·저장)로 나눈다. 채팅 경로(`ChatService.stream`)는 단계 함수 사이에서 진행 줄을 내고, M1 `/api/analyses`는 같은 함수를 진행 줄 없이 차례로 부르므로 계약이 그대로다 (R-12). 처음에 적은 "진행 콜백"은 콜백 대신 생성기로 구현했다: 콜백이면 흐름을 내보낼 스레드와 큐가 더 필요해서다 (C-06 ①). 순서: 입력 검사 → (실제) 검색어 변환 → 검색(FTS5, 기준 시각 필터) → 계산 → 답 생성(실제: Claude, 데모: 녹화 재생) → 답에서 생성형 UI 블록 떼기(10.5) → 주장 나누기·검사기 → 저장 → `answer`.
- **이어 묻기 맥락 (FR-12, T-12a, P3)**: 실제 모드에서 같은 대화의 앞 턴 가운데 상태가 `ok`이고, 기준 시각이 지금 턴 이하이며, 종목 집합이 같은 턴만 고른다. 가장 최근 4턴까지(토큰 한도를 두려는 Agent의 선택). 각 턴을 `user`(질문 글) · `assistant`(검사를 마친 주장 글, 유형 표시와 검사기의 "확인필요" 상태 표시 포함. 검사를 통과하지 못한 주장을 사실처럼 이어 쓰지 않게, I-04 Claude 참고 1) 메시지 한 쌍으로 만들어 이번 질문의 메시지(검색 결과 블록 + 계산 표 + 질문) 앞에 둔다. 데모 모드는 녹화를 재생하므로 맥락을 쓰지 않는다.
- **실패 (IF-03)**: 거절·시간 초과·형식 오류는 M1과 같이 1회 다시 요청한 뒤 `error` 줄을 보내고, 턴은 상태 `failed`와 안내 글만 저장한다(답 저장 0건, `job_failures` 기록).
- **`web` → `api` 연결**: 브라우저는 `web`의 `/api/*`만 부른다. `rewrites`는 쓰지 않고 Route Handler 하나(`frontend/app/api/[...path]/route.ts`)가 요청마다 `process.env.API_ORIGIN`(Compose에서 `http://api:8000`)을 읽어 같은 경로·쿼리·본문으로 `fetch`하고, 받은 응답 본문을 그대로 돌려준다. 저장소 밖 실험에서 Next.js 16.5.1이 빌드 때 없던 `API_ORIGIN`을 실행 때 읽었고, NDJSON 네 줄이 1초 간격 그대로(모으지 않고) 도착했다 (R-13, I-04 Claude F-5).

### 10.5 답 형식과 생성형 UI (FR-11, D-59)

- **답 지시문에 더하는 것**: 수치 비교가 있으면 주장 글 뒤에 생성형 UI 블록을 하나 쓸 수 있다. 블록은 줄 `<<<UI`와 줄 `UI>>>` 사이에 둔다. 표의 값 칸에는 수를 쓰지 않고, 계산 표(답 지시문에 주는 표)의 행 번호를 `"C1"`, `"C2"`처럼 쓴다. 계산 기록 ID는 요청마다 새로 만들어지므로(`calc.py`) 녹화한 답이 가리킬 수 있도록 행 번호로 가리킨다. 번호는 `calc_table()`이 답 지시문에 싣는 행 순서(상태가 "계산됨"인 행만)를 따른다. 같은 스냅샷·기준 시각이면 계산 표의 순서가 같다. 녹화 파일에는 녹화할 때의 계산 표를 행마다 (회사, 지표, 기간, 표시값)으로 함께 저장하고, 재생할 때 지금 계산 표와 하나라도 다르면 생성형 UI를 빼고 까닭(`calc_table_changed`)을 남긴다. 그래서 녹화 뒤에 계산·수집 코드가 바뀌어도 다른 값이 조용히 그려지지 않는다 (I-04 Claude F-3).
- **블록 떼기**: 응답의 텍스트 블록을 이어 붙인 뒤 주장으로 나누기 전에 블록 구간을 떼어 낸다. 블록 안의 글과 인용은 주장으로 세지 않는다 (IF-03 M2). 표시가 짝이 맞지 않으면 블록 없음으로 보고 까닭을 남긴다. 표시는 한 줄을 다 차지할 때(앞뒤에는 줄바꿈이 아닌 공백만 허용: 공백·탭·CRLF의 CR·NBSP)만 표시로 보고, 문장 가운데의 같은 글자는 답의 글로 둔다. 행 번호는 `C` 뒤 ASCII 숫자 1~6자리만 받는다. 블록을 뗀 뒤 남은 글이 없으면 형식 오류다(IF-03, 1회 다시 요청) (I-05 Codex F-1·F-2, Claude F-4, 2회차 Claude·Codex F-1).
- **서버 검사기 (`app/genui.py`)**: OpenUI Lang 가운데 아래 부분 문법만 읽는다. 하나라도 어기면 프로그램 전체를 빼고(`turns`에 까닭) 주장 카드는 그대로 보인다 (T-11c, T-11d).

```
program   := statement (NEWLINE statement)*
statement := NAME "=" call            (첫 문장은 root = Panel([...]))
call      := COMPONENT "(" [arg ("," arg)*] ")"
arg       := STRING | NAME | "[" [arg ("," arg)*] "]"
STRING    := 큰따옴표 문자열 (역슬래시는 \" \\ 만)
```

| 구성요소 | 인수 | 규칙 |
|---|---|---|
| `Panel` | `children`: 이름 목록 | 뿌리. 자식은 `CalcTable` 이름만 |
| `CalcTable` | `title`: 글, `columns`: 글 목록, `rows`: 글 목록의 목록 | 각 행의 첫 칸은 이름표(글), 나머지 칸은 그 요청 계산 표의 행 번호 `C<n>`만 |

  - 거부: 수치 리터럴, 연산자, `@` 내장 함수, 정의되지 않은 이름, 허용 목록 밖 구성요소, 없는 행 번호. 이름표·제목·열 이름에 T-04d의 수치 정의에 맞는 글(금액·비율)이 들어 있으면 거부한다(검사기 4절의 수치 찾기 규칙을 그대로 씀).
  - 통과한 프로그램과 함께 `answer`에 `calc_values: {"C1": {"calc_id", "display", "status"}, …}`를 싣는다. 값은 서버가 계산 기록에서 채운다. 보류된 계산은 답 지시문의 표에 없어 번호가 없으므로 표에 넣을 수 없다(없는 행 번호로 거부, I-04 Claude F-3). 구현에서는 `answer` 줄의 `turn`에 `genui`(통과한 프로그램 원문), `calc_values`, `genui_dropped`(뺀 까닭)를 싣고 `turns` 표에 같이 저장한다. 답 지시문의 계산 표 각 줄은 `- C<n> 회사 지표 기간: 표시값`으로 시작하고, 지시문 규칙 5가 블록 형식을 예와 함께 준다 (C-06 ④).
- **브라우저 (`frontend/lib/genui.tsx`)**: 같은 두 구성요소를 `defineComponent`로 정의하고 `createLibrary`로 묶는다. `CalcTable`은 칸의 `C<n>`을 React 컨텍스트(그 턴의 `calc_values`)에서 찾아 `display`를 그린다. 브라우저도 값을 계산하지 않는다. `<Renderer>`의 `onError`가 오면 생성형 UI 칸을 숨긴다(이중 안전). 렌더러는 `"use client"` 구성요소 안에서만 쓴다 (R-10). 렌더러는 프로그램이 가리키는 `C<n>`이 `calc_values`에 하나라도 없으면 그리지 않는다. 개발 서버(`next dev`)에서는 `@openuidev/react-lang`이 devtools를 CDN에서 불러오므로 시험·Compose·README 실행은 `next build`·`next start`만 쓴다 (D-72).
- 차트 구성요소는 다음 반복 (D-62).

### 10.6 화면 (`web`) 구조와 요소 약속

- 한 페이지(`frontend/app/page.tsx`): 위에 모드 띠, 가운데 메시지 목록, 아래에 칩 줄과 입력칸, 오른쪽에 원문 패널. 데모 모드에서는 고정 질문 3개를 제안으로 대화 내내 보인다. 제안을 누르면 입력칸에 그 질문을 넣고, 종목 칩을 그 질문의 종목으로 채워 잠그고, 기준 시각 칩을 그 질문의 녹화 기준 시각 3개(기본 가장 늦은 것)로 바꾼다. 보내기를 눌러 보낸다 (I-04 Claude F-2). 디자인은 루트 `DESIGN.md`를 따른다 (H-06). 글꼴은 시스템 글꼴만 쓴다(외부 글꼴 요청이 T-09b를 깨지 않게, I-04 Claude 참고 4).
- 화면 시험이 찾는 이름 (7.3의 M1 약속은 M1 화면에 그대로)

| 요소 | 뜻 | 요구 |
|---|---|---|
| `#mode-banner` | M1과 같은 글: 데모 모드면 "데모 모드"와 빠진 설정 이름 | FR-09 T-09a |
| `#chat-log` 안의 `.msg-user`, `.msg-answer` | 보낸 순서대로의 질문·답 메시지 | FR-12 T-12a, T-12d |
| `.suggestion` (`data-question-id`) | 데모 고정 질문 제안 | FR-12 T-12c |
| `#chip-tickers` | 종목(쉼표로 여럿) | IF-01 |
| `#chip-cutoff` | 기준 시각. 실제 모드는 입력칸(기본 지금, KST), 데모 모드는 고른 질문의 녹화 기준 시각 3개만 있는 선택(기본 가장 늦은 것) | IF-01, FR-09 |
| `#composer`, `#send`, `#composer-error` | 입력칸, 보내기, 입력 오류(빠진 항목 이름, 형식 오류, 미래 시각, 데모 안내)와 실패 안내 | IF-01, IF-03 |
| `#progress` | 진행 상태 글: "검색 중", "답 쓰는 중", "검사 중" | FR-12 T-12e |
| `.claim`, `.citation` | 주장 카드와 인용 단추 (M1과 같은 이름) | FR-04, FR-11 T-11b |
| `#passage-panel` (`.passage-text`, `.passage-title`, `.passage-time`, `a.passage-link`) | 원문 패널 (M1과 같은 이름) | FR-04 T-04f, FR-11 T-11b |
| `.genui`, `[data-testid=calc-table]`, `td[data-calc]` | 생성형 UI 칸, 표, 값 칸(`data-calc`는 `calc_id`) | FR-11 T-11a, T-11c, T-11d |
| `.verifier-note` | 검사기가 지운 인용 수·바꾼 수치 수 알림 | FR-04 |

### 10.7 Compose와 이미지

- 루트 `compose.yaml`, 이미지 정의는 `docker/api.Dockerfile`, `frontend/Dockerfile`.
- `api`: Python 3.12 이미지 + uv, `uv sync --frozen --no-dev`, `python -m app`을 `THESISFLOW_HOST=0.0.0.0`, 포트 8000으로(호스트에서 `uv run python -m app`으로 띄우면 기본 127.0.0.1 그대로). 데이터 폴더 `/app/data`는 볼륨. 상태 검사(healthcheck)는 컨테이너 안에서 `/api/status`를 부르는 Python 한 줄. Key·User-Agent는 `env_file`(경로 `.env`, `required: false`)로만 받아 파일이 없어도 뜬다(데모 모드). `web`은 `depends_on`의 `condition: service_healthy`로 `api`가 healthy가 된 뒤 시작한다 (문법은 R-13).
- `web`: 여러 단계 빌드(`npm ci` → `next build` → `next start`). 환경 변수는 `API_ORIGIN=http://api:8000`, `NEXT_TELEMETRY_DISABLED=1`(빌드와 실행 모두, T-09b·T-11e). `env_file` 없음. `api`가 healthy가 된 뒤 시작. 빌드 단계에는 `OPENUI_TELEMETRY_DISABLED=1`, `DO_NOT_TRACK=1`도 둔다(`@openuidev/lang-core` 설치 스크립트의 원격 수집, D-72).
- 빌드 맥락에서 빼는 것: 루트 `.dockerignore`에 `.env*`, `private/`, `data/`, `.git`, `.venv`, `frontend/node_modules`, `frontend/.next`. Dockerfile은 `COPY . .`을 쓰지 않고 필요한 경로(`api`: `app/`, `demo/`, `pyproject.toml`, `uv.lock` / `web`: `frontend/`의 소스와 잠금 파일)만 복사한다. `.gitignore`는 빌드 맥락에 적용되지 않는다 (R-13, I-04 Claude F-6). 구현에서는 `.claude/`(작업 트리 사본 `worktrees/`가 있음), `.githooks/`, `docs/`, `tests/`, `scripts/`도 뺀다 (C-06 ③).
- 호스트에는 `web`의 `127.0.0.1:3000`만 연다. 처음 보는 PC에서 다른 포트와 덜 부딪히게 한다 (M2 계획 R-7).
- 줄바꿈: 이미지 안에서 도는 셸 파일을 두지 않는다(명령은 Dockerfile `CMD`의 배열 형식). Windows에서 clone해도 줄바꿈 때문에 깨지지 않게 하려는 것.
- Agent는 Key 값을 출력하는 명령(`docker compose config`, `api` 컨테이너 안의 `env`·`printenv` 전체 출력)을 쓰지 않는다. `web` 컨테이너에서 이름 하나를 읽는 것(`docker compose exec web printenv NEXT_TELEMETRY_DISABLED`)은 된다(`web`에는 비밀값을 주지 않음). 비밀값 검사는 시험용 가짜 Key로 한다 (NFR-09, I-04 Claude F-9).

### 10.8 시험 설계 (더하는 것)

- M1 오라클은 그대로 통과해야 한다. 바꾸는 기존 오라클은 `judge.py`의 T-04d 규칙(D-51)뿐이고, C-06의 `oracle_edit` 승인 안에서만 고친다 (M2-K3).
- 새 오라클: `tests/oracle/test_chat_api.py`(T-12a, T-12e의 흐름 순서, IF-03 채팅 경로, T-11c·T-11d의 서버 쪽, T-02e, IF-01 채팅 입력 검사), `tests/oracle/test_chat_screen.py`(Playwright: T-12c, T-12d, T-12e의 화면, T-11a, T-11b, T-11d, T-11e, IF-01 칩, T-09a 채팅판).
- 화면 시험의 바탕(`tests/support/`): 가짜 SEC·가짜 Claude를 단 `api`를 M1처럼 스레드의 uvicorn으로 띄우고, `frontend/`의 빌드 결과를 `next start`로 띄워 `API_ORIGIN`을 그 `api`로 준다. `next start`는 연결 감시 모듈 `tests/support/node_net_guard.mjs`와 함께 띄운다(`NODE_OPTIONS=--import`, Node의 소켓 연결을 가로채 localhost 밖이면 막고 기록). 데모 채팅 시나리오가 끝난 뒤 기록 0건이어야 한다(T-09b M2, I-04 Codex F-1). 저장소 밖 실험에서 이 모듈이 Next.js 16.5.1 서버의 바깥 `fetch` 연결을 막고 기록했고, localhost로 넘기는 연결은 그대로 됐다 (R-13). `frontend/.next`가 없거나 그 `BUILD_ID`가 `frontend/`의 소스보다 오래되면 이 시험은 까닭을 적고 건너뛴다(오래된 빌드로 시험하지 않게, I-04 Claude 참고 6). E-04 증빙에는 이 시험이 건너뛰지 않고 통과한 출력을 남긴다 (M2-K11).
- Compose 실행(M2-K1)과 가짜 Key 검사(M2-K12)는 Docker가 있어야 하므로 pytest가 아니라 증빙 스크립트(`docs/evidence/E-04/`)로 돌린다. Compose 실행 스크립트는 `web`을 거친 M1 API 스모크(`POST /api/analyses`에 데모 고정 질문 → 200, 주장 1개 이상)도 한다 (I-04 Codex F-3). 가짜 Key 검사 스크립트는 두 이미지 안에 `.env`·`private/`·`data/`가 없는지도 본다(경로가 있는지만 묻고 내용은 읽지 않음, I-04 Claude F-6).
- 생성형 UI가 든 데모 답(T-11e, M2-K2의 표)은 재녹화 전에도 판정할 수 있게 시험용 녹화 고정 자료(`tests/oracle/fixtures/`의 새 파일)로 판정한다. 앱의 데모 폴더는 `load_settings`의 `demo_dir`로 바꿔 끼운다 (I-04 Claude F-1).
- 진행 상태(T-12e): 단계 순서는 `test_chat_api.py`가 NDJSON 줄 순서로 보고, 화면 시험은 가짜 Claude가 늦는 동안 `#progress`에 "답 쓰는 중"이 보이고 답의 주장 글이 DOM에 없는지만 본다. 밀리초 안에 지나가는 단계(검사 중)를 화면에서 기다리지 않는다 (I-04 Claude F-4).
- 실제 모드 채팅 시험(`THESISFLOW_REAL_TESTS=1`, D-65 14회): 답 5회(NFR-01)와 한 대화 같은 종목 두 질문. 두 번째는 시험이 Claude 클라이언트 호출 인자를 기록해 첫 답의 주장 글이 들어 있는지 보고, 두 답 모두 T-04b·c 위반 0건인지 본다 (T-12a 실제판, I-04 Claude F-10).

### 10.9 다음 반복으로 미룬 설계 (D-62)

| 미룬 것 | 남긴 자료 |
|---|---|
| PostgreSQL 이전과 그 전문 검색 | research R-11(검색 비교, 합격선 12/12), R-12(이전 함정과 규칙), D-60·D-61 |
| 생성형 UI 막대 차트 | 10.5의 구성요소 규칙에 `BarChart`를 더하는 방식 |
| 질문에서 종목 찾기 (T-12b) | SRS T-12b 문장 |
| 투자 가설 검토 (FR-06) | SRS FR-06 |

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
- 2026-12-14: M2 설계 10절 추가 (C-05): 배치 다이어그램·기술 환경 명세, 대화 표와 문서 키 변경(D-51), 채팅 API와 진행 상태 흐름(D-58), 이어 묻기 맥락 규칙, 답 형식과 생성형 UI 검사기(D-59), 화면 요소 약속, Compose, 시험 설계, 다음 반복으로 미룬 설계(D-62). 9절 H-07·H-11에 바뀐 곳 표시
- 2026-12-14: I-04 1회차 지적 반영 (10.1 `api` 행, 10.8 `web` 연결 감시와 M1 API 스모크)
- 2026-12-14: I-04 1회차 Claude 지적 반영: 구간 ID 변경을 재녹화와 한 커밋으로(F-1), 데모 제안 흐름(F-2), 행 번호 규칙과 녹화 대조·`calc_values` 저장(F-3), 진행 상태 시험 나눔(F-4), Route Handler로 넘김과 Compose 문법 확인(F-5, R-13), `.dockerignore`(F-6), 채팅 경로 종목 등록(F-7), 복원 404(F-8), 명령 금지 범위(F-9), 실제 모드 이어 묻기 시험(F-10)
- 2026-12-14: C-06 ① 채팅 API 구현에 맞춰 10.4 처리 순서 문장을 고침: 단계 함수 이름과, 진행 콜백 대신 생성기로 진행 줄을 내는 방식
- 2026-12-14: C-06 ③ Compose 구현에 맞춰 10.2 이미지 태그 고정(`python:3.12.16-slim`, `node:24.24.0-slim`, uv 0.11.21), 10.7 `api` 실행 명령과 `.dockerignore`에 더 뺀 경로
- 2026-12-14: C-06 ④ 생성형 UI 구현에 맞춰 10.5에 턴 필드 이름(`genui`, `calc_values`, `genui_dropped`)과 계산 표 행 번호 표기, 렌더러의 빠진 번호 처리, 개발 서버의 CDN 요청을 적고, 10.7에 OpenUI 설치 원격 수집 끄기(D-72)를 더함
- 2026-12-14: C-06 ⑤ D-51 (1)(2) 구현에 맞춰 4절 Verifier에 부호·"만"·"달러" 규칙과 하이픈·연도 표기 처리를 적음
- 2026-12-14: 답 지시문 동결(D-73) 뒤 10.3의 합본 제출 키 변경(D-51 (3))을 구현: `passages`·`citations`에 `cik` 열, `documents` 기본 키 (cik, accession), 실제 모드 DB `data/thesisflow-v2.db`. 데모 녹화 9건을 M1 녹화 시작 시각을 바탕으로 같은 기준 시각에 다시 녹화(D-74)
