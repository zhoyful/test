# 차이 분석 (notes/gap.md)

목표: Wagtail 8.1 · Django 6 · Python 3.12. 지금: Wagtail 2.16.3 · Django 4.0.10 · Python 3.10.22.
아직 아무것도 고치지 않았다. 근거는 두 종류다.
- **코드 근거**: 이 저장소의 `파일:줄` (2022-04-11 원본)
- **판 근거**: PyPI 메타데이터(wagtail 8.1 · 2.16.3 · wagtailfontawesome 1.2.1 · wagtail-modeladmin 2.5.0)와 Wagtail 공식 릴리스 노트(3.0 · 5.0 · 6.0 · 8.0 · 8.1)를 내려받아 직접 읽은 결과. 8.1 휠은 압축을 풀어 모듈 존재 여부를 확인했다.

표시: **확정** = 판 근거로 확인 / **추정** = 정황은 있으나 올려 봐야 안다(4부에서 검증)

## 1. 올리기를 막는 것 — 의존성 사슬

| # | 막는 것 | 근거 | 확인 |
|---|---|---|---|
| D1 | Wagtail 2.16.3이 Django `<4.1`, Pillow `<10`, django-taggit `<3`, django-modelcluster `<6`, Willow `<1.5`, django-filter `<22`, draftjs-exporter `<3`, beautifulsoup4 `<4.10` 로 묶는다. 8.1은 Django `>=5.2`, modelcluster `>=6.5`, taggit `>=5.0`, treebeard `>=4.8`, DRF `>=3.18`, draftjs `>=7.3`, beautifulsoup4 `>=4.13.3`, Willow `>=1.11` 을 요구한다. 어느 하나만 올릴 수 없다 | `requirements/base.txt:1,3`, `../setup/lock-2022.txt:8,22,34`; PyPI wagtail 2.16.3 · 8.1 `requires_dist` | 확정 |
| D2 | Python 3.12에는 Pillow 9.5.0용 설치 파일이 없다(Pillow 10 필요). 그런데 2.16.3이 Pillow를 10 아래로 묶는다. 8.1은 Python `>=3.11` | `../setup/lock-2022.txt:22`; PyPI wagtail 2.16.3 `Pillow<10.0.0`, wagtail 8.1 `requires_python >=3.11` | 확정 |
| D3 | `requirements/base.txt`의 범위 핀 자체가 옛 판이다. `Django<4.1`, `wagtail<2.17`, `wagtailfontawesome<1.2`, `django-debug-toolbar<4` 를 새 범위로 바꿔야 한다 | `requirements/base.txt:1,3,4,5` | 확정 |
| D4 | `django-debug-toolbar` 3.8.1은 Django 6용이 아니다. 최신 9.0.0은 Django `>=5.2`, 분류에 Django 6.0 · 6.1 이 있다. 개발용인데 base 설정과 urls가 무조건 import하므로 없으면 서버가 안 뜬다 | `bakerydemo/settings/base.py:66,78`, `bakerydemo/urls.py:5,24`; PyPI django-debug-toolbar 9.0.0 | 확정 |
| D5 | `wagtailfontawesome` 1.1.4 → 최신 1.2.1은 `wagtail_hooks.py`가 ① 맨 위에서 `pkg_resources`를 import하고(Python 3.12 가상환경에는 setuptools가 기본으로 없다) ② `from wagtail.core import hooks`를 쓰는데 8.1에는 `wagtail.core`가 없다 → 앱 로딩이 ImportError로 멈춘다. 그런데 사이트 화면이 이 앱의 `{% fontawesome_css %}` 와 글꼴 정적 파일에 기댄다 | `bakerydemo/settings/base.py:65`, `bakerydemo/templates/includes/head.html:30-31`; wagtailfontawesome 1.2.1 `wagtail_hooks.py:2,11`; wagtail 8.1 휠에 `wagtail/core/` 없음 | 확정 |
| D6 | `wagtail.contrib.modeladmin`이 Wagtail 6.0에서 제거됐다. 외부 패키지 `wagtail-modeladmin`(2.5.0, Wagtail `>=7.0`)이 대신한다. `INSTALLED_APPS`에 남아 있으면 서버가 안 뜬다 | `bakerydemo/settings/base.py:57`, `bakerydemo/base/wagtail_hooks.py:1`; 릴리스 노트 6.0 | 확정 |
| D7 | `Query` 모델이 `wagtail.search`에서 `wagtail.contrib.search_promotions`로 옮겨졌다(5.0에서 이동, 6.0에서 이전 경로 제거). 8.1 `wagtail/search/models.py`에는 `Query`가 없다. 검색 뷰가 옛 경로를 import한다 | `bakerydemo/search/views.py:6,38,41`; 릴리스 노트 5.0 · 6.0; `wagtail/contrib/search_promotions/models.py:12` | 확정 |
| D8 | Python 3.10 지원 끝(8.1). 새 가상환경은 키트 Python 3.12.16으로 만든다 | 릴리스 노트 8.1 「Removed support for Python 3.10」, `runtime.txt`(3.10.2) | 확정 |

