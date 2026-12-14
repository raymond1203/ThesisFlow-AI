# 조사 기록 (Research)

조사한 내용, 출처, 확인일을 남긴다. **확인된 사실**과 **Agent의 해석·제안**을 구분한다.

---

## R-01 벤치마크: LinqAlpha (확인일 2026-12-12)

**확인된 사실**
- 기관 투자자(헤지펀드, 자산운용사, 투자은행)용 멀티 에이전트 AI 투자 리서치 플랫폼.
  - https://www.linqalpha.com/ (2026-12-12 재확인)
- ~~실적발표 콜, 공시, 브로커 리포트에서 인사이트를 추출한다고 소개함.~~ **확인 안 됨** (2026-12-12 재확인: 처음 인용한 쪽이 404이고 홈페이지에도 이 문구가 없음, I-01 F-D1)
  - https://defunct.fintechfestival.sg/sponsors/linqalpha
- 공식 홈페이지가 밝힌 모듈 5개: Market Signal Monitoring(실시간 알림 대시보드), Company Screening(재무 기준 필터링), Fundamental Analysis(AI 기반 재무 인사이트), Sentiment & Trend Tracking, Competitive Landscape Analysis(경쟁사 비교).
  - https://www.linqalpha.com/
- 홈페이지 보안 항목: 데이터 비보존(Zero Data Retention), 전송·저장 암호화, 데이터 접근 감사 로그, 토큰 기반 API 게이트웨이, MFA.
  - https://www.linqalpha.com/
- ~~재무 데이터 분석에서 수치 환각(numerical hallucination)을 다루는 것을 내세움.~~ **확인 안 됨** (2026-12-12 재확인: 인용한 쪽이 빈 응답이고 홈페이지·Techstars 기사에도 없음, I-01 F-D1)
  - https://tracxn.com/d/companies/linqalpha/__J0YFmYO6eOoJbBjY2hr1-OblBhOvY8Fn97AhHyp_YgI
- 2026년 7월 Series A 2,200만 달러 투자 유치. 각 기관의 투자 프레임워크로 학습한("trained on their own investment framework") AI 에이전트를 내세움.
  - https://www.techstars.com/blog/startup-spotlight/linqalpha-raises-dollar22m-to-build-the-intelligence-layer-for-public-markets

**Agent 해석**
- 홈페이지에는 출처 표시·검증 기능에 대한 설명이 없음.
- 기획 v0는 LinqAlpha의 "출처가 있는 분석 결과"를 오히려 **참고할 구조**로 보았고, v0가 내세운 차별점은 국내 소형 팀의 보고서 양식·특정 업종 집중·업종별 검증 사례 축적이었다. "주장별 출처 연결, 분석 기준일 통제, 사람 승인"은 v0의 품질 대응 방식이며, 이것을 이번 회전의 차별점으로 쓰는 것은 Agent의 해석이다 (I-01 F-B1에서 바로잡음).
- 모듈 5개 중 이번 회전에서 현실적인 것은 Fundamental Analysis(질의응답·분석 초안)와 Competitive Landscape(경쟁사 수치 비교). 시그널 모니터링·센티먼트는 실시간 데이터와 상시 운영이 필요해 후속 회전 후보.

---

## R-02 데이터: SEC EDGAR 공개 API (확인일 2026-12-12)

**확인된 사실**
- `data.sec.gov`의 REST API는 인증·API Key가 필요 없음. 기업별 제출 이력(submissions)과 재무제표에서 추출한 XBRL 데이터(10-Q, 10-K, 8-K, 20-F 등)를 JSON으로 제공. 제출이 배포되는 대로 실시간 갱신.
  - https://sec.gov/page/edgar-application-programming-interfaces-old
  - https://www.sec.gov/search-filings/edgar-application-programming-interfaces
- 제출 이력: `https://data.sec.gov/submissions/CIK##########.json` (CIK는 10자리, 앞자리 0 포함).
- 공정 접근 정책: 초당 최대 10회 요청. User-Agent 헤더 선언을 요청함("Please declare your user agent", 예시는 회사명·연락처 이메일). ~~선언하지 않으면 403으로 막힘~~ → 공식 쪽에 없는 내용 (2026-12-12 재확인, I-01 F-D1). 실제 동작은 1단계에서 응답으로 확인.
  - https://www.sec.gov/edgar/searchedgar/accessing-edgar-data.htm
  - https://www.sec.gov/os/accessing-edgar-data
