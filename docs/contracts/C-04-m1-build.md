# C-04 M1 구현 — 출처 달린 답과 수치 비교
status: 열림
opened: 2026-12-13
owner: Agent (Claude Code) / 사람 (승인·Key·실제 호출 허락)
approved_by: 사람 (D-43)
links: FR-02, FR-03, FR-04, FR-05, FR-09, FR-10, IF-01, IF-02, IF-03, IF-04, NFR-03, NFR-07, NFR-08, NFR-09, D-37, D-38, D-39, D-40, D-41, D-42, D-43, D-44
oracle_edit: no

## Goal
M1 계획(`docs/milestones/M1-plan.md` 5절)의 범위를 구현한다. 티커로 SEC 공시를 받아 기준 시각 이전 자료만으로 출처가 달린 답과 코드로 계산한 수치 비교를 보여 주고, Key가 없어도 데모 모드로 끝까지 돈다.

## Done when
- M1-K1~M1-K12(`docs/milestones/M1-plan.md` 5.3)마다 판정 결과가 증빙 `docs/evidence/E-03-*`에 있다. 자동으로 가를 수 있는 기준은 `tests/oracle/`의 시험으로 확인한다: `uv run pytest -q` 종료 코드 0
- 오라클 시험은 SRS 판정 기준 문장에서 뽑았고, 파일 머리에 요구 ID와 기준 출처(T-xx)가 있다 (`spec-oracle`)
- README만 보고 설치·실행할 수 있고(Key 없으면 데모 모드), 실행 화면 캡처가 1장 이상 있다 (M1-K1, M1-K9는 push 승인 뒤)
- 추적표 `docs/trace.md`의 M1 요구 행에 구현 파일·확인 방법·증빙이 적혀 있다
- `docs/milestones/M1-result.md`(실습 과제 2 양식, 검사기가 지운 인용 수·바꾼 수치 수 포함)가 있다
- M1 끝 Inspection(I-03, Claude 새 세션 + Codex, D-37 H-02) 원문과 처리 결과가 `docs/inspection/`에 있다

## Not allowed
- M1 계획 5.2의 제외 범위(사용자 전환, 가설 검토, 검토·승인, 출력, 생성형 UI, 정정본 연결, 8-K 등) 구현
- 오라클을 구현에 맞춰 고치기 (`oracle_edit: no`. 처음 쓰는 동안만 `approved`였음, D-44)
- 사람이 허락한 수를 넘는 Claude 실제 호출: 데모 녹화 9회(D-39, 다시 하는 호출 포함), 실제 모드 시험 10회(D-43, 다시 하는 호출 포함). 넘으면 멈추고 묻는다
- Key·`SEC_USER_AGENT` 값·개인 정보를 코드·로그·커밋·증빙에 넣기, `.env`를 읽거나 쓰기 (앱이 실행 중에 읽는 것은 제외)
- 사람의 연락처를 지어 넣기, 사람 승인 없는 push

## Evidence
- E-03 (`docs/evidence/E-03-m1-check.md`): 커밋 `027584c`에서 M1-K1~K8·K10~K12 충족, M1-K9는 push 승인 뒤. M1 결과 `docs/milestones/M1-result.md`. I-03 처리 뒤 닫음

## 변경 이력
- 2026-12-13: Agent가 제안 (C-01 완료 뒤, D-42)
- 2026-12-13: 사람이 승인, 실제 모드 시험 Claude 호출 10회 허락 (D-43)
- 2026-12-13: 하네스가 `tests/oracle/`의 새 파일도 막아, 오라클을 처음 쓰는 동안만 `oracle_edit: approved` (D-44)
- 2026-12-13: 오라클 시험을 커밋(d174eaf)하고 `oracle_edit: no`로 되돌림. 판정 규칙·고정 자료는 `tests/oracle/`, 측정 도구(가짜 SEC·가짜 Claude·네트워크 차단)는 `tests/support/` (설계 8절)
- 2026-12-13: M1은 계획대로 입력 폼 화면으로 마감한다. 사람이 M1 화면을 보고 채팅창을 원래 의도로 짚어, 채팅창·OpenUI는 C-04를 닫은 뒤 여는 M2 Contract에서 한다 (D-46, D-47, D-48). Done when은 바꾸지 않음
