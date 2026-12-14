# 외부 스킬 출처와 라이선스

이 폴더의 스킬 중 아래 것들은 외부 저장소에서 가져왔다. 가져오기 전에 SKILL.md와 스크립트를 읽고 네트워크·프로세스 실행 부분을 확인했다 (2026-12-12).

| 스킬 | 출처 (커밋) | 라이선스 | 변경 | 쓰는 곳 |
|---|---|---|---|---|
| diagram-design | github.com/cathrynlavery/diagram-design `65ed610` `skills/diagram-design` | MIT | 없음 | 분석·설계 다이어그램 |
| webapp-testing | github.com/anthropics/skills `c82f95b` `skills/webapp-testing` | Apache-2.0 | 없음 | GUI 확인, 화면 캡처 |
| frontend-design | github.com/anthropics/skills `c82f95b` `skills/frontend-design` | Apache-2.0 | 없음 | GUI 구현 |
| claude-api | github.com/anthropics/skills `c82f95b` `skills/claude-api` | Apache-2.0 | Python·curl 이외 언어 폴더 제거 | Claude API 호출 코드 |
| mcp-builder | github.com/anthropics/skills `c82f95b` `skills/mcp-builder` | Apache-2.0 | 없음 | 프로젝트 MCP 서버 |
| test-driven-development | github.com/obra/superpowers `522986d` | MIT | 없음 | 구현 |
| systematic-debugging | github.com/obra/superpowers `522986d` | MIT | 없음 | 디버깅 |
| verification-before-completion | github.com/obra/superpowers `522986d` | MIT | 없음 | 완료 전 확인 |
| using-git-worktrees | github.com/obra/superpowers `522986d` | MIT | 없음 | Inspection 격리 |

각 스킬 폴더에 원본 라이선스 파일을 함께 두었다 (obra/superpowers, diagram-design은 저장소 루트의 LICENSE를 복사).

## 포함하지 않은 것

| 스킬 | 까닭 | 쓰려면 |
|---|---|---|
| openui (github.com/thesysdev/skills `e900a62`) | 저장소에 라이선스 파일이 없어 공개 저장소에 다시 배포할 수 없음. 로컬에만 설치해 씀 (D-17, D-24). OpenUI 라이브러리 자체(github.com/thesysdev/openui)는 MIT | `npx skills add thesysdev/skills --skill openui` (`.claude/skills/openui/`는 `.gitignore`) |
| DESIGN.md (github.com/VoltAgent/awesome-design-md) | 스킬이 아니라 디자인 시스템 문서 모음 (MIT). 쓰지 않았다: 루트 `DESIGN.md`는 이 저장소에서 자체 작성 (D-37 H-06) | — |

## 자체 스킬

contract, spec-oracle, evidence, inspection, trace, submission-report: 이 저장소에서 작성. 수업에서 다룬 Contract, Test Oracle, Evidence, Inspection, Traceability를 이 프로젝트의 절차로 옮긴 것.
