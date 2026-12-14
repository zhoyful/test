# 풀 문제 (notes/problems.md)

`notes/gap.md`에서 올리기를 막는 줄과 `notes/keep.md`의 기능을 깨뜨릴 수 있는 줄만 골라 묶었다. 문제 하나에 넷을 적는다 — 무엇이 막나 · 근거 · 완료 상태 · 확인 방법.

- 명령은 `modernize/bakerydemo`에서 친다. 새 가상환경은 `.venv312`로 가정한다(`PY=.venv312/bin/python`).
- 문제 1~9는 올리기를 **막는** 것(안 풀면 서버가 안 뜨거나 migrate가 안 된다), 10~13은 올린 뒤 기능을 **깨뜨릴 수 있는** 것이다.
- 순서는 위에서 아래로 풀면 된다. 앞 문제가 풀려야 뒤 문제를 확인할 수 있다.

## 막는 것

### P1. 의존성 사슬과 Python 판 — 새 가상환경에 목표 판이 깔리지 않는다
- **무엇이 막나**: Wagtail 2.16.3이 Django `<4.1`, Pillow `<10` 등을 묶는다. Python 3.12에는 Pillow 9.5.0 설치 파일이 없다. `requirements/base.txt`의 범위 핀이 옛 판이다.
- **근거**: gap D1 · D2 · D3 · D8 — `requirements/base.txt:1,3,4,5`, `../setup/lock-2022.txt:8,22,34`, PyPI wagtail 2.16.3 · 8.1 `requires_dist`
- **완료 상태**: `.venv312`가 키트 Python 3.12.16으로 만들어졌고, Wagtail 8.1 · Django 6.x · Pillow 10 이상이 설치됐다. `pip check`에 충돌이 없다. 새 범위가 `requirements/base.txt`에 적혀 있다.
- **확인 방법**: `.venv312/bin/python --version` → 3.12.x · `.venv312/bin/python -m pip show wagtail django pillow` · `.venv312/bin/python -m pip check`

### P2. `wagtail.core` 모듈 제거 — import가 깨진다
- **무엇이 막나**: `wagtail.core`가 5.0에서 제거됐다(`wagtail.models` · `wagtail.fields` · `wagtail.blocks` · `wagtail.urls`로 바뀜).
- **근거**: gap C1 — `bakerydemo/urls.py:9`, `base/models.py:16-17`, `base/blocks.py:3`, `blog/models.py:14-15`, `breads/models.py:10-11`, `locations/models.py:9,11`, `search/views.py:5`, `base/templatetags/navigation_tags.py:3`, `base/management/commands/load_initial_data.py:8`
- **완료 상태**: 앱 코드(마이그레이션 제외)에 `wagtail.core`가 하나도 없다.
- **확인 방법**: `grep -rn "wagtail\.core" bakerydemo --include="*.py" | grep -v migrations` → 결과 없음

### P3. 패널 클래스 제거 — 모델이 로드되지 않는다
- **무엇이 막나**: `wagtail.admin.edit_handlers` 모듈, `StreamFieldPanel` · `ImageChooserPanel` · `SnippetChooserPanel` 이 5.0에서 제거됐다 → `wagtail.admin.panels`의 `FieldPanel`.
- **근거**: gap C2 · C3 — `base/models.py:8,14,19,60,130,253,261,265,320,321,357`, `blog/models.py:13,16,18,38,82-83`, `breads/models.py:7,14,127-128`, `locations/models.py:10,13,123,169-170`
- **완료 상태**: 위 파일에 옛 패널 이름과 `edit_handlers` import가 없고 `FieldPanel`을 쓴다. 입력 화면의 필드 구성은 그대로다(관리 화면은 범위 밖이지만 모델 정의는 같아야 한다).
- **확인 방법**: `grep -rnE "edit_handlers|StreamFieldPanel|ImageChooserPanel|SnippetChooserPanel" bakerydemo --include="*.py" | grep -v migrations` → 결과 없음 · `$PY manage.py check` 통과

### P4. 옛 마이그레이션의 `wagtail.core` import — migrate가 안 된다
- **무엇이 막나**: 마이그레이션 8개가 `import wagtail.core.blocks` · `wagtail.core.fields`를 한다. 5.0부터 ImportError.
- **근거**: gap C4 — `base/migrations/0001:8-9`, `0002:6-7`; `blog/migrations/0001:10-11`, `0003:6-7`; `breads/migrations/0001:8-9`, `0003:6-7`; `locations/migrations/0001:9-10`, `0003:6-7`
- **완료 상태**: 마이그레이션 import가 `wagtail.blocks` · `wagtail.fields`로 바뀌었고, 빈 DB에서 처음부터 `migrate`가 끝까지 돈다. 마이그레이션의 필드 정의 내용(블록 구성)은 바뀌지 않았다.
- **확인 방법**: `grep -rn "wagtail\.core" bakerydemo/*/migrations` → 결과 없음 · 임시 DB로 `$PY manage.py migrate` 성공(실제 DB가 아니라 빈 파일에서)

