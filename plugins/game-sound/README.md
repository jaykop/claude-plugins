# game-sound — 게임 사운드 디자인

게임의 효과음, UI 소리, 환경음을 기획하고 제작하고 검사한다. 음악은 파일 검사와 루프 이음매 확인만 처리하고 작곡은 하지 않는다.

에이전트는 소리를 들을 수 없다. 그래서 화면 상황과 측정값으로 후보를 만들고, 어떤 소리를 사용할지는 사용자가 청취 페이지에서 듣고 결정한다. 사용자가 선택한 소리만 게임에 추가한다.

```
/plugin install game-sound@jaykop
```

| 스킬 | 명령 | 하는 일 |
|---|---|---|
| design | `/game-sound:design` | 소리 점검, 브리프, 후보 제작, 라이선스 확인, 수치 검사, 청취 페이지, 게임 적용 |

명령 이름을 외우지 않아도 된다. "효과음 만들어 줘", "곤봉 소리가 빈 통 같아", "소리 빠진 데 찾아 줘", "이 wav 게임에 넣어도 돼?" 같은 말로도 호출된다.

```
/game-sound:design 점검 전투
/game-sound:design 제작 약탈자의 곤봉과 횃불
/game-sound:design 검수 out/club/
/game-sound:design 규칙
```

## 모드

| 모드 | 하는 일 |
|---|---|
| `제작` (기본) | 화면 상황으로 브리프 작성, 재료 준비, 후보 2~3개 제작, 검사, 청취 페이지 생성. 사용자가 선택한 후 게임에 추가 |
| `점검` | 게임의 사건과 소리를 비교해서 소리가 없는 곳, 관계없는 사건이 함께 사용하는 소리, 임시 소리를 찾고 우선순위를 제안. 파일은 수정하지 않음 |
| `검수` | 이미 있는 파일의 라이선스와 수치를 확인하고 `가능`, `수정 필요`, `불가`로 분류 |
| `규칙` | 프로젝트 프로필과 톤 기준 작성. 톤은 결정하지 않고 후보를 제안 |

## 프로젝트 프로필

프로젝트마다 다른 값은 `.claude/game-sound/profile.md` 에 작성한다. 양식은 [shared/profile-template.md](shared/profile-template.md) 다.

| 묶음 | 내용 |
|---|---|
| Tone | 톤 문서, 금지하는 소리, 기준이 되는 승인된 소리 |
| Material | 허용하는 제작 방법(`recording`, `synthesis`, `generate`)과 라이선스, 라이선스 기록 파일 |
| Game | 소리 폴더, 카탈로그, 재생 함수, 타격 시점의 위치, 음량 표 |
| Commands | 프로젝트의 빌드, 카탈로그 갱신, 검사, 가져오기, 테스트 명령 |
| Approval | 소리를 선택하는 사람, 청취 페이지와 작업 폴더 |

재료 폴더와 생성 모델처럼 PC마다 다른 경로는 `profile.local.md` 에 작성하고 버전 관리에서 제외한다. 프로필이 없으면 프로젝트의 사운드 문서를 따르고, 문서도 없으면 허용하는 재료와 피할 소리를 한 번에 질문한다.

우선순위는 사용자의 현재 요청, 프로젝트 지침과 사운드 문서, 프로필, 이 플러그인 순서다.

## 스크립트

| 파일 | 하는 일 | 필요한 것 |
|---|---|---|
| `skills/design/scripts/sound_check.py` | 트루 피크, 음량, 타격까지의 시간, 잘린 끝, 대역 비율, 한 음에 몰린 에너지, 작은 스피커 손실, 루프 이음매, 변형끼리의 차이 측정 | Python 3.9 이상, numpy. PCM WAV가 아니면 soundfile 또는 ffmpeg |
| `skills/design/scripts/listen_page.py` | 후보와 현재 소리를 같은 음량으로 비교하는 HTML 페이지 생성. 연속 재생, 채택/수정/버림, 메모, 결과 복사 | 위와 같음 |

`FLAG` 는 사용자에게 들려주기 전에 수정할 문제이고, `NOTE` 는 브리프와 비교해서 판단할 항목이다. 둘 다 좋은 소리인지는 알려 주지 않는다.