- XBRL 관련 경로: companyfacts(`/api/xbrl/companyfacts/CIK{cik}.json`), companyconcept(`/api/xbrl/companyconcept/CIK{cik}/{taxonomy}/{tag}.json`).
  - https://sec-edgar-api.readthedocs.io/

**Agent 해석**
- 공시 원문(질의응답의 근거)과 재무 수치(비교의 근거)를 모두 Key 없이 얻을 수 있음 → 처음 쓰는 사용자의 준비 부담이 적음.
- User-Agent에 연락처가 필요하므로 이메일을 코드에 넣지 않고 설정값(`.env`)으로 받아야 함 (개인정보 노출 방지).
- 공시 원문의 공개 시각, XBRL 수치의 제출일 정보로 "분석 기준일 이후 자료 차단"을 구현할 수 있을 것으로 보임. 정확한 필드는 1단계에서 실제 응답으로 확인 필요.

---

## R-03 LLM: Claude API의 출처 인용 기능 (확인일 2026-12-12)

**확인된 사실**
- Search result 콘텐츠 블록: 직접 가져온 자료를 넘기면 Claude가 출처(source, title)를 붙여 인용함. RAG 애플리케이션용. 정식 Messages API 기능이며 별도 베타 헤더 불필요. 공식 문서는 모든 모델에서 쓸 수 있다고 함 (처음 적은 'Claude Haiku 3 제외'는 문서에 없음, 2026-12-12 재확인, I-01 F-D1).
  - https://platform.claude.com/docs/build-with-claude/search-results
- 자료를 넘기는 방법 두 가지: 사용자 도구 호출의 결과로 반환, 또는 사용자 메시지에 직접 포함.
  - https://platform.claude.com/docs/en/build-with-claude/search-results.md
- 응답의 인용에는 출처와 인용 위치(블록 인덱스 등)가 담김.
  - https://docs.claude.com/ko/docs/build-with-claude/search-results

**Agent 해석**
- "주장마다 출처 연결" 요구를 모델 출력 파싱에 의존하지 않고 API의 구조화된 인용으로 받을 수 있음 → 인용 유효성을 코드로 검사하기 쉬움 (Test Oracle을 세우기 쉬움).

---

## R-04 주가 데이터 (확인일 2026-12-12)

**확인된 사실**
- Alpha Vantage 무료 등급은 하루 25회로 줄었음.
  - https://www.activepieces.com/blog/best-free-stock-apis-for-hobbyists-and-small-teams
- Finnhub 무료 등급은 분당 60회, 실시간 시세는 지연 제공, 과거 데이터는 제한적.
  - https://dev.to/nexgendata/best-free-stock-market-apis-and-data-tools-in-2026-a-developers-honest-comparison-1926
- (2026-12-12 재확인) 두 출처 모두 공급사 공식 쪽이 아니고, dev.to 글은 Alpha Vantage 무료 등급을 "분당 5회"로 적어 엇갈림. 주가 데이터를 범위에 넣기로 하면 공급사 공식 쪽으로 다시 확인한다 (I-01 F-D2).

**Agent 해석**
- 재무제표 수치는 SEC로 충분함. 주가가 필요한 지표(PER 등)를 넣을지는 범위 결정 사항(2단계).

---

## R-05 Claude Code의 AGENTS.md 인식과 Hook 입력 (확인일 2026-12-12)

확인 방법: 공식 문서를 서브에이전트가 읽고 인용함 (I-01 F-E4).

**확인된 사실**
- 루트 `AGENTS.md`는 작업 폴더와 그 위에 `CLAUDE.md`, `CLAUDE.local.md`, `.claude/CLAUDE.md`가 없을 때 프로젝트 지침으로 읽힌다. AGENTS.md를 직접 읽으려면 Claude Code v2.1.277 이상이 필요하다. 설정으로 둘 다 읽게 할 수도 있다.
  - https://code.claude.com/docs/en/memory.md (AGENTS.md 절)
