# I-04 1회차 보고서 — Codex (원문 보관)

- 수행: 2026-12-14, Codex CLI 0.167.0-alpha.3.2, 모델 `gpt-6-luna`(추론 강도 max), `codex exec -s read-only`
- 대상: 별도 worktree(`../inspect-I-04-codex`, 커밋 `87d0018`). 지시서 `docs/inspection/I-04-brief.md`. 끝난 뒤 worktree `git status --porcelain` 0줄
- 아래 구분선 밑은 Codex의 마지막 메시지(`-o`로 저장) 그대로다. 바꾼 것은 하나: 링크 주소의 로컬 절대 경로(학교·과목 이름이 든 폴더 이름)를 저장소 상대 경로로 바꿨다 (14곳). 처리 결과는 `I-04-R1-response.md`에 있다.

---

# I-04 1회차 검토 보고서 — Codex

| C-05 Done when | 판정 |
|---|---|
| 1. M2 계획과 K 기준의 판정 가능성 | 미충족 (F-1) |
| 2. 별도 Agent 타당성 평가 원문과 반영 표 | 충족 |
| 3. SRS 판정 기준 | 미충족 (F-2) |
| 4. M2 설계와 요구 ID 연결 | 미충족 (F-3) |
| 5. 요구사항 추적표 갱신 | 충족 |

### F-1: 데모 모드의 외부 요청 0건을 `web` 서버에서 판정할 수 없음
- 심각도: 중간 / 범주: ①
- 위치: [M2-plan.md:150](docs/milestones/M2-plan.md:150), [srs.md:117](docs/srs.md:117)
- 근거: 기준은 데모 모드에서 “외부 요청 0건”을 요구하지만, `web` 서버 쪽 요청은 재지 않고 `NEXT_TELEMETRY_DISABLED=1`만 확인한다. 이 설정은 Next.js 텔레메트리만 끄므로 `web`의 외부 연결이 없다는 판정 근거가 되지 않는다.
- 재현: M2-K2의 측정 항목과 T-09b를 대조한다. 두 기준 모두 `web` 서버의 외부 연결을 관찰하지 않는다.
- 최소 수정: `web`의 외부 연결을 차단하거나 실제 송신을 측정하는 확인 방법을 추가하고, 차단 상태에서도 내부 `api` 연결과 데모 시나리오가 동작하는지 판정한다.

### F-2: 채팅 경로의 형식 오류 재시도 기준이 빠짐
- 심각도: 중간 / 범주: ③
- 위치: [srs.md:170](docs/srs.md:170), [M2-plan.md:163](docs/milestones/M2-plan.md:163), [design.md:388](docs/design.md:388)
- 근거: IF-03의 기존 규칙은 거절·시간 초과·형식 오류를 모두 1회 재시도하도록 한다. 설계도 세 경우를 적었지만, SRS의 M2 판정 기준과 M2-K15는 거절·시간 초과만 주입한다.
- 재현: IF-03의 공통 규칙과 M2 판정 문장, M2-K15를 비교한다.
- 최소 수정: M2 판정 기준과 K15에 형식 오류 주입을 추가하고, 재시도 뒤 실패 안내·답 저장 0건을 확인한다.

### F-3: M1 화면·API 보존 기준이 Compose 경로에서 검증되지 않음
- 심각도: 중간 / 범주: ①
- 위치: [M2-plan.md:127](docs/milestones/M2-plan.md:127), [design.md:340](docs/design.md:340), [design.md:341](docs/design.md:341), [design.md:446](docs/design.md:446)
- 근거: 계획은 M1 화면과 API를 유지한다고 하지만 Compose에서 호스트에 공개되는 것은 `web`뿐이고, Next.js의 `/`는 M2 화면이다. API 컨테이너의 `/`는 호스트에서 직접 접근할 수 없다. 기존 화면 시험은 FastAPI 앱을 직접 만들며, 계획된 새 화면 시험 항목도 M1 API 프록시 경로를 확인하지 않는다.
- 재현: 기본 Compose 접속점인 `http://localhost:3000/`와 M1 API 오라클의 직접 앱 호출을 비교한다. 예: [test_screen.py:72](tests/oracle/test_screen.py:72), [test_real_mode.py:56](tests/oracle/test_real_mode.py:56).
- 최소 수정: M1 화면을 코드·시험에만 보존하는지 사용자 경로로도 제공하는지 명시한다. M1 API는 `web` 프록시를 통하는 스모크 시험을 추가한다.

### F-4: C-05 목표에 PostgreSQL 이전이 아직 포함되어 있음
- 심각도: 중간 / 범주: ④
- 위치: [C-05-m2-planning.md:10](docs/contracts/C-05-m2-planning.md:10), [decisions.md:71](docs/decisions.md:71), [M2-plan.md:27](docs/milestones/M2-plan.md:27)
- 근거: C-05 목표는 DB를 PostgreSQL로 바꾼다고 적지만, D-62는 SQLite + FTS5를 유지하고 PostgreSQL 이전을 다음 반복으로 미뤘다.
- 재현: C-05 Goal과 D-62, M2 계획의 저장소 항목을 대조한다.
- 최소 수정: C-05 목표의 변경 항목을 D-62에 맞춰 SQLite 유지로 고치고 PostgreSQL 이전은 다음 반복으로 표시한다.

## 참고 (판정에 넣지 않음)

- 검토 범위는 이 worktree의 HEAD `87d0018`과 기준 커밋 `c6a720e` 사이의 문서 변경 11개다. 제품 코드 변경은 없고 작업 트리도 깨끗하다. 테스트는 실행하지 않았다.
- 공유 저장소의 `main`은 `c9efecb`를 가리키며 이 worktree HEAD보다 두 커밋 앞서 있다. 지시서의 “이 worktree의 HEAD”를 기준으로 검토했다.
- `.env`와 `private/`는 읽지 않았다. 변경된 공개 문서에서는 실제 비밀값·이메일·학교 식별 정보가 발견되지 않았다. D-55~D-65의 결정자 기록과 worklog는 서로 맞고, R-10~R-12에는 확인일과 출처가 기록되어 있다.

판정: 수정 요청 (지적 4건)