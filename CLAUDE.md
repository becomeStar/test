# bakerydemo — Wagtail 업그레이드

Wagtail 2.16 · Django 4.0 · Python 3.10으로 된 레거시 bakerydemo를 **Wagtail 8.1 · Django 6 · Python 3.12**로 올린다. 올리는 동안 지킬 것은 `notes/request.md`대로 한다.

| 문서 | 자리 |
|---|---|
| 요청과 지킬 것 | `notes/request.md` |
| 문제 기록(막는 것과 깨질 위험) | `notes/problems.md` |

## 폴더

| 폴더 | Claude 권한 |
|---|---|
| `notes/` | 묻지 않고 쓴다 |
| `tests/expected/` | 고치지 않는다 |
| `requirements/` | 고치기 전에 묻는다 |
| `.claude/` | 고치기 전에 묻는다 |

## 실행 환경

가상환경을 활성화하지 않고 앱의 Python을 직접 부른다. 명령은 이 저장소 폴더에서 실행한다.

| OS · 셸 | 앱 Python |
|---|---|
| Windows PowerShell | `.\.venv\Scripts\python.exe` |
| macOS · Linux | `.venv/bin/python` |

- 서버: `.\.venv\Scripts\python.exe manage.py runserver 8040`
- 테스트: `.\.venv\Scripts\python.exe manage.py test`

## 공통 규칙

- 목표 판으로 한 번에 올린다.
- 테스트가 실패하면 테스트와 기대값은 그대로 두고 멈춘다.
- 커밋과 태그는 사람이 한다. 요청받지 않으면 `git commit` · `git tag`를 하지 않는다.

## 보고 형식

1. 결론 한 줄
2. 근거가 있는 표: 근거는 파일:줄 또는 명령 출력
3. 사람이 판단할 것

- 직접 확인하지 못한 것은 「추측」이라고 쓴다.