### P5. 제거된 앱 두 개 — INSTALLED_APPS에서 서버가 멈춘다
- **무엇이 막나**: ① `wagtail.contrib.modeladmin`이 6.0에서 제거됐다(외부 패키지 `wagtail-modeladmin` 2.5.0). ② `wagtailfontawesome` 1.2.1은 `pkg_resources`와 `wagtail.core`를 import해서 8.1에서 앱 로딩이 ImportError로 멈춘다.
- **근거**: gap D5 · D6 · C6 — `settings/base.py:57,65`, `base/wagtail_hooks.py:1-3`; wagtailfontawesome 1.2.1 `wagtail_hooks.py:2,11`; 릴리스 노트 6.0
- **완료 상태**: `wagtail-modeladmin`을 설치해 `INSTALLED_APPS`와 `wagtail_hooks.py`가 `wagtail_modeladmin`을 쓴다. `wagtailfontawesome`은 `INSTALLED_APPS`에서 빠졌다(대체 방법은 P8).
- **확인 방법**: `$PY manage.py check` 오류 없음 · `$PY manage.py runserver 8040`이 뜨고 `/`가 200

### P6. 검색 `Query` 모델 이동 — 검색 화면이 500이 된다
- **무엇이 막나**: `Query`가 `wagtail.search.models`에서 `wagtail.contrib.search_promotions.models`로 이동했다. 8.1의 `wagtail/search/models.py`에는 없다.
- **근거**: gap D7 — `bakerydemo/search/views.py:6,38,41`; `settings/base.py:44`에 `search_promotions` 앱은 이미 있다
- **완료 상태**: 검색 뷰가 새 경로에서 `Query`를 import한다. `/search/?q=bread`가 200이다.
- **확인 방법**: `curl -s -o /dev/null -w "%{http_code}" "http://127.0.0.1:8040/search/?q=bread"` → 200

### P7. StreamField TextField → JSONField — 모델과 DB가 어긋난다
- **무엇이 막나**: StreamField가 JSONField 기반으로 바뀌어 새 마이그레이션이 필요하다. 본문 필드 6곳. 기존 DB의 본문 데이터가 변환 뒤에도 그대로인지 아직 모른다(gap에서 **추정**).
- **근거**: gap C5 — `base/models.py:124,174,306,350`, `blog/models.py:70`, `breads/models.py:101`, `locations/models.py:142`; 릴리스 노트 3.0 · 5.0 · 6.0
- **완료 상태**: `makemigrations --check`에 빠진 마이그레이션이 없다. 복사본 DB(`bakerydemodb`)를 올린 뒤 본문(body)이 올리기 전과 같은 내용으로 렌더링된다(페이지 31 · 이미지 37 유지).
- **확인 방법**: `$PY manage.py makemigrations --check --dry-run` · 올리기 전 · 후에 본문 JSON을 뽑아 견준다(Django shell로 `page.body.raw_data` 등) · 테스트(keep.md 15)

### P8. FontAwesome 대체 — 화면 아이콘이 사라진다
- **무엇이 막나**: `wagtailfontawesome`을 뺀 뒤 `{% load wagtailfontawesome %}` · `{% fontawesome_css %}`가 깨진다. 푸터 아이콘 3개와 breadcrumb 홈 아이콘이 이 CSS와 글꼴에 기댄다.
- **근거**: gap D5 · C7 — `templates/includes/head.html:30-31`, `includes/footer.html:10-27`, `tags/breadcrumbs.html:11`
- **완료 상태**: FontAwesome CSS와 글꼴 파일이 이 저장소 정적 파일로 있거나 CDN으로 불러온다. `head.html`에 `wagtailfontawesome` 태그가 없다. 홈에서 푸터 아이콘 3개와 breadcrumb 아이콘이 원본과 같이 보인다.
- **확인 방법**: 브라우저로 홈 · `/breads/` 의 푸터와 breadcrumb 아이콘을 원본과 비교 · `curl`로 CSS URL이 200 · `grep -rn "wagtailfontawesome" bakerydemo` → 결과 없음

### P9. django-debug-toolbar — 개발 서버가 안 뜬다
- **무엇이 막나**: 3.8.1이 Django 6용이 아니다. `urls.py`와 `base.py`가 무조건 import한다. 최신 9.0.0은 Django `>=5.2`.
- **근거**: gap D4 — `settings/base.py:66,78`, `bakerydemo/urls.py:5,24`
- **완료 상태**: django-debug-toolbar가 Django 6 지원 판으로 올라갔고 `requirements/base.txt`에 반영됐다. 서버가 뜬다.
- **확인 방법**: `.venv312/bin/python -m pip show django-debug-toolbar` · 서버 기동

