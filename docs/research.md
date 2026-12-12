# 조사 기록 (Research)

조사한 내용, 출처, 확인일을 남긴다. **확인된 사실**과 **Agent의 해석·제안**을 구분한다.

---

## R-01 벤치마크: LinqAlpha (확인일 2026-12-12)

**확인된 사실**
- 기관 투자자(헤지펀드, 자산운용사, 투자은행)용 AI 투자 리서치 플랫폼. 멀티 에이전트 구조로 실적발표 콜, 공시, 브로커 리포트에서 인사이트를 추출한다고 소개함.
  - https://defunct.fintechfestival.sg/sponsors/linqalpha
- 공식 홈페이지가 밝힌 모듈 5개: Market Signal Monitoring(실시간 알림 대시보드), Company Screening(재무 기준 필터링), Fundamental Analysis(AI 기반 재무 인사이트), Sentiment & Trend Tracking, Competitive Landscape Analysis(경쟁사 비교).
  - https://www.linqalpha.com/
- 홈페이지 보안 항목: 데이터 비보존(Zero Data Retention), 전송·저장 암호화, 데이터 접근 감사 로그, 토큰 기반 API 게이트웨이, MFA.
  - https://www.linqalpha.com/
- 재무 데이터 분석에서 수치 환각(numerical hallucination)을 다루는 것을 내세움.
  - https://tracxn.com/d/companies/linqalpha/__J0YFmYO6eOoJbBjY2hr1-OblBhOvY8Fn97AhHyp_YgI
- 2026년 7월 Series A 2,200만 달러 투자 유치. 각 기관의 투자 프레임워크를 학습하는 전문 AI 에이전트를 내세움.
  - https://www.techstars.com/blog/startup-spotlight/linqalpha-raises-dollar22m-to-build-the-intelligence-layer-for-public-markets

**Agent 해석**
- 홈페이지에는 출처 표시·검증 기능에 대한 설명이 없음. 기획 v0가 차별점으로 잡은 "주장별 출처 연결, 분석 기준일 통제, 사람 승인"은 여전히 차별점으로 쓸 수 있음.
- 모듈 5개 중 이번 회전에서 현실적인 것은 Fundamental Analysis(질의응답·분석 초안)와 Competitive Landscape(경쟁사 수치 비교). 시그널 모니터링·센티먼트는 실시간 데이터와 상시 운영이 필요해 후속 회전 후보.

---

## R-02 데이터: SEC EDGAR 공개 API (확인일 2026-12-12)

**확인된 사실**
- `data.sec.gov`의 REST API는 인증·API Key가 필요 없음. 기업별 제출 이력(submissions)과 재무제표에서 추출한 XBRL 데이터(10-Q, 10-K, 8-K, 20-F 등)를 JSON으로 제공. 제출이 배포되는 대로 실시간 갱신.
  - https://sec.gov/page/edgar-application-programming-interfaces-old
  - https://www.sec.gov/search-filings/edgar-application-programming-interfaces
- 제출 이력: `https://data.sec.gov/submissions/CIK##########.json` (CIK는 10자리, 앞자리 0 포함).
- 공정 접근 정책: 초당 최대 10회 요청. User-Agent 헤더에 회사명·연락처 이메일을 선언해야 함. 선언하지 않으면 403으로 막힘.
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
- Search result 콘텐츠 블록: 직접 가져온 자료를 넘기면 Claude가 출처(source, title)를 붙여 인용함. RAG 애플리케이션용. 정식 Messages API 기능이며 별도 베타 헤더 불필요. Claude Haiku 3을 제외한 현행 모델이 지원.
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

**Agent 해석**
- 재무제표 수치는 SEC로 충분함. 주가가 필요한 지표(PER 등)를 넣을지는 범위 결정 사항(2단계).