- SessionStart Hook의 일반 텍스트 표준 출력은 문맥에 더해진다. SessionStart 입력에는 `source`가 있고 `model`은 없을 수 있다. Stop 입력에는 `transcript_path`, `stop_hook_active`가 있다.
  - https://code.claude.com/docs/en/hooks.md
- `includeCoAuthoredBy`는 폐기 예정이며 `attribution`(commit, pr)을 쓴다.
  - https://code.claude.com/docs/en/settings-reference.md

**Agent 해석**
- 이 저장소는 v0.4에서 `.claude/CLAUDE.md`를 지웠고 상위 폴더에도 CLAUDE.md가 없으며 Claude Code는 2.1.346이라, 새 세션에서 AGENTS.md가 읽히는 조건이다 (D-19의 근거).
- 세션 시작 기록의 "모델 알 수 없음"(E-01)은 SessionStart 입력에 `model`이 없을 수 있다는 문서 내용과 맞다.

---

## R-06 SEC EDGAR 응답 필드 실측 (확인일 2026-12-12)

확인 방법: 한 기업(CIK 0001045810)의 `submissions`와 `companyfacts`를 한 번씩 받아 필드를 읽음. User-Agent는 연락처 없이 프로젝트 이름만 넣었고 두 요청 모두 HTTP 200 (C-01, SRS FR-02·FR-03의 근거).

**확인된 사실**
- `submissions`의 `filings.recent`는 열 배열 구조다: `accessionNumber`, `filingDate`, `reportDate`, `acceptanceDateTime`, `form`, `primaryDocument`, `isXBRL` 등. `acceptanceDateTime`은 UTC 시각(예: `2026-12-09T21:41:29.000Z`). 시간대는 R-09에서 다시 봄.
- `recent`에는 최근 약 1,000건이 있고, 그 전 제출은 `filings.files`의 별도 파일에 있다.
- 업무 시간 뒤에 접수된 제출은 `acceptanceDateTime`의 날짜보다 `filingDate`가 늦다(예: 접수 `2023-08-25T23:36:34Z`, filingDate `2023-08-28`).
- `companyfacts`의 값마다 `start`, `end`, `val`, `accn`, `fy`, `fp`, `form`, `filed`(날짜만), `frame`(달력 기간, 예: `CY2026Q3`, 없는 값도 있음)이 있다. 단위는 `units` 아래(예: `USD`).
- 같은 기간의 같은 항목이 여러 제출(`accn`)에 반복해 나온다(뒤 보고서의 비교 수치, 재작성).
- 같은 개념의 태그가 시기마다 다를 수 있다(예: 매출이 `Revenues` 또는 `RevenueFromContractWithCustomerExcludingAssessedTax`).
- 회계연도가 달력과 다를 수 있다(예: `fy` 2027 `fp` Q3의 `frame`이 `CY2026Q3`).

**Agent 해석**
- 공시의 이용 가능 시각은 `acceptanceDateTime`으로 정할 수 있다. 수치(XBRL)는 `accn`으로 그 제출의 `acceptanceDateTime`을 찾아 쓰고, 못 찾으면 `filed` 날짜의 끝(미국 동부 23:59:59)으로 두면 실제 접수보다 이르지 않다. (이 대체안은 SRS의 정의에 없어 설계에서 쓰지 않기로 함. 접수 시각을 못 찾은 값은 쓰지 않음, I-02 F-2)
- 같은 기간 값이 여럿이면 기준 시각 이전에 접수된 것 가운데 가장 늦은 것을 써야 시점 혼입(P3)이 없다.
- 기업 간 비교는 회계연도 차이 때문에 `frame` 기준이 필요하다. 지표마다 태그 대응표가 필요하다.

---

## R-07 SEC 원문·티커 목록 접근, 정정본 연결 (확인일 2026-12-12)

확인 방법: M1 타당성 평가(`docs/milestones/M1-feasibility.md`)가 근거 없음으로 지적한 (a)(b)(c)를 실제 요청으로 확인. User-Agent는 R-06과 같이 연락처 없이 프로젝트 이름만.

