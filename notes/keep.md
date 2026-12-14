# 지킬 기능 체크리스트 (notes/keep.md)

기준: 2022-04-11 원본(Wagtail 2.16.3 · Django 4.0.10)이 실제로 내는 결과. 확인 열: ✔ = 서버(8040)와 DB로 직접 확인, △ = 코드로만 확인(4부 테스트에서 확인).

| # | 유저가 하는 일 → 보이는 결과 | 확인 |
|---|---|---|
| 1 | 홈 `/` 을 연다 → 제목 "Welcome to the Wagtail Bakery!" | ✔ |
| 2 | 위 메뉴 Breads · Locations · Blog · Gallery → 각각 `/breads/` `/locations/` `/blog/` `/gallery/` 이 200으로 열린다 | ✔ |
| 3 | 좁은 창에서 ☰(`navbar-toggle`, jQuery 1.12.4 + bootstrap.js 3.3.7) 를 누른다 → 메뉴가 펼쳐진다 | △ 브라우저 필요 |
| 4 | `/blog/` → 글 6개가 `date_published` 내림차순으로: The Great Icelandic Baking Show, Desserts with Benefits, Bread and Circuses, The Joy of (Baking) Soda, The Greatest Thing Since Sliced Bread, Tracking Wild Yeast *(정정: 처음엔 `get_posts()` 순서로 잘못 적었다 — 실제 화면은 `get_context()`의 `-date_published`)* | ✔ 테스트로 확인 |
| 5 | 블로그 태그 8개(baking, dessert, fermentation, fire, grain, sandwich, soda, yeast) 중 하나를 누른다(`/blog/tags/<slug>`) → 그 태그의 글만 남는다. 예: yeast → Tracking Wild Yeast, Bread and Circuses, The Joy of (Baking) Soda (태그 화면은 인덱스와 달리 날짜순이 아니라 `get_posts()` 순서) | ✔ 테스트로 확인 |
| 6 | 없는 태그를 연다 → `There are no blog posts tagged with "…"` 메시지 | △ |
| 7 | `/breads/` → 빵마다 원산지와 종류. 예: Anadama = United States (New England) · Yeast bread, Anpan = Japan · Sweet bun, Baguette = France · Yeast bread. 원산지가 둘인 빵(Appam, Bhakri)도 있다 | ✔ DB |
| 8 | `/locations/` → 매장마다 영업시간. 매장 페이지는 "This location is currently open" 또는 "Sorry, this location is currently closed" (현재 시각 기준, UTC) | ✔ DB · △ 문구 |
| 9 | `/search/?q=bread` → 빵(Bagel, Black bread)과 블로그 글(Bread and Circuses 외 3) 이 나온다 | ✔ |
| 10 | 맞는 것이 없는 검색어(`q=zzzz`) → "No results found" | ✔ |
| 11 | `/contact-us/` → 입력란 subject · your_name · your_email · purpose(드롭다운) · body. 보내면 감사 화면(`form_page_landing`) | ✔ 폼 · ✔ 테스트로 확인(잘못된 이메일은 폼이 다시 뜨고, 정상 제출은 감사 문구 · 제출 기록 1건 · 메일 1통) |
| 12 | `/gallery/` 이 열린다 | ✔ |
| 13 | `/api/v2/pages/` → total_count 30, 항목마다 id · meta(type · detail_url · html_url · slug · first_published_at · locale) · title. `/api/v2/images/` · `/api/v2/documents/` 도 200 | ✔ |
| 14 | 없는 주소 → 404 화면 | ✔ |
| 15 | DB: 페이지 31 · 이미지 37 (API의 30은 홈 루트를 뺀 공개 페이지 수) | ✔ |
| 16 | `/sitemap.xml` 이 200 | ✔ |

## 메모
- API의 detail_url · html_url 은 Site 설정 때문에 `127.0.0.1:8000` 으로 나온다. 포트를 8040으로 켜도 값이 같다 → 기대값에 그대로 고정한다.
- 매장 영업 상태 문구는 현재 시각에 따라 바뀐다 → 테스트에서 시각을 고정해야 한다.
- 문의 제출은 DB에 FormSubmission을 남긴다 → 실제 DB가 아니라 테스트 DB에서만 확인한다.
