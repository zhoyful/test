# tests/ — 기능 중심 테스트

| 파일 | 역할 |
|---|---|
| `test_features.py` | keep.md 줄마다 하나 이상의 테스트 |
| `observe.py` | 화면 · API에서 유저가 보는 결과를 뽑는 함수 |
| `support.py` | 예제 데이터(fixture)를 테스트 DB에 올리는 준비 |
| `capture.py` | 기대값을 2022년 원본에서 뽑는 도구 — **한 번만** 돌렸다. 기준점 뒤로는 돌리지 않는다 |
| `expected/*.json` | 원본이 실제로 낸 결과(기대값) — **고치지 않는다** |

keep.md → 테스트

| keep | 테스트 |
|---|---|
| 1 | test_01_home_title |
| 2 | test_02_menu_links · test_02_every_page_opens |
| 3 | test_03_mobile_menu_markup_and_scripts (실제 펼침은 브라우저) |
| 4 | test_04_blog_order · test_04_blog_posts |
| 5 | test_05_blog_tags_filter |
| 6 | test_06_unknown_tag |
| 7 | test_07_breads |
| 8 | test_08_locations (시각 고정) |
| 9 · 10 | test_09_10_search |
| 11 | test_11_contact |
| 12 | test_12_gallery |
| 13 | test_13_api |
| 14 | test_14_not_found |
| 15 | test_15_data |
| 16 | test_16_sitemap |
| P8 | test_p8_static_assets_and_icons |

실행: `<python> manage.py test` (원본은 `.venv/bin/python`)
