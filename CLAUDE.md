# bakerydemo — Wagtail 8.1 · Django 6 · Python 3.12로 올리는 실습 저장소

2022년에 멈춘 Wagtail 빵집 사이트를 목표 판으로 올린다. 유저가 쓰는 기능은 그대로 둔다.

| 문서 | 내용 |
|---|---|
| `notes/request.md` | 요청: 목표 판과 지킬 기능. 지킬 것은 이 파일대로다 |
| `notes/problems.md` | 올리기를 막는 것과 깨질 위험(근거 · 완료 상태 · 확인 방법) |

## 실행 환경

앱 Python은 가상환경의 것을 직접 부른다. 명령은 이 저장소 루트에서 실행한다.

| 하는 일 | 명령 (Windows PowerShell) |
|---|---|
| 서버 | `.\.venv\Scripts\python.exe manage.py runserver 8040` (화면 http://127.0.0.1:8040/) |
| 테스트 | `.\.venv\Scripts\python.exe manage.py test` |

- Git Bash는 `.venv/Scripts/python.exe`, 경로 구분만 다르다.
- 답과 보고는 한국어로 쓴다.

## 폴더

| 폴더 | Claude 권한 |
|---|---|
| `notes/` | 묻지 않고 쓴다 |
| `tests/expected/` | 고치지 않는다 |
| `requirements/` · `.claude/` | 묻고 고친다 |

## 공통 규칙

- 목표 판으로 한 번에 올린다.
- 테스트가 실패하면 테스트와 기대값은 그대로 두고 멈춘다. 실패한 출력을 보고하고 사람에게 묻는다.

## 보고 형식

1. 결론 한 줄
2. 표 하나: 구분 | 항목 | 결과 | 근거(파일:줄 또는 명령 출력)
3. 내가 판단할 것: 사람이 정하거나 직접 확인할 것

- 직접 확인하지 못한 것은 「추측」이라고 쓴다.