## 2. 올리기를 막는 것 — 코드

| # | 막는 것 | 근거 | 확인 |
|---|---|---|---|
| C1 | `wagtail.core` 모듈이 5.0에서 제거됐다(3.0에서 `wagtail.*`로 이름 변경). import 경로를 바꿔야 한다 (`wagtail.core.models` → `wagtail.models`, `wagtail.core.fields` → `wagtail.fields`, `wagtail.core.blocks` → `wagtail.blocks`, `wagtail.core.urls` → `wagtail.urls`) | `bakerydemo/urls.py:9`, `base/models.py:16-17`, `base/blocks.py:3`, `blog/models.py:14-15`, `breads/models.py:10-11`, `locations/models.py:9,11`, `search/views.py:5`, `templatetags/navigation_tags.py:3`, `management/commands/load_initial_data.py:8`; 릴리스 노트 3.0 · 5.0 | 확정 |
| C2 | `wagtail.admin.edit_handlers`가 5.0에서 제거됐다 → `wagtail.admin.panels` | `base/models.py:8`, `blog/models.py:13`, `breads/models.py:7`, `locations/models.py:10` | 확정 |
| C3 | `StreamFieldPanel` · `ImageChooserPanel` · `SnippetChooserPanel` 이 5.0에서 제거됐다 → `FieldPanel`. 사용처가 많다(`base/models.py:14,19,60,130,253,261,265,320,321,357` 등). `wagtail.images.edit_handlers`, `wagtail.snippets.edit_handlers` 도 같이 사라진다 | `base/models.py:19`, `blog/models.py:16,18,38,82-83`, `breads/models.py:14,127-128`, `locations/models.py:13,123,169-170`; 릴리스 노트 3.0 · 5.0 | 확정 |
| C4 | 마이그레이션 파일 안의 `import wagtail.core.blocks` · `wagtail.core.fields` 가 `migrate` 때 ImportError를 낸다. 마이그레이션 8개가 걸린다 | `base/migrations/0001:8-9`, `0002:6-7`; `blog/migrations/0001:10-11`, `0003:6-7`; `breads/migrations/0001:8-9`, `0003:6-7`; `locations/migrations/0001:9-10`, `0003:6-7` | 확정 |
| C5 | StreamField가 TextField → JSONField로 바뀌었다. `use_json_field=True`가 5.0에서 필수였다가 6.0에서 불필요(효과 없음)가 됐다. 지금 모델은 TextField 기반이라 새 마이그레이션이 필요하다 (필드 6곳: `base/models.py:124,174,306,350`, `blog/models.py:70`, `breads/models.py:101`, `locations/models.py:142`). **기존 DB의 본문 데이터가 그대로 변환되는지**는 올려 봐야 안다 | 릴리스 노트 3.0 · 5.0 · 6.0 | 변경 필요는 확정 / 데이터 보존은 **추정** |
| C6 | `modeladmin` import와 등록 코드(`ModelAdmin`, `ModelAdminGroup`, `modeladmin_register`)를 `wagtail_modeladmin.options`로 바꿔야 한다 | `base/wagtail_hooks.py:1-3` | 확정 |
| C7 | `wagtailfontawesome`을 `INSTALLED_APPS`에서 빼면 `{% load wagtailfontawesome %}`가 깨진다 → FontAwesome CSS와 글꼴을 이 저장소 정적 파일로 직접 두거나 CDN으로 바꿔야 한다 (`fa fa-*` 클래스 아이콘은 footer 3곳, breadcrumb 1곳) | `templates/includes/head.html:30-31`, `includes/footer.html:10-27`, `tags/breadcrumbs.html:11` | 확정 |
| C8 | 검색 백엔드 `wagtail.search.backends.database`는 8.1에 있다(`wagtail/search/backends/database/`). 그러나 8.1의 검색은 `modelsearch` 패키지로 옮겨졌다(`wagtail/search/index.py`가 `from modelsearch.index import *`). 검색 결과(keep.md 9·10)가 같은지는 올려 보고 인덱스를 다시 만든 뒤(`update_index`) 확인해야 한다 | `settings/base.py:179-183`, `search/views.py:25-35`; 8.1 휠 `wagtail/search/` | 구조는 확정 / 결과 동일성은 **추정** |
| C9 | `USE_L10N` 설정은 Django 5.0에서 사라졌다. 남겨 두면 무시되는 것으로 보인다. 정리 대상 | `settings/base.py:152` | **추정** (Django 6 릴리스 노트 확인 필요) |
| C10 | 운영 설정(`production.py`)은 `elasticsearch5` 백엔드(6.0에서 제거), `STATICFILES_STORAGE` · `DEFAULT_FILE_STORAGE`(Django 5.1에서 제거), `whitenoise` · `storages` 를 쓴다. 챌린지는 dev 설정만 다루므로 **범위 밖**. 결정 사항으로 `notes/decisions.md`에 남긴다 | `settings/production.py:54,92,101,110`; 릴리스 노트 6.0 | 확정 |