**확인된 사실**
- `www.sec.gov` 쪽 요청 두 건이 모두 HTTP 403이었다: 티커 목록 `https://www.sec.gov/files/company_tickers.json`, 공시 원문 `https://www.sec.gov/Archives/edgar/data/1045810/000104581026000021/nvda-20260125.htm`. 응답 쪽 제목은 "Request Rate Threshold Exceeded". 같은 시각 `data.sec.gov`의 `submissions` 세 건은 HTTP 200.
- 한 기업(CIK 0001045810)의 최신 10-K 원문(`primaryDocument`)은 `submissions`의 `size` 기준 11,461,765바이트다.
- (확인일 2026-12-13, 구현 첫 확인) 사람이 `.env`에 넣은 `SEC_USER_AGENT` 값(6자, `@` 없음. 값은 기록하지 않음)으로 보낸 요청: `data.sec.gov`의 `submissions` 1건은 HTTP 200, `www.sec.gov`의 티커 목록 2건(`Accept-Encoding` 있음·없음)은 HTTP 403. 연락처가 든 User-Agent와 비교한 요청은 아직 없다.
- (확인일 2026-12-13) 사람이 `SEC_USER_AGENT`를 이메일 주소가 든 값으로 고친 뒤 같은 코드로 보낸 요청: `www.sec.gov` 티커 목록 1건과 공시 원문 6건(NVDA·AMD의 10-K 1건 + 10-Q 2건씩) 모두 HTTP 200, `data.sec.gov`의 `submissions`·`companyfacts` 각 2건도 200. 같은 티커 목록 주소에서 403(연락처 없는 값)과 200(연락처 든 값)을 가른 차이는 User-Agent 값뿐이었다. 그래도 SEC가 403을 준 규칙을 밝힌 것은 아니다.
- `submissions`에는 정정본이 원본을 가리키는 필드가 없다. 표본 1건(CIK 0000002488): 10-K/A `0000002488-26-000021`과 원본 10-K `0000002488-26-000018`의 `reportDate`가 같다(2025-12-27). 다른 두 기업(CIK 0000050863, 0000804328)의 `recent`에는 정정본이 없었다.

**Agent 해석**
- 403의 원인은 확인하지 않았다. 응답 제목이 속도 제한이라, 연락처가 없어서인지 다른 이유인지 이 두 요청만으로는 가를 수 없다. R-02에서 지웠던 "선언하지 않으면 403" 문장과 어긋나지 않는 관찰이지만 그 문장을 확인한 것은 아니다. 연락처가 든 User-Agent로 같은 주소를 다시 요청해 보는 것을 구현 첫 확인 목록에 둔다(사람이 `.env`를 채운 뒤). (I-02 F-5로 사실 칸에서 옮김)
- 실제 모드의 SEC 수집(원문, 티커 목록)은 연락처가 든 User-Agent를 쓴다. SEC 안내(R-02)를 따르는 설정이고, 403의 원인으로 확인된 것은 아니다. 연락처는 사람이 `.env`의 `SEC_USER_AGENT`에 넣고, 없으면 실제 모드의 수집을 시작하지 않고 이유를 보인다. Agent는 사람의 연락처를 지어 넣지 않는다.
- 데모 스냅샷의 공시 원문 수집도 같은 조건이라, 사람이 `SEC_USER_AGENT`를 넣은 뒤에 할 수 있다.
- 정정본은 "같은 기업, 같은 양식(`/A`를 뗀 것), 같은 `reportDate`이고 정정본보다 먼저 접수된 원본"으로 연결한다. 표본이 1건이라 일반화는 확인되지 않았다.
- 원문이 10MB를 넘을 수 있어, 구간 분할은 HTML 구조에 기대지 말고 태그를 지운 본문을 문단·길이로 자르는 쪽이 안전하다.

---

## R-08 Claude API: 인용 응답 형식과 제약 (확인일 2026-12-12)

확인 방법: Claude Code에 들어 있는 `claude-api` 참고 자료(2026-11 기준 캐시)를 읽음. 공식 문서를 직접 열어 확인하지는 않았다.

