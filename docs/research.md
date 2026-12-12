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
