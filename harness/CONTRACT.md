# 검증 기준 (harness/CONTRACT.md)

올리기가 끝났는지는 이 한 장으로 가린다. Claude의 「됐다」가 아니라 아래 명령의 출력으로 본다.

## 목표 — 끝나면 참인 것 (판 번호)

| 항목 | 기대 |
|---|---|
| Python | 3.12.x (`.venv312/bin/python --version`) |
| Django | 6.x |
| Wagtail | 8.1.x |
| `pip check` | 충돌 없음 |

## 유지할 기능 — `notes/keep.md`의 16줄

줄마다 `tests/`에 테스트가 하나 이상 붙는다. 대응표는 `tests/README.md`에 둔다.
서버 테스트로 못 지키는 두 가지는 사람이 브라우저로 본다: ☰ 모바일 메뉴(keep 3) · 푸터 / breadcrumb 아이콘(P8).

## 완료 기준 — 내가 돌릴 명령과 기대 결과

| # | 명령 (`bakerydemo`에서) | 기대 |
|---|---|---|
| 1 | `.venv312/bin/python -m pip show wagtail django` | Wagtail 8.1.x · Django 6.x |
| 2 | `.venv312/bin/python manage.py test` | 모두 통과, 테스트 수가 기준점(원본 `.venv`)보다 적지 않다 |
| 3 | `.venv312/bin/python manage.py check` | 오류 없음 |
| 4 | `.venv312/bin/python manage.py makemigrations --check --dry-run` | 빠진 마이그레이션 없음 |
| 5 | `.venv312/bin/python -m pip check` | 충돌 없음 |
| 6 | `bash harness/verify-baseline.sh` | `tests/` 파일 체크섬이 기준점과 같다(기대값이 안 바뀌었다) |
| 7 | 복사본 DB로 서버를 켠 뒤 페이지 · 이미지 수 | 페이지 31 · 이미지 37 |
| 8 | `git log --oneline` · `git status` | 기준점 커밋과 올린 커밋이 있고, 남은 변경이 없다 (커밋은 내가 한다) |

## 변경 범위

| 고쳐도 되는 것 | 고치면 안 되는 것 |
|---|---|
| `bakerydemo/**`의 앱 코드와 템플릿(P2 · P3 · P5 · P6 · P8) | `tests/**` — 기준점 뒤로 |
| 옛 마이그레이션의 import 줄(P4) — 필드 정의 내용은 그대로 | `.venv/`(원본 가상환경) |
| 새 마이그레이션 추가(P7) | `bakerydemodb`(원본 DB) · `../bakerydemodb.before` |
| `requirements/base.txt`, 새 `.venv312/` | `notes/`의 확정 문서(request · keep · gap · problems) |
| `settings/base.py` · `dev.py`, 정적 파일(FontAwesome) | `settings/production.py`(범위 밖) · `/admin/` 동작 |

## 하네스 구멍 (알고 있는 것)

권한 규칙은 명령의 앞부분을 보므로 다음은 못 막는다. 그래서 완료 기준 6번이 마지막 방어선이다.
- `Bash`의 `sed -i` · `cp` · `python -c` · `echo >` 로 `tests/`나 `.venv/`를 바꾸는 쓰기
- `git -C . commit`처럼 형태를 바꾼 git 명령
- `.venv/bin/pip` 직접 호출은 deny에 넣었지만 `python3 -m pip --python …` 같은 변형은 못 본다