**확인된 사실**
- `search_result` 블록은 사용자 메시지나 도구 결과 안에 넣는다. 인용은 응답의 텍스트 블록마다 `citations`로 붙고, `search_result`에서 온 인용의 위치 유형은 `search_result_location`이며 `cited_text`와 `source`가 있다.
- 문서 인용 기능은 구조화된 출력(`output_config.format`)과 함께 쓸 수 없다(400).
- 2026-10-21 API 버전부터, 사용자 메시지 안의 텍스트 블록에 비어 있지 않은 `citations`를 넣으면 400이다(Claude의 이전 답을 다시 보낼 때 주의).
- 현행 기본 모델 `claude-opus-5-5`(입력 100만 토큰당 $4, 출력 $20), `claude-sonnet-5-5`($2, $10). Opus 5.5는 생각 끄기가 안 되고 강도(`effort`) 기본값이 `medium`. 강제 도구 선택(`tool_choice` `any`/`tool`)은 400이라 `auto`와 지시로 유도한다.
- 거절은 HTTP 200에 `stop_reason`이 `refusal`이고 `stop_details`(분류 `category`, 설명 `explanation`)가 붙는다. 서버 측 대체 모델은 베타 `server-side-fallback-2026-07-01`과 요청의 `fallbacks`(모델 목록 또는 `"default"`)로 켜며, `claude-opus-5-5` 코드에 기본으로 넣으라고 적혀 있다. (I-02 F-7로 더함)
- `search_result`에서 온 인용에 대해 참고 자료가 보여 주는 필드는 `cited_text`와 `source`뿐이다. 구간 안 위치를 알려 주는 필드는 참고 자료에서 찾지 못했다. (I-02 F-4로 더함)

**Agent 해석**
- 설계 4절의 "주장 유형은 각 주장 앞의 유형 표시로 받는다"는 위 두 번째 사실 때문에 맞다.
- `cited_text`가 원문과 글자 그대로 같은지(공백·줄바꿈 포함)는 아직 확인하지 않았다. 사람의 Key로 받은 첫 실제 응답으로 확인한다. T-04c의 비교 규칙(Q-16)으로 판정할 수 없는 차이가 나오면 규칙을 고치지 않고 사람에게 다시 묻는다.
- 이 절의 사실은 공식 문서가 아니라 참고 자료에서 왔다. 모델 이름 `claude-opus-5-5`의 유효성, 인용 필드, 구조화된 출력과의 충돌, 강제 도구 선택 불가, 대체 모델 설정은 첫 실제 응답으로 확인하기 전까지 가정으로 다룬다(설계 7.2절, H-12).
- 구간 위치 필드를 기대하지 않고, `search_result`의 `source`를 구간마다 다르게 주어(원문 링크 + `#p=<passageId>`) 인용이 어느 구간에서 왔는지 정한다(설계 4절).

---

## R-09 `acceptanceDateTime`의 시간대 (확인일 2026-12-13)

확인 방법: I-02 3회차 Claude 참고 1은 이 값에 `Z`가 붙어 있지만 실제로는 미국 동부 시각일 수 있다고 했다. 이를 가리려고 R-06과 같은 기업(CIK 0001045810)의 `submissions`를 한 번 받아 `filings.recent` 1,002건의 `acceptanceDateTime`에 적힌 시(hour)를 셌다. User-Agent는 연락처도 프로젝트 이름도 없는 일반 이름을 썼고, 응답은 HTTP 200이었다.

**확인된 사실**
- 적힌 시(`Z` 기준)별 건수: 20시 362, 21시 237, 22시 139, 23시 72, 0시 82, 1시 27, 2시 10, 4시 1, 10~19시 합계 72. 3시와 5~9시는 0건.
- 이 기업의 10-Q·10-K 24건 가운데 19건은 20:17~21:48(`Z`)에 접수됐다. 나머지 5건은 22:03, 22:23, 23:36, 00:33, 02:16이다.

**Agent 해석**
- `Z`를 UTC로 읽으면 접수는 미국 동부 시각 대략 05시~22시에 있고, 그 밖의 시간에는 1건뿐이다. 10-Q·10-K는 동부 시각 15~17시대(장 마감 무렵과 그 뒤)에 몰린다. 업무 시간에 받는 제출 시스템과 맞는다.
- 동부 시각으로 읽으면 자정~새벽 3시 전에 119건이 접수되고 3~9시에는 1건뿐이라, 업무 시간과 맞지 않는다.
- 그래서 `Z`를 UTC로 읽는 SRS 1.4·FR-03을 그대로 둔다. SEC 문서로 확인한 것은 아니다. 사람이 `.env`를 채운 뒤 EDGAR 공시 색인 화면에 보이는 접수 시각(동부 시각)과 한 건을 대조하는 것을 R-07의 403 재확인과 함께 구현 첫 확인 목록에 둔다.

