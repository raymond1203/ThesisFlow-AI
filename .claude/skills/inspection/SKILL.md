---
name: inspection
description: Use at the end of each milestone (and on the requirements baseline before build). Runs an independent review in a fresh agent session on an isolated git worktree, reading decisions and artifacts side by side, and records the raw report. Also use when you are invoked as the Inspector.
---

# Inspection

Test는 명세에 따른 결정론적 판정이고, Inspection은 사람이 읽고 평가하듯 **정한 것(Decisions·요구·Contract)과 만든 것(Artifacts)을 맞대어 읽는** 정적 검토다. 돌릴 수 없는 문서(요구, 계약, 설계)도 읽을 수 있다.

## 원칙

- **새 세션**: 작성 Agent의 맥락이 없는 깨끗한 세션에서 한다.
- **격리**: 대상 커밋으로 만든 git worktree에서 읽기 전용으로 한다. 끝나면 worktree의 `git status`가 빈 출력인지 확인한다.
- **다른 눈**: 가능하면 다른 회사 모델(Codex)과 같은 회사 새 세션(Claude)을 함께 쓴다. 읽는 순서를 바꾼다 (결정 목록 앞→뒤 / 뒤→앞).
- **회차 제한**: 최대 3회차. 지적 → 수정 → 새 지적이 끝나지 않으면 3회차 뒤에는 사람이 정한다.
- **원문 보존**: Inspector가 낸 보고서는 고치지 않고 `docs/inspection/I-xx-Rn.md`로 저장한다.

## 작성 Agent가 할 일

1. 검토 지시서 `docs/inspection/I-xx-brief.md`를 쓴다: 대상 커밋 범위, 기준 문서(SRS·Contract·D-xx), 찾을 것의 우선순위, 지적 형식.
2. worktree를 만든다: `git worktree add ../inspect-I-xx <commit>`
3. Inspector를 부른다 (사람이 승인한 방식으로):
   - Codex: `codex exec --json -s read-only -C ../inspect-I-xx "<지시서 내용>"`
   - Claude: `claude -p "<지시서 내용>" --permission-mode dontAsk --output-format json` (worktree 폴더에서. 허용 목록 밖의 도구·수정은 거절됨)
   - 이 저장소에서 실제로 쓴 Claude 쪽 방식: I-02~I-04는 Claude Code 앱의 새 세션(D-37), I-05부터는 작성 Agent의 맥락을 넘기지 않는 하위 Agent(같은 모델, 지시서만 받음, 별도 worktree를 읽기만, D-75). `claude -p`는 CLI 로그인이 만료돼 쓰지 않음
4. 보고서 원문을 저장하고, 지적마다 처리(수정 커밋 / 기준 밖이라 보류 + 까닭)를 표로 남긴다.
5. worktree를 정리한다: `git worktree remove ../inspect-I-xx`

## Inspector가 할 일 (이 스킬로 불렸을 때)

- 파일을 고치지 않는다. 테스트는 돌려도 된다.
- 찾을 것 우선순위: ① 기준(요구·Done when) 미충족 ② 결함 ③ 입력·예외 처리 누락 ④ 기록 불일치(문서끼리, 문서와 코드)
- 지적 형식:

```markdown
### F-n 한 줄 제목
- 심각도: 높음 | 중간 | 낮음 / 범주: ①~④
- 위치: 파일:줄
- 근거: 어느 기준 문장과 어긋나는가 (인용)
- 재현: 명령 또는 읽는 순서
- 최소 수정: 무엇을 고치면 되는가
```

- 마지막 줄: `판정: 통과` 또는 `판정: 수정 요청 (지적 n건)`
- 기준 문장 밖의 의견은 `## 참고 (판정에 넣지 않음)`으로 따로 쓴다.
