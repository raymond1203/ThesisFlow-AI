# C-05 M2 기획~설계 — 나선형 2회전의 목표 설정·위험 분석
status: 완료
opened: 2026-12-13
owner: Agent (Claude Code: 초안·조사·위험 확인) / 사람 (결정·승인)
approved_by: 사람 (D-55)
links: D-09, D-32, D-46, D-47, D-48, D-49, D-50, D-51, D-52, D-53, D-55, D-56, D-57, D-62, D-63, D-64, D-65, C-02 (A-15, A-16)
oracle_edit: no

## Goal
M2를 구현하기 전에 나선형 2회전의 기획(목표 설정·위험 분석)부터 명세·설계까지 사람과 함께 다시 밟는다. 바뀐 것은 세 가지다: 화면을 채팅창과 생성형 UI로(D-46, D-48), 화면 스택을 Next.js로(D-52), DB를 PostgreSQL로(D-53. D-62로 M2는 SQLite + FTS5를 그대로 쓰고 PostgreSQL 이전은 다음 반복). 끝나면 M2 구현 Contract(C-06)를 제안할 수 있는 상태가 된다.

## Done when
- `docs/milestones/M2-plan.md`가 실습 과제 1 양식(Tool 소개 / Motivation / 아키텍처 이미지 / LLM Agents를 이용한 타당성 평가 / 마일스톤 기준)으로 있고, 나선형 2단계인 위험 분석 표(위험·가능성·영향·대응·잔여 위험)와 일정이 들어 있다. M2 확인 기준(M2-K*)은 모두 명령·시험·관찰로 통과/실패를 가를 수 있는 문장이다
- 타당성 평가는 이 계획을 쓴 세션과 맥락을 나누지 않은 별도 Agent의 출력 원문이 `docs/milestones/M2-feasibility.md`에 있고, 계획에 반영 표가 있다
- `docs/srs.md`: IF-01(채팅창), FR-12, FR-11, FR-06, NFR-01, NFR-06, NFR-08(실행 방식이 바뀌면)에 판정 기준이 있다. 바뀐 요구는 이전 문장을 변경 이력에 남긴다
- `docs/design.md`에 M2 절이 있다: 3계층 배치(화면·처리 로직·데이터), 배치 다이어그램과 기술 환경 명세(Ch9), 데이터 설계(대화 표)와 공시 구간 검색 방식(D-62로 M1의 SQLite FTS5 유지), 채팅 API와 응답 방식(스트리밍 여부), OpenUI를 Next.js에 넣는 방식, 각 요소의 요구 ID
- `docs/trace.md`에서 바뀐 요구의 행이 갱신되어 있다
- 새 세션 Inspection(I-04, Claude 새 세션 + Codex, D-37 H-02, 1회차만 D-64) 원문과 처리 결과가 `docs/inspection/`에 있다
- 사람이 계획·명세·설계를 승인하고(D-xx), M2 구현 Contract(C-06)가 제안되어 있다

## Not allowed
- 제품 코드(`app/`, `frontend/`) 변경. 위험 확인을 위한 시험 코드는 저장소 밖 임시 폴더에서만 돌리고, 결과만 조사 기록(`docs/research.md`)에 출처·확인일과 함께 남긴다
- Claude 실제 호출 (M2 호출 25회는 C-06에서 씀, D-50)
- 기존 요구를 표시 없이 지우기, 오라클(`tests/oracle/`) 고치기
- 확인하지 않은 라이브러리 사용법을 명세·설계에 쓰기 (Next.js·PostgreSQL·OpenUI는 현재 문서로 확인하고 확인일을 붙인다)
- 사람 승인 없는 push, 외부 게시

## Evidence
- Done when 1 (계획·위험 분석·판정 가능한 M2-K): `docs/milestones/M2-plan.md` (실습 1 양식, 위험 표 R-1~R-16, 일정과 절단선, M2-K1~K15). 판정 가능성은 I-04에서 검토하고 고침
- Done when 2 (별도 Agent 타당성 평가 원문과 반영 표): `docs/milestones/M2-feasibility.md`, 계획 5절 반영 표
- Done when 3 (SRS 판정 기준과 이전 문장): `docs/srs.md` v1.1, 7.6절 표와 변경 이력의 바꾸기 전 문장
- Done when 4 (설계 M2 절): `docs/design.md` 10절(배치 다이어그램·기술 환경 명세·대화 표·채팅 API와 NDJSON 흐름·OpenUI 부분 문법·Compose·시험 설계). 외부 사용법은 research R-10~R-13에 출처·확인일
- Done when 5 (추적표): `docs/trace.md`의 FR-02, FR-06, FR-09, FR-11, FR-12, NFR-01, NFR-06, NFR-08, NFR-09, IF-01, IF-03 행
- Done when 6 (I-04): `docs/inspection/I-04-brief.md`, `I-04-R1-codex.md`, `I-04-R1-claude.md`, `I-04-R1-response.md`. 1회차로 닫음 (D-64)
- Done when 7 (사람 승인, C-06 제안): D-67(계획·명세·설계 승인), D-68(C-06 승인). `docs/contracts/C-06-m2-build.md`
- 제품 코드 변경 없음: `git diff --stat c6a720e..HEAD -- app/ tests/ frontend/` 빈 출력

## 변경 이력
- 2026-12-13: Agent가 제안. D-50은 M2 Contract를 하나로 보았으나, D-52·D-53으로 스택이 바뀌어 기획~설계(C-05)와 구현(C-06)을 나눈다. D-51의 "M2 Contract(C-05)의 `oracle_edit` 승인"은 구현 Contract인 C-06을 가리키게 된다
- 2026-12-13: 사람이 승인해 열림 (D-55). 실행 방식 Docker Compose(D-56), 범위는 D-49 유지·밀리면 FR-06부터 뺌(D-57)
- 2026-12-14: 사람 결정 D-62~D-65를 반영. 데이터 설계 문장을 PostgreSQL에서 대화 표·SQLite FTS5 유지로 고치고(D-62), I-04는 1회차만(D-64)
- 2026-12-14: Goal의 DB 문장을 D-62에 맞춤 (I-04 Codex F-4)
- 2026-12-14: 사람이 계획·명세·설계를 승인해 완료 (D-67)