## 구성

| 파일 | 내용 |
|---|---|
| [skills/design/SKILL.md](skills/design/SKILL.md) | 원칙, 모드, 제작 순서, 리포트 형식 |
| [reference/audit.md](skills/design/reference/audit.md) | 사건과 소리를 비교하는 표, 상태 구분, 우선순위 |
| [reference/brief.md](skills/design/reference/brief.md) | 소리 카드 양식, 층의 역할, 변형 수, 사용자의 표현별 원인 |
| [reference/sources.md](skills/design/reference/sources.md) | 제작 방법 선택, 녹음과 생성 모델 사용법, 라이선스 표와 기록 양식 |
| [reference/checks.md](skills/design/reference/checks.md) | 검사 결과를 해석하는 방법과 수치로 알 수 없는 것 |
| [reference/integrate.md](skills/design/reference/integrate.md) | 변형, 음량, 카탈로그, 루프, 게임 안에서의 확인 |

## 다른 플러그인, 스킬과의 관계

- 사용자 스킬 `sfx` 는 로컬 모델로 효과음을 생성한다. 이 플러그인이 제작 방법을 먼저 결정하고, `generate` 를 선택했을 때만 사용한다.
- `advisors` 의 기획 고문은 타격 피드백 같은 장치가 있는지 판단한다. 이 플러그인은 그 소리를 만든다.
- `godot-dev:code` 는 재생 코드의 규칙을 담당한다. 재생 구조 때문에 생긴 문제는 소리를 다시 만들지 않고 코드 담당에게 전달한다.
- `game-ui:screen` 의 연출 목록에 있는 Sound 항목을 이 플러그인의 브리프로 사용할 수 있다.

## 한계

- 음색, 날카로움, 화면과의 어울림, 반복했을 때의 피로는 사람이 들어야 알 수 있다.
- 소리가 무엇처럼 들리는지 비교하는 모델(CLAP)은 포함하지 않았다. 프로젝트에 이미 있으면 사용하는 방법만 [checks.md](skills/design/reference/checks.md)에 있다.
- 게임 엔진의 재생 규칙은 Godot 4.7에서 확인한 내용만 있다.

## 출처

규칙 끝의 괄호는 출처다. 아래 저장소는 2026-12-31에 확인했다. 방법만 참고해서 새로 작성했고, 문장과 코드는 복사하지 않았다.

| 표시 | 출처 | 참고한 것 |
|---|---|---|
| Catena | Catena 프로젝트의 오디오 문서와 2026-12-29 견본 보고서 | 층을 겹치는 방법, 변형 수, 빈 통 소리의 원인, 음량과 루프의 측정 결과, 유사도 검사의 검증 방법 |
| sfx | 사용자 스킬 `sfx` | 로컬 생성 모델의 프롬프트 작성, 소리 덩어리 검사 |
| owo | [owoevan-dev/sfx-skill](https://github.com/owoevan-dev/sfx-skill) (MIT) | "세상에 이 소리를 내는 것이 있는가"로 재료를 선택하는 기준, 층의 역할과 길이, 청취 페이지 중심의 작업 순서 |
| scenario | [scenario-labs/skills](https://github.com/scenario-labs/skills) | 짧은 소리에 loudnorm을 사용했을 때의 오차 |
| cue-sheet | [firecrawl/skills](https://github.com/firecrawl/skills) (ISC) | 녹음마다 라이선스를 확인하고 수정 금지 조건을 제외하는 기준 |

[Leonxlnx/earshot](https://github.com/Leonxlnx/earshot)(MIT), [gamedev-skills/awesome-gamedev-agent-skills](https://github.com/gamedev-skills/awesome-gamedev-agent-skills)(Apache-2.0), [AlterLab-IEU/AlterLab_GameForge](https://github.com/AlterLab-IEU/AlterLab_GameForge)(MIT), [Clipwing/skills](https://github.com/Clipwing/skills)도 비교했다. 듣지 못한다는 사실을 밝히는 원칙과 사용자의 청취를 줄이는 방향이 같았다.
