# I-06 1회차 처리 — 최종 제출 점검 (C-02)

- 대상: `2d5bf43` (지시서 `I-06-brief.md`)
- 보고서 원문: `I-06-R1-claude.md` (수정 요청 10건), `I-06-R1-codex.md` (수정 요청 2건)
- 처리: Claude Code (S-12). 지적마다 기록·저장소와 다시 대조한 뒤 처리했다.

## 처리 표

| 지적 | 판단 | 처리 |
|---|---|---|
| Claude F-1 git hook 파일에 실행 권한 없음 | 맞음 (`git ls-files -s .githooks` → 세 파일 100644). Windows에서는 문제가 드러나지 않았다 | 보호 경로(`.githooks/**`)라 사람 결정 대기. 아래 "사람 결정" |
| Claude F-2 없는 CI(L4)를 있는 통제처럼 적음 | 맞음 (`.github/` 없음) | `harness-design.md` 2·3절과 L4 줄을 "만들지 않음"으로 고치고, `--no-verify` 커밋을 다시 잡는 층이 없다는 한계와 실제로 한 것(pre-push 전체 시험, push 때마다 검사, D-63)을 적음. `harness.py` 15줄 도움말의 "(CI)"는 보호 경로라 사람 결정과 함께 |
| Claude F-3 역할·권한 문서가 실제 운용과 다름 | 맞음 (세션 원장 S-01·S-04·S-07·S-10·S-13~S-16과 대조) | `harness-design.md` 2·8·10·11·13절의 Inspector 호출 방식(I-02~I-04 앱 새 세션, I-05부터 하위 Agent, D-75), Codex 권한(읽기 전용, 시험을 못 돌린 회차), 초기 설계 Agent 권한(PowerShell MCP·웹), OpenUI 사용 방식(D-52)을 고침. `design.md` H-02, D-37 상태 칸에 D-75를 더함. 스킬 파일(`inspection/SKILL.md`)은 보호 경로라 사람 결정과 함께 |
| Claude F-4 README MCP 줄이 기록과 어긋남 | 맞음. 대화 기록을 다시 보니 Context7 호출 7번(같은 대화의 사본 포함)이 모두 "월 한도 초과" 오류였다 (12-13 06:20 KST). `2d5bf43`에서 작성 Agent가 결과를 보지 않고 "문서 찾기"라고 쓴 잘못 | README MCP 줄과 설계 9절을 고침: Context7은 불렀으나 쓰지 못함(R-10), 실제로 쓴 것은 앱의 내장 브라우저·새 세션 시작, S-01의 PowerShell MCP |
| Claude F-5 README 하네스 표가 로컬 전용 설정·일부 동작을 밝히지 않음 | 맞음 | README 표에 "권한·작성자 표기"(`settings.json`의 permissions·attribution) 줄과 "로컬 전용" 줄(식별 단어 목록은 `harness.local.json`에만 있어 clone한 저장소에서는 검사 대상이 빔)을 더하고, PreToolUse의 식별 단어 거절, git hook의 `private/` 거부·보호 파일 D-xx·pre-push 전체 시험, 첫날 Cowork Agent를 적음 |
| Claude F-6 `THIRD_PARTY.md`·`AGENTS.md`의 오래된 문장 | 맞음 | 둘 다 보호 경로(지침·스킬)라 사람 결정 대기 |
| Claude F-7 README 형광펜 설명 | 맞음 (구간 전체를 칠함, M2-result 4절) | README를 "인용한 구간이 형광펜으로 보임(문장 단위는 다음 반복)"으로 고침 |
| Claude F-8 / Codex F-2 A-18 증빙 없음 | 맞음. 검토 시점(`2d5bf43`)에는 요약 문서와 공개 여부 원문을 아직 커밋하지 않았다 | `docs/evidence/E-05-final-check.md`(A-01~A-18 한 줄씩, A-07 대조표, A-08 경로 검사, A-16 체크리스트)와 `E-05/github-public.txt`를 커밋. C-02의 증빙 이름 `E-final`을 실제 파일 이름 E-05로 맞추고 변경 이력에 남김 |
| Claude F-9 worklog가 Agent 제안 결정을 사람이 "정함"으로만 적음 | 맞음 (D-11·D-12·D-23·D-49의 정한 사람은 "Agent 제안 → 사람 승인") | worklog 세 줄을 "Agent가 제안한 …을 승인함"으로 고침. 사람이 직접 정한 D-02·D-03·D-04·D-13은 그대로 둠. 사람이 확인할 것 |
| Claude F-10 "실습 과제 1·2에서 세운 목적" | 맞음 (D-18: 실습 1·2는 다른 주제) | M2-result를 "실습 과제 1 양식으로 이번 주제에 세운 목적(M1 계획, …)"으로 고침 |
| Codex F-1 README가 Hook의 시험 실행 조건과 pre-push를 밝히지 않음 | 맞음 (`cmd_post_tool`은 `.py`만, Stop은 제품·시험 파일이 바뀐 세션만) | README Hook 줄에 조건을 적음. pre-push 전체 시험은 F-5 처리에서 더함 |

참고 (판정에 넣지 않음) 가운데 반영한 것: Claude 참고 2(추적표 NFR-04 "제외 (초안)" → "제외 (D-33)". v0 표의 "(SRS v1.0 초안)"은 처리 근거를 가리키는 표시라 둠), 참고 5(M2-result I-05 표의 행 순서, 작성 Agent가 C-06을 닫을 때 잘못 넣음), 참고 6(README 구조에 `tests/regression/`). 참고 3(Contract `closed:` 줄)·4(줄 주석 세 곳)는 고치지 않음: 제출 요건과 관계없고, 주석은 제품 코드라 C-02 범위 밖.

## 사람 결정

- 보호 경로 정리 (Claude F-1, F-6, F-3의 스킬 파일, F-2의 `harness.py` 도움말): 2026-12-15 사람이 모두 승인 (D-77). git hook 세 파일을 100755로, `AGENTS.md` 3줄, `THIRD_PARTY.md` 2줄, `inspection` 스킬 3번, `harness.py` 도움말을 고침
- 2회차: 사람이 돌리지 않기로 정함. 고친 것이 문서와 파일 모드뿐이라 I-06은 1회차로 닫는다 (D-64)

## 처리 결과

- 처리 커밋: `442a13b` (문서만. 제품 코드·시험·README 실행 절차는 바뀌지 않아 `1a407a8` 새 clone 확인이 그대로 유효)
- 처리 뒤 `442a13b`에서: `scan-tree` 통과, git 이력 전체 gitleaks(커밋 77개) 0건, 이력 속 파일 내용 952개의 식별 단어·비밀값 패턴 0건, 커밋 메시지 AI 작성자 표기 0건 (`docs/evidence/E-05/*-442a13b.txt`)
- 사람 결정 반영(D-77)은 그 다음 커밋. 하네스 시험과 pre-push 전체 시험을 거침