## 3. 올리면 깨질 수 있는 기능 (notes/keep.md 기준)

| keep.md | 기능 | 위험 | 이유(근거) |
|---|---|---|---|
| 1 | 홈 화면 | 높음 | 홈이 StreamField 본문(`base/models.py:174`)과 추천 섹션을 그린다. C1·C3·C5가 풀려야 뜬다 |
| 2 | 위 메뉴 이동 | 중간 | 메뉴는 `navigation_tags.py`의 `wagtail.core.models`(`:3`)에 기댄다. 메뉴 드롭다운은 bootstrap.js `data-toggle="dropdown"`(`tags/top_menu.html:7`)에 기댄다 |
| 3 | ☰ 모바일 메뉴 | **높음** | `data-toggle="collapse"`가 jQuery 1.12.4 · bootstrap.js 3.3.7에 기댄다(`includes/header.html:8`, `templates/base.html:42-43`). 파이썬 쪽 판 올리기와 무관하게 동작하지만, 정적 파일이 바뀌거나 JS를 갈아치우면 깨진다. 이 기능은 **서버 테스트로 못 지킨다 → 브라우저 확인 또는 JS 테스트가 필요** |
| 4·5·6 | 블로그 순서 · 태그 | 중간 | `BlogIndexPage`는 `RoutablePageMixin`(`blog/models.py:133`)과 django-taggit 2.1→5+ · modelcluster 5.3→6.5+ 를 쓴다. 태그 URL(`/blog/tags/<slug>`)과 순서가 같은지 테스트로 고정해야 한다 |
| 7 | 빵의 원산지 · 종류 | 중간 | 원산지는 `ParentalManyToManyField`(`breads/models.py:5`)라 modelcluster 6 영향권. 원산지가 둘인 빵(Appam, Bhakri)이 같은 순서로 나오는지 본다 |
| 8 | 매장 영업시간 · 상태 | 중간 | `is_open()`이 `datetime.now()`로 비교한다(`locations/models.py:186`) — 코드는 바뀌지 않지만 **현재 시각에 따라 결과가 달라지므로** 테스트에서 시각을 고정해야 한다 |
| 9·10 | 검색 | **높음** | D7(`Query` 경로) + C8(`modelsearch`) 이 겹친다. 결과 집합과 순서가 달라질 수 있다 |
| 11 | 문의 → 감사 화면 | 중간 | `FormPage(AbstractEmailForm)`(`base/models.py:342`). `wagtail.contrib.forms`가 8.0에서 바뀐 부분(`submissions_list_view_class`)은 이 코드가 쓰지 않는다. 폼 필드 마이그레이션(`base/migrations/0005_formfield_clean_name.py`)과 8.1의 forms 마이그레이션이 이어지는지 본다 |
| 12 | 갤러리 | 중간 | 이미지 API와 이미지 렌더링(`{% image %}`)에 기댄다. Pillow 9.5→10+ , Willow 1.4→1.11 로 바뀐다. AVIF · WebP 변환 기본값이 8.0에서 바뀌었다 |
| 13 | 외부 연동 API | 낮음~중간 | `/api/v2/`는 8.1에서 그대로 지원된다(릴리스 노트 8.1 「no changes」; 8.2부터 경고, 9.0 제거 예정). 다만 응답 값이 달라질 수 있다 — 특히 `first_published_at` 형식, `locale`, 항목 순서 |
| 14·16 | 404 · 사이트맵 | 낮음 | `wagtail.contrib.sitemaps`는 8.1에 있다 (`urls.py:8`) |
| 15 | DB 페이지 31 · 이미지 37 | **높음** | Wagtail 코어 마이그레이션이 2.16 → 8.1을 한 번에 지난다. 새 가상환경을 만들기 전에 DB를 `../bakerydemodb.before`로 복사해 둔다. 페이지와 이미지의 수, 그리고 StreamField 본문이 보존되는지(C5)를 올린 뒤 견준다 |

