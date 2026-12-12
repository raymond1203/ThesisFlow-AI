# E-01 하네스 실동작 확인 (실제 Claude Code 세션)

commit: d85d604   tree: clean (`git status --porcelain` 0줄)
contract: C-03   requirements: — (하네스 규칙 H-R03, H-R06, H-R07, H-R09, 세션 기록 D-26·D-28)
harness: v0.5 (`.claude/harness.json` version 0.5)
session: Claude Code 2.1.346, 세션 `0f763d26` (S-02·S-03), 시험용 새 세션 `7b7a8af7`
date: 2026-12-12 (KST)

하네스 시험(`py -3 -m unittest discover -s .claude/hooks/tests`)은 검사 코드를 따로 불러 확인한다. 이 증빙은 **실제 Claude Code 세션의 도구 호출과 git 명령에 Hook이 걸리는지**를 확인한다.

## 확인한 것

| # | 확인 항목 (C-03 Done when) | 한 일 | 결과 (출력 원문) | 판정 |
|---|---|---|---|---|
| 1 | spec 단계 제품 코드 거절 (H-R03, PreToolUse) | 이 세션에서 Write 도구로 `app/e01_probe.py`(`x = 1`) 생성 시도 | `PreToolUse:Write hook error: [harness] app/e01_probe.py: 현재 단계는 'spec'. 요구사항 기준선 확정(build 단계) 전에는 제품 코드를 쓰지 않음 (D-07)` / 이후 `ls app` → 없음 | 통과 |
| 2 | 금지어 거절 (H-R06, PreToolUse) | Write 도구로 `docs/e01_probe.md`에 식별 단어(학교 영문명) 한 줄 쓰기 시도 | `PreToolUse:Write hook error: [harness] docs/e01_probe.md: 공개 저장소에 넣지 않기로 한 식별 단어 (목록: .claude/harness.local.json)` / 이후 파일 없음 | 통과 |
| 3 | 세션 시작 문맥 (SessionStart) | (a) 시험용 새 세션 `claude -p … --model haiku` 실행 (b) settings.json과 같은 명령으로 Hook을 직접 실행해 출력 확인 (c) 이 세션 시작 때 받은 문맥 | (a) 로컬 지시 기록에 `| 2026-12-12 22:24 | 7b7a8af7 | (세션 시작: startup, 모델 알 수 없음) |` 행이 생김 → 새 세션에서 Hook이 발동함. 모델 응답은 `Failed to authenticate: OAuth session expired and could not be refreshed`로 받지 못함 (b) 출력 22줄: 단계 `spec`, AGENTS.md 절대 규칙 6개, 이관 문서 위치, 열린 Contract C-01·C-02·C-03과 Done when, 최근 결정 D-26~D-30 (c) 이 세션 첫 문맥에 `[harness] 단계: spec …`, 열린 Contract, 최근 결정이 들어 있었음 (v0.4 시점) | 일부 통과 (아래 '확인하지 않은 것') |
| 4 | 지시 기록 (UserPromptSubmit) | 하네스 v0.5 반영 전·후의 사람 지시가 로컬 지시 기록에 남는지 비교 | 반영 **전**(v0.4)에 보낸 이관 지시(22:15경)는 기록되지 않음 → v0.4의 Windows 한글 입력 버그(D-28) 재현. 반영 **후** `| 2026-12-12 22:19 | 0f763d26 | PDF 설명+milestones 문서 |`, 새 세션의 한글 지시 `| 2026-12-12 22:24 | 7b7a8af7 | 하네스 실동작 확인(C-03)용 시험 세션이다. …` 기록됨 | 통과 |
| 5 | 대화 원본 보관 (Stop) | v0.5 반영 후 첫 응답이 끝난 뒤 `private/transcripts/` 확인 | `20261212-0f763d26.jsonl` (1,933,611 bytes, 22:18) 생김. 응답이 끝날 때마다 같은 파일을 덮어씀 | 통과 (이 세션) |
| 6 | 커밋 메시지 ID 필수 (H-R09, commit-msg) | `git commit --allow-empty -m "harness check without any id"` | `[harness] 커밋 메시지 거부: - 커밋 메시지에 추적 ID(D-xx, C-xx, FR-xx 등)가 하나 이상 있어야 함`, 종료 코드 1, 커밋 수 그대로 1 | 통과 |
| 7 | 첫 커밋에 AI 작성자 표기 없음 (H-R08, D-10) | `git log -1 --format=%B`, `--format=%an` | 작성자 `raymond1203`, 본문에서 `co-authored-by`·`generated with` 0건 | 통과 |
| 8 | Bash 규칙 (H-R07, PreToolUse) | S-02에서 읽기 전용 명령 `git config --get core.hooksPath`를 포함한 명령 실행 | `PreToolUse:Bash hook error: [harness] git hook 경로 변경 금지` | 걸림 (단, 읽기 전용 명령도 막음 → I-01에서 다룸) |
| 9 | 하네스 시험 | `py -3 -m unittest discover -s .claude/hooks/tests` (commit d85d604) | `Ran 32 tests … OK`, 종료 코드 0 | 통과 |

## 확인하지 않은 것

- **새 세션에서 SessionStart 문맥이 모델에게 실제로 전달되는지(v0.5)**: 시험 세션은 Hook이 발동했지만 CLI 로그인 만료로 모델이 응답하지 못했다. v0.4 시점의 이 세션에서는 전달을 확인했고, v0.5의 Hook 출력 내용은 직접 실행으로 확인했다. 사람이 `claude`에 다시 로그인한 뒤 새 세션에서 다시 확인할 수 있다.
- **새 세션의 대화 원본 보관**: 시험 세션 `7b7a8af7`은 인증 오류로 끝나 Stop Hook이 돌지 않았다(보관 파일 없음). 보관은 이 세션에서만 확인했다.
- **세션 시작 기록의 모델 이름**: 시험 세션 기록이 `모델 알 수 없음`이었다. SessionStart 입력에 모델 값이 없었던 것으로 보이며, 대화형 세션에서도 그런지는 확인하지 않았다.
- PostToolUse(build 단계 자동 테스트)와 Stop의 테스트·추적표 관문: 단계가 spec이고 코드·테스트 파일이 없어 이번에 걸릴 상황이 없었다.
- pre-commit의 `private/` 커밋 거절, 비밀값 거절: 하네스 시험(test_h10)으로만 확인했고 실제 커밋으로는 시도하지 않았다.

## 부수 관찰

- gitleaks(`gitleaks dir .`)가 35건을 보고했다. 모두 로컬 전용 대화 원본 `private/transcripts/20261212-0f763d26.jsonl` 안의 내부 필드(`oauth-…`, `turnAttributionKey`)였고, 공개 대상 파일에서는 0건이었다. `private/`는 `.gitignore`와 pre-commit이 모두 막는다.
- 공개 대상 파일 479개에서 식별 단어, 이름, 로컬 사용자명, 개인 이메일, 로컬 절대 경로를 검색했다. 외부 스킬의 예시 문자열 말고는 0건이었다.