## R-10 M2 스택: Next.js·OpenUI·PostgreSQL 판과 OpenUI 렌더러 위험 확인 (확인일 2026-12-13)

확인 방법: npm 레지스트리의 최신 판, PostgreSQL 공식 문서(현재 판 19, 12.3 "Controlling Text Search"), Docker Hub의 `postgres` 공식 이미지 태그를 조회했다. 저장소 밖 임시 폴더에 빈 Next.js 앱을 만들어 OpenUI 렌더러에 고정 프로그램 세 개를 넣고 `next build`와 `next start`로 화면을 열었다 (C-05, M2 계획 R-5). Context7 문서 조회는 월 한도 초과로 쓰지 못했다.

**확인된 사실**
- 판(npm, 2026-12-13): `next` 16.5.1, `react` 19.3.1, `@openuidev/react-lang` 1.3.0, `@openuidev/react-ui` 0.20.3, `@openuidev/react-headless` 0.20.3, `@openuidev/lang-core` 1.3.0, `@openuidev/browser-bundle` 0.2.4. 모두 MIT. `react-lang`은 peer로 `zod` ^3.25 또는 ^4를 요구한다 (설치된 것은 `zod` 4.6.7).
- `react-headless`는 채팅 상태와 스트림 어댑터(OpenAI, Vercel AI SDK, AG-UI 등)를 담는다. `react-ui`는 그 위의 화면 구성요소다.
- PostgreSQL 19 문서에 `websearch_to_tsquery`, `ts_rank_cd`, `ts_headline`이 있다. Docker Hub `postgres` 태그에 15·16·17 계열 alpine 이미지가 있다(조회한 12개 안).
- 렌더러 시험 (Next.js 16.5.1, `"use client"` 페이지, 구성요소 셋 Panel·Table·Claim을 `defineComponent`·`createLibrary`로 정의):
  1. 정상 프로그램: 표와 주장이 그려짐. `next build` 정적 생성 통과.
  2. 없는 구성요소(`Bogus`)와 닫히지 않은 괄호: 페이지는 그대로 살아 있고, `onError`로 `{"source":"parser","code":"unknown-component",...}`가 왔다. 닫히지 않은 표는 괄호를 닫은 것으로 보고 그렸다.
  3. 내장 함수: `@Sum([1, 2, 3])`을 넣은 프로그램은 표에 `6`을 그렸다. 프로그램 안의 식이 브라우저에서 계산된다.

**Agent 해석**
- D-48의 브라우저 번들 방식은 Next.js에서는 `@openuidev/react-lang` npm 패키지로 바꾼다. 렌더러가 Next.js 16에서 동작하는 것은 확인했다 (M2 계획 R-5의 "렌더러가 동작하는가"는 해소).
- 3이 새 위험이다. OpenUI Lang은 사칙연산과 `@Sum`·`@Avg` 같은 내장 함수를 갖고 있어서, Claude가 쓴 프로그램이 계산 기록에 없는 수를 브라우저에서 만들 수 있다. 화면에 보이는 수가 검사기를 거치지 않으므로 T-11c(G4)를 깬다. 설계에서 막아야 한다: 수치는 구성요소가 계산 기록 ID로만 받게 하고, 서버가 프로그램 안의 식·내장 함수를 거부하거나, 화면에 내기 전에 서버가 프로그램을 해석해 값을 대조한다. 어느 쪽인지는 설계(design.md M2 절)에서 정한다.
- 2에서 닫히지 않은 괄호를 고쳐 그리는 것은 스트리밍 중 일부만 온 프로그램을 그리려는 동작이다. 완성된 답만 보내는 설계(M2 계획 R-4 추천)에서는 해석 오류를 `onError`로 받아 생성형 UI만 빼고 주장 카드는 남기면 된다 (T-11d).

## R-11 M1 검색(SQLite FTS5)과 PostgreSQL 내장 전문 검색 비교 (확인일 2026-12-13)