## 4. 한 번에 올려도 되나 (판단 재료)

- 올릴 폭이 크다. 2.16 → 8.1은 5.0(모듈 제거) · 6.0(modeladmin 제거, StreamField 정리) · 7.0 · 8.0 · 8.1 을 한꺼번에 건넌다. 그래도 **코드 변경은 대부분 기계적**이다(import 경로, 패널 이름).
- 단계를 나눠 올리려 해도 D1 때문에 Django · Pillow · Wagtail을 따로 올릴 수 없다. 나누려면 Wagtail 5.2(LTS)를 거쳐야 하는데, 5.2는 Python 3.12를 지원한다(PyPI에 5.2.x 존재). 막히면 이 경로로 후퇴한다.
- 위험이 가장 큰 곳은 ① StreamField 데이터 변환(C5) ② 검색(C8·D7) ③ FontAwesome 정적 파일(D5·C7) ④ ☰ 메뉴 JS(keep.md 3)다.

## 5. 아직 확인하지 못한 것

- Django 6 릴리스 노트의 제거 목록(C9, `USE_L10N` 외 놓친 것이 있는지)
- 2.16 DB를 8.1 코어 마이그레이션이 문제없이 지나는지(C5, 15)
- `modelsearch` 로 바뀐 뒤 SQLite 데이터베이스 검색의 인덱스 재생성 필요 여부(C8)
- 새 판이 원본의 버그를 고쳐 결과가 달라지는 곳 (4부에서 테스트 실패로 드러난다)