## 기능을 깨뜨릴 수 있는 것

### P10. 검색 결과 변화 (keep.md 9 · 10)
- **무엇이 깨질 수 있나**: 8.1의 검색이 `modelsearch` 패키지로 옮겨졌다. 같은 DB에서도 결과 집합과 순서가 달라지거나, 인덱스를 다시 만들어야 결과가 나올 수 있다.
- **근거**: gap C8 — `search/views.py:25-35`, `settings/base.py:179-183`; 8.1 휠 `wagtail/search/index.py:1`
- **완료 상태**: `q=bread` 결과가 빵(Bagel, Black bread)과 블로그 글 4개로 올리기 전과 같고, 모르는 단어는 "No results found"이다. 필요하면 `update_index`를 한 번 돌리는 일을 절차에 적었다.
- **확인 방법**: 기능 중심 테스트(검색) · `/search/?q=bread` 화면 비교 · `/search/?q=zzzz`

### P11. ☰ 모바일 메뉴와 드롭다운 JS (keep.md 2 · 3)
- **무엇이 깨질 수 있나**: ☰ 접기와 메뉴 드롭다운이 jQuery 1.12.4 · bootstrap.js 3.3.7에 기댄다. 파이썬 판 올리기와는 별개로 정적 파일이 그대로 있어야 한다. 서버 테스트로는 지킬 수 없다.
- **근거**: gap keep.md 3 행 — `includes/header.html:8`, `templates/base.html:42-43`, `tags/top_menu.html:7`
- **완료 상태**: 올린 뒤에도 좁은 창에서 ☰를 누르면 메뉴가 열리고, 메뉴 드롭다운이 동작한다. (jQuery · bootstrap.js를 교체하기로 했다면 교체 뒤에도 같다. 교체 여부는 `notes/decisions.md`에 적는다.)
- **확인 방법**: 브라우저에서 창 폭을 좁혀 ☰ 클릭 · 가능하면 정적 JS 파일이 응답하는지 테스트(`/static/js/jquery-1.12.4.min.js` 200)

### P12. 블로그 · 빵 · 매장 · 문의 · 갤러리가 새 라이브러리 아래서 같은 결과를 내는가 (keep.md 4~8, 11, 12)
- **무엇이 깨질 수 있나**: django-taggit 2.1→5+, django-modelcluster 5.3→6.5+, Pillow 9.5→10+, Willow 1.4→1.11로 바뀐다. 태그 필터 · 블로그 순서 · 빵 원산지(다대다) · 이미지 렌더링 · 문의 폼이 달라질 수 있다. 매장 영업 상태는 현재 시각에 따라 달라지므로 시각을 고정해야 한다.
- **근거**: gap 3절 — `blog/models.py:133`, `breads/models.py:5`, `locations/models.py:186`, `base/models.py:342`
- **완료 상태**: keep.md 4~8 · 11 · 12의 줄이 모두 기능 중심 테스트로 통과한다. 기대값은 원본이 낸 값이다.
- **확인 방법**: 4부의 기능 중심 테스트 · 화면 비교

### P13. 외부 연동 API 응답 (keep.md 13)
- **무엇이 깨질 수 있나**: `/api/v2/`는 8.1에서 변경 없이 지원되지만, 항목 이름과 값(`first_published_at` 형식, `locale`, 항목 순서)이 달라질 수 있다.
- **근거**: gap keep.md 13 행; 릴리스 노트 8.1(v2 API 「no changes」)
- **완료 상태**: `/api/v2/pages/` · `images/` · `documents/` 응답의 항목 이름과 값이 올리기 전과 같다(`detail_url`의 `127.0.0.1:8000`도 그대로).
- **확인 방법**: 올리기 전 응답을 파일로 저장해 두고 올린 뒤 `diff` · 기능 중심 테스트

## 이번에 풀지 않는 것
- 운영 설정(`settings/production.py`)의 Elasticsearch 5 · `STATICFILES_STORAGE` · `DEFAULT_FILE_STORAGE` — dev 설정만 다루는 챌린지라 범위 밖(gap C10). `notes/decisions.md`에 남긴다.
- `USE_L10N` 설정(`settings/base.py:152`) — 무시되는 것으로 보인다(gap C9, **추정**). 올려서 경고가 나오면 정리한다.
- 관리 화면(`/admin/`) — 범위 밖. 단, 서버가 뜨려면 `wagtail_hooks.py`는 불러져야 한다(P5).
