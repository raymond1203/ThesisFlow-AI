# E-02 C-01 완료 확인 (기획~명세·설계 기준선)

commit: 077a86f   tree: clean (`git status --porcelain` 0줄)
contract: C-01   requirements: FR-01~FR-11, NFR-01~NFR-09, IF-01~IF-05 (문서 수준의 확인)
command: `py -3 docs/evidence/E-02/check_c01.py` (저장소 루트에서)
exit: 0   result: C-01 Done when 6개 모두 충족
artifacts: `docs/evidence/E-02/check_c01.py`(검사 스크립트), `docs/evidence/E-02/check-output.txt`(출력 원문, 색 코드만 지움)
date: 2026-12-13 (KST), Claude Code (S-03)

## 확인한 것

| C-01 Done when | 결과 | 근거 (출력의 `[DWn]`) |
|---|---|---|
| 1. 문제 정의서를 사람이 확정함 | 충족 | 문제 정의서 머리 "v1.0 (2026-12-12 사람 확정, D-34)". D-34의 정한 사람은 `사람` (`[DW1]`) |
| 2. 하네스 미결 H-01~H-07 결정 | 충족 | `docs/harness-design.md` 13절 제목 "H-01은 D-16, H-02~H-07은 D-37로 모두 결정됨" (`[DW2]`) |
| 3. SRS v1.0: 모든 요구에 ID와 판정 기준, v0 요구는 유지·수정·제외로 표시 | 충족 | FR-01~FR-11마다 판정 기준 줄이 2~6개. NFR·IF는 판정 기준 칸이 모두 채워져 있고, NFR-04만 `—`인데 `제외`된 요구다(까닭: 기관 권한은 다음 반복, Key 보호는 NFR-09). SRS 5절의 v0 행 20개가 모두 유지·수정·제외·신규로 표시됨 (`[DW3]`) |
| 4. 분석 모델·설계가 요구 ID로 추적됨 (`docs/design.md`) | 충족 | 유스케이스·클래스·상태·아키텍처·시퀀스·데이터·인터페이스·시험 절이 있고, 요구 ID 25개가 모두 나온다. 처음 돌렸을 때(커밋 `8fd88f4`)는 NFR-04·NFR-06·NFR-08이 없었다. NFR-06·NFR-08은 8절이 내용을 다루고 있어 ID만 적었고, NFR-04는 제외된 요구라고 밝혔다(커밋 `077a86f`) (`[DW4]`) |
| 5. 새 세션 Inspection 원문이 `docs/inspection/`에 있고 지적 처리 결과가 기록됨 | 충족 | I-02 1~3회차 보고서 6개(Claude 새 세션 3개, Codex 3회)와 처리 표 3개. 3회차 지적까지 모두 처리했고, 판정 기준에 닿는 처리는 사람이 승인함(D-39, D-40, D-41) (`[DW5]`) |
| 6. 사람이 단계 전환을 결정함 | 충족 | 이 커밋의 `.claude/harness.json`이 `phase: build`. D-42(정한 사람: 사람), 사람이 직접 파일을 고침 (`[DW6]`) |

함께 돌린 검사 (`[checks]`)
- 하네스 시험 `py -3 -m unittest discover -s .claude/hooks/tests`: 32개 OK
- `py -3 .claude/hooks/harness.py scan-tree`: 저장소 검사 통과
- `gitleaks git`: 커밋 27개, 비밀값 0건
- 모든 커밋 메시지의 AI 작성자 표기: 0건
- `app/`, `frontend/`, `src/`, `tests/`의 추적 파일: 0개 (단계는 바뀌었지만 제품 코드는 아직 없음)

## 확인하지 않은 것

- 판정 기준이 실제로 통과·실패를 가를 수 있는지는 이 스크립트가 보지 않는다. 스크립트는 판정 기준 줄과 칸이 있는지만 센다. 그 질은 Inspection I-02가 봤다.
- 설계 추적은 요구 ID가 문서에 나오는지만 셌다. 설계 요소마다 붙은 ID가 맞는지는 Inspection(1회차 Codex F-1 처리)에 기댄다.
- 문제 정의서의 "사람 확정"은 문서 머리와 D-34 기록으로만 확인했다. 사람의 지시 원문은 로컬 기록에 있다.
- 네트워크로 확인해야 하는 가정은 확인하지 않았다: SEC 403의 원인(R-07), Claude 인용 응답 형식과 모델 이름(R-08), 접수 시각을 SEC 화면과 대조하는 일(R-09). 사람이 `.env`를 채운 뒤 첫 실제 호출 때 확인한다.
- 이 커밋들은 push하지 않아 공개 저장소에는 아직 없다. 공개·clone 실행(A-01, NFR-08)은 C-02에서 확인한다.
