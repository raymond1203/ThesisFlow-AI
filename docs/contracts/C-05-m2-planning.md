# C-05 M2 기획~설계 — 나선형 2회전의 목표 설정·위험 분석
status: 열림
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
- (완료 시)

## 변경 이력
- 2026-12-13: Agent가 제안. D-50은 M2 Contract를 하나로 보았으나, D-52·D-53으로 스택이 바뀌어 기획~설계(C-05)와 구현(C-06)을 나눈다. D-51의 "M2 Contract(C-05)의 `oracle_edit` 승인"은 구현 Contract인 C-06을 가리키게 된다
- 2026-12-13: 사람이 승인해 열림 (D-55). 실행 방식 Docker Compose(D-56), 범위는 D-49 유지·밀리면 FR-06부터 뺌(D-57)
- 2026-12-14: 사람 결정 D-62~D-65를 반영. 데이터 설계 문장을 PostgreSQL에서 대화 표·SQLite FTS5 유지로 고치고(D-62), I-04는 1회차만(D-64)
- 2026-12-14: Goal의 DB 문장을 D-62에 맞춤 (I-04 Codex F-4)
