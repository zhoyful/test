# 올리기 보고 (전후 비교)

2026-12-14 · Wagtail 2.16.3 → **8.1.1**, Django 4.0.10 → **6.1.4**, Python 3.10.22 → **3.12.16**

## 완료 조건 넷

| # | 완료 조건 | 결과 | 확인 |
|---|---|---|---|
| 1 | Wagtail 8.1 · Django 6 · Python 3.12 | ✅ 충족 | `.venv312`: Python 3.12.16 · Wagtail 8.1.1 · Django 6.1.4 · Pillow 13.0.0, `pip check` 충돌 없음 |
| 2 | 유저 기능 그대로 | ✅ **18 / 18 통과**(검색 기대값 정정 뒤) · 화면 66쪽 비교 일치 | 아래 「검색 기대값 정정」 |
| 3 | API · 데이터 그대로 | ✅ 충족 (`?search=bread`의 Bagel 오탐만 정정) | 페이지 31 · 이미지 37 그대로, API 응답 JSON 66쪽 비교 일치 |
| 4 | 기준점과 올린 결과 커밋 | ⏳ **사용자 몫** — 커밋 · 태그는 규칙상 내가 하지 않았다 | 아래 「커밋 명령」 |

## 검색 기대값 정정 (A안, 사용자 승인) — 원본의 검색 버그

`test_09_10_search`와 `test_13_api`(`?search=bread` 한 줄만). 새 판이 원본의 버그를 고쳐서 결과가 달라졌다.

| 검색어 | 원본(기대값) | 8.1 | 이유 |
|---|---|---|---|
| `bread` | Bagel, Black bread, Bread and Circuses, … 6건 | **Bagel 빠짐**, 5건 | 원본은 페이지 pk 39(Bagel)를 pk 39인 이미지 「Rye Bread」의 제목으로 잘못 찾았다 |
| `baking` | Bammy, Tracking Wild Yeast, … 5건 | **Bammy 빠짐**, 4건 | 페이지 pk 42(Bammy) ↔ 이미지 pk 42 「Baking Soda」 |

Bagel의 본문 · 소개 · 제목 어디에도 「bread」가 검색 필드로 들어 있지 않고(소개문에도 없다), Bammy도 「baking」이 없다. 원본의 우연한 오탐이다.

선택지 → **A 로 진행함**
- **A (진행함)**: `tests/expected/search.json`의 `bread` · `baking` 두 질의와 `api.json`의 `?search=bread` 한 항목을 8.1이 내는 값으로 바꾼다. 나머지 기대값은 그대로. 바꾼 뒤 `harness/baseline.sha256`을 다시 기록하고 `notes/decisions.md`에 까닭을 남긴다.
- B: 원본의 오탐을 앱 코드로 되살린다. 권하지 않는다(버그를 일부러 만드는 일).
- C: 두 질의를 테스트에서 뺀다. 검색 보호가 줄어 권하지 않는다.

## 풀린 문제

| 문제 | 상태 | 한 일 |
|---|---|---|
| P1 의존성 · Python | ✅ | `requirements/base.txt` 새 범위, `.venv312` |
| P2 `wagtail.core` | ✅ | 9개 파일 import 경로 변경 |
| P3 패널 클래스 | ✅ | `FieldPanel`로 통일, `edit_handlers` → `panels` |
| P4 옛 마이그레이션 import | ✅ | 8개 파일 import · 모듈 경로만 변경 |
| P5 modeladmin · fontawesome | ✅ | `wagtail_modeladmin` 사용, `wagtailfontawesome` 제거 |
| P6 `Query` 이동 | ✅ | `wagtail.contrib.search_promotions.models` |
| P7 StreamField 데이터 | ✅ | 실제 DB 66쪽 렌더링이 올리기 전과 같다 |
| P8 FontAwesome 대체 | ✅ | 4.7 CSS · 글꼴을 `static/fontawesome/`로. 푸터 · breadcrumb 아이콘 테스트 통과 |
| P9 debug-toolbar | ✅ | 9.x |
| P10 검색 결과 | ✅ | 구조는 같고 원본의 오탐 2건(Bagel · Bammy)만 사라짐 — 기대값 정정 |
| P11 ☰ 메뉴 JS | 🔶 부분 | jQuery · bootstrap JS · CSS가 원본과 **바이트 동일**, 단추 · 대상 마크업 테스트 통과. **브라우저에서 실제로 펼쳐지는지는 직접 확인 필요** |
| P12 블로그 · 빵 · 매장 · 문의 · 갤러리 | ✅ | 해당 테스트 모두 통과 |
| P13 API | ✅ | 검색 한 줄 외 JSON 동일 |

## 렌더링 비교 (실제 DB)

올리기 전(원본 `.venv` + 백업 DB)과 올린 뒤(`.venv312` + 올린 DB)에서 66쪽(모든 페이지 + 태그 + 갤러리 + 사이트맵 + API 목록 · 상세)을 저장해 비교했다. 의도한 차이만 있다.
- FontAwesome CSS 경로, Wagtail 7이 붙이는 `w-block-*` 클래스, 이미지 조각 파일명 접미사 — 정규화함
- 정규화 뒤 남은 차이: 문의 폼 `<input>`에 `maxlength="320"`, `<textarea>`에 `aria-describedby` 속성이 붙음 (새 Django · Wagtail이 붙이는 것)

## 확인하지 못한 것

- ☰ 모바일 메뉴 펼침, 메뉴 드롭다운, 푸터 · breadcrumb 아이콘의 **눈으로 본 모양** (브라우저 필요)
- `/admin/` (범위 밖) — 서버가 뜨고 `wagtail_hooks.py`가 로드되는 것까지만 확인
- `settings/production.py` (범위 밖)

## 커밋 명령 (직접 하세요)

기준점(테스트)과 올린 결과를 나눠서 남기면 이 저장소 규칙(「기준점 → 올리기」)이 git에 그대로 보입니다. 올리기 변경과 하네스 · 테스트가 한 작업 트리에 섞여 있으니 아래처럼 나눠 담습니다.

```
cd "/Users/jihokim/Workspace/AI Factory/lab/modernize/bakerydemo"
git add CLAUDE.md .claude harness notes tests
git commit -m "하네스와 기능 중심 테스트 추가"
git tag baseline-tests
git add -A
git commit -m "Wagtail 8.1 · Django 6 · Python 3.12 로 올리기"
git tag upgraded-8.1
```
(`bakerydemodb`와 `.venv*`는 .gitignore에 있어 커밋되지 않는다. 첫 커밋 뒤 `git status`가 올리기 변경을 모두 보여 주는지 확인하세요 — 두 커밋이 섞이면 테스트 기준점의 의미가 약해집니다.)