확인 방법: 저장소 밖 임시 스크립트로, M1 시험 도구(`tests/support/fakes.py`)를 써서 시험용 기업 TST(오라클 고정 자료 3개 문서)와 데모 기업 NVDA·AMD(`demo/sec/`, 구간 1,313개)를 M1 앱에 등록해 SQLite를 만들었다. 같은 구간을 임시 PostgreSQL 컨테이너(`postgres:19-alpine`, PostgreSQL 19.0)에 넣고 `to_tsvector('english', text)` 생성 열과 GIN 색인을 만들었다. M1 검색(`app/search.py`, BM25, 기업마다 상위 6개)과 PostgreSQL 검색(`websearch_to_tsquery('english', 단어 or 단어 ...)`, 같은 불용어·기준 시각·상태 조건, 상위 6개)의 결과를 질의마다 비교했다. 질의는 오라클 시험이 쓰는 셋("quarter", "second quarter record", "revenue")과 데모 질문 3개의 검색어다. 이 PC의 5432번대 포트 하나는 다른 프로젝트의 컨테이너가 쓰고 있어 다른 포트를 썼다.

**확인된 사실**
- 오라클 고정 자료(TST): 네 질의 모두 두 검색이 찾은 구간 집합이 같다(2~3개 전부). "quarter"는 1위 순서만 다르다. 오라클 시험은 찾은 문서 집합을 본다.
- 데모 자료: PostgreSQL이 질의에 맞는다고 본 구간은 기업마다 369~503개다. 상위 6개가 M1과 겹친 수(데모 질의 4개 × 기업, 24칸 중)는 순위 함수에 따라 다르다: `ts_rank_cd` 6, `ts_rank_cd(…,1)` 8, `ts_rank_cd(…,2)` 5, `ts_rank` 16, `ts_rank(…,1)` 14, `ts_rank(…,2)` 7, `ts_rank(…,8)` 7.

**Agent 해석**
- M1 오라클은 찾은 집합이 같아서 저장소를 바꿔도 깨지지 않을 것으로 본다. 구현 뒤 시험 전체로 확인한다 (M2-K3).
- 실제 공시에서는 순위가 M1과 다르다. PostgreSQL 순위 함수에는 BM25의 역문서 빈도(드문 단어에 더 큰 무게)가 없기 때문으로 본다. M1과 가장 가까운 것은 기본 `ts_rank`(16/24)라서 순위는 `ts_rank`로 한다 (D-61). 어느 쪽이 더 좋은 근거를 찾는지는 재지 않았다. 데모 답은 D-51 때문에 어차피 다시 녹화한다.
- 공시 구간 검색 정확도를 M1과 같게 하려면 PostgreSQL로 후보를 거른 뒤 앱이 BM25로 다시 순위를 매기는 방법이 있다. 이번 반복에서는 하지 않는다.
- 합격선 확인 (M2 타당성 평가 추천 6): 데모 질문 3개 × 녹화 기준 시각 3개 × 기업, 12개 조합 모두 PostgreSQL 검색이 구간을 찾았다(조합마다 251~503개). 그래서 근거 0건 관문 때문에 데모가 깨지지 않는다. 질의는 낱말을 `or`로 이어 `websearch_to_tsquery`에 넣었다(아래 R-12의 AND 의미 때문).

## R-12 PostgreSQL·Next.js 문서에서 확인한 이전 함정 (확인일 2026-12-13)

M2 타당성 평가(`docs/milestones/M2-feasibility.md`)가 짚은 외부 사실을 공식 문서에서 다시 확인했다.

**확인된 사실**
- PostgreSQL 19 문서 12.3: `websearch_to_tsquery`는 따옴표 없는 글을 `&`(AND)로 이은 낱말로 바꾼다(`plainto_tsquery`처럼). OR는 낱말 `or`로 쓴다.
- PostgreSQL 19 문서 8.1: `real`은 4바이트, 10진 6자리 정밀도다. `double precision`은 8바이트, 15자리다.
- PostgreSQL 19 문서 부록 C: `END`는 PostgreSQL에서 예약어다.
- nextjs.org/telemetry: Next.js는 익명 사용 통계를 모으고, 환경 변수 `NEXT_TELEMETRY_DISABLED=1`로 끌 수 있다.

