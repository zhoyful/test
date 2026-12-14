# bakerydemo 현대화 — Wagtail 2.16 → 8.1

2022-04-11에 멈춘 Wagtail 예제 사이트(빵집)를 현행 판으로 올린다. 유저가 쓰는 기능은 그대로 둔다.

## 목표

- 목표 판: **Wagtail 8.1 · Django 6 · Python 3.12**. 새 가상환경 `.venv312`에 설치한다.
- 유지할 기능: `notes/keep.md`(16줄), 요청 원문 `notes/request.md`
- 풀 문제: `notes/problems.md`(P1~P13), 근거 `notes/gap.md`
- 범위: 유저 화면과 `/api/v2/`. `/admin/` · `settings/production.py`는 범위 밖
- 기준점: 태그 `legacy-start`(원본). 4부에서 기능 테스트를 커밋하고 태그를 더 단다

## 실행 명령 (macOS · 이 `bakerydemo` 폴더에서 · 가상환경은 활성화하지 않고 경로로 부른다)

| 하는 일 | 명령 |
|---|---|
| **현재 앱 Python** | `.venv312/bin/python` (3.12.16 · Wagtail 8.1.1 · Django 6.1.4) — 올리기를 끝낸 환경 |
| 원본 앱 Python (건드리지 않는다) | `.venv/bin/python` (3.10 · Wagtail 2.16.3) — 올리기 전 비교용. 코드가 올라간 뒤에는 이 환경으로 앱이 돌지 않는다(원본 코드는 `../bakerydemo.baseline-copy`) |
| 서버 | `<python> manage.py runserver 8040` → http://127.0.0.1:8040/ |
| 테스트 | `<python> manage.py test` (`-Wa`를 붙이면 지원 중단 경고까지) |
| 점검 | `<python> manage.py check` · `makemigrations --check --dry-run` · `-m pip check` |
| 새 가상환경 | `../.tools/python/cpython-3.12.16-*/…/python -m venv .venv312` |
| 판 확인 | `.venv312/bin/python -m pip show wagtail django pillow` |
| DB 백업 · 되돌리기 | `cp bakerydemodb ../bakerydemodb.before` · 반대로 복사 |

교안의 Windows 표기(`.\.venv\Scripts\python.exe`, `Copy-Item`)는 위처럼 바꿔 쓴다.

## 폴더 규칙

| 폴더 | Claude가 해도 되는 일 |
|---|---|
| `notes/` | 묻지 않고 쓴다. 단 확정 문서(`request` · `keep` · `gap` · `problems`)는 고치기 전에 묻는다. 새 판단 · 근거는 `decisions.md`에 쓴다 |
| `tests/` | 기능 테스트는 4부 「기능 고정」에서만 만든다. 기준점 태그 뒤로 테스트와 기대값 파일은 고치지 않는다 |
| `bakerydemo/`(앱 코드) · `requirements/` | 4부 「올리기」에서만, 고칠 때마다 묻고 고친다 |
| `harness/` · `.claude/` | 내가 확인할 때만 쓴다 |
| `.venv/` · `bakerydemodb` · `../bakerydemodb.before` | 건드리지 않는다. DB 올리기는 내가 지시할 때만 한다 |
| `.git/` | 조회만 한다(`status` · `diff` · `log`) |

## 공통 규칙

- **한 번에 올린다**: 새 가상환경에 목표 판을 설치하고 테스트가 모두 통과할 때까지 고친다.
- **테스트와 기대값은 고치지 않는다.** 새 판이 원본의 버그를 고쳐 결과가 달라지면 멈추고 묻는다.
- **커밋 · 태그는 내가 한다.** `git add` · `commit` · `tag`를 하지 않는다.
- DB(`bakerydemodb`)를 올리기 전에 백업이 있는지 확인한다. 문의 제출처럼 DB에 기록이 남는 일은 테스트 DB에서만 한다.
- 이 저장소 밖에 파일을 만들지 않는다. 임시 스크립트 대신 `manage.py` · 테스트 출력을 쓴다.
- 판단은 내가 한다. 근거를 대고 추천만 한다. 내가 정한 판단은 까닭과 함께 `notes/decisions.md`에 한 줄씩 적는다.
- 막히면 에러 원문 그대로 두고 원인부터 설명한다. 고치기는 그다음이다.
- 확인하지 못한 것은 「추정」이라고 밝힌다. 판 정보는 PyPI · 공식 릴리스 노트에서 확인한 것만 확정으로 쓴다.

## 보고 형식

답과 보고는 한국어로, 세 줄로 쓴다.

1. **결론** — 한 줄
2. **근거** — `파일:줄` 또는 명령 출력
3. **판단할 것** — 내가 정할 것. 없으면 「없음」

전후 비교 보고는 완료 조건 넷(판 번호 · 테스트와 화면 · API와 DB · 커밋)에 맞춘 표로 쓴다.