**Agent 해석**
- M1 표 `facts.val`과 `calc_records.result`는 SQLite `REAL`(8바이트)이다. PostgreSQL `real`로 옮기면 600억 단위 XBRL 값의 자릿수가 바뀌므로 `double precision`으로 옮긴다. 열 이름 `end`는 다른 이름으로 바꾼다. 설계 M2 절에 이전 규칙으로 적는다.
- 데모 모드의 외부 요청 0건(T-09b)을 지키려면 `web` 컨테이너와 빌드에 `NEXT_TELEMETRY_DISABLED=1`을 둔다.

## R-13 Next.js Route Handler로 넘기기, Node 연결 감시, Compose 문법 (확인일 2026-12-14)

I-04 1회차 지적(Claude F-5, Codex F-1, Claude F-6)을 처리하려고 확인했다. 실험은 저장소 밖 임시 폴더에서 했고 제품 코드와 Claude 호출은 없다.

**실험으로 확인한 사실** (Next.js 16.5.1, Node v24, Windows 11)
- `app/api/[...path]/route.ts` 하나가 요청마다 `process.env.API_ORIGIN`을 읽어 같은 경로·쿼리·본문으로 `fetch`하고 `new Response(upstream.body, …)`로 돌려주게 했다. `API_ORIGIN` 없이 `next build`한 뒤 `next start` 때만 주었더니, `GET /api/status?x=1`과 `POST`(본문 포함)가 가짜 api에 그대로 닿았다. 빌드 결과에 주소가 박히지 않는다.
- 가짜 api가 NDJSON 네 줄을 1초 간격으로 흘릴 때 `web`을 거쳐 받은 시각: 0.02초, 1.02초, 2.02초, 3.02초. Route Handler가 응답을 모으지 않고 넘긴다. `content-type: application/x-ndjson`도 그대로.
- `NODE_OPTIONS=--import`로 `net.Socket.prototype.connect`를 감싼 모듈(localhost 밖이면 막고 파일에 기록)을 싣고 `next start`를 띄웠다. 서버 코드가 문서용 주소 `203.0.113.1`에 `fetch`하자 막히고(`net-guard: blocked 203.0.113.1:80`) 기록 1줄이 남았다. 같은 서버의 localhost 넘김은 그대로 됐다.

**문서로 확인한 사실** (docs.docker.com, 2026-12-14, 하위 Agent가 읽고 짧게 인용)
- Compose `env_file`은 목록 원소를 `path`·`required`를 가진 매핑으로 쓸 수 있고, `required`의 기본값은 `true`, `false`면 파일이 없을 때 Compose가 그 항목을 조용히 건너뛴다 (reference/compose-file/container-spec). `required`가 들어온 Compose 판은 그 쪽에 적혀 있지 않다. 이 PC는 Compose v5.6.1.
- `depends_on`의 긴 문법 `condition: service_healthy`는 의존 서비스가 healthcheck로 healthy가 된 뒤 시작한다. 짧은 문법은 기다리지 않는다 (reference/compose-file/workload-spec).
- `healthcheck`의 `test`는 목록이면 첫 원소가 `NONE`·`CMD`·`CMD-SHELL`이고, `interval`·`timeout`·`start_period`는 기간 값, `retries`는 예시에 있다 (workload-spec).
- 빌드 클라이언트는 빌드 맥락 맨 위의 `.dockerignore`를 읽어 맞는 파일을 맥락에서 뺀다. 이 문서에 `.gitignore`는 나오지 않는다 (build/concepts/context).

**Agent 해석**
- `rewrites` 대신 Route Handler 하나로 넘기면 "주소를 실행 때 읽는가"와 "흐름을 모으는가" 두 물음이 함께 풀린다. 화면 시험은 무작위 포트의 api를 `API_ORIGIN`으로 줄 수 있다 (설계 10.4·10.8).
- `web` 서버의 바깥 연결 0건(T-09b M2)은 이 감시 모듈로 잴 수 있다. 감시 모듈은 기대 결과를 담지 않는 측정 도구라 `tests/support/`에 둔다.
- `.gitignore`가 빌드 맥락을 막는다는 근거가 없으므로 `.dockerignore`를 따로 둔다.
