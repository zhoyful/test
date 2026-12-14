"""기능 중심 테스트 — notes/keep.md 의 줄마다 하나 이상.

기대값은 2022년 원본이 실제로 낸 값이다(tests/expected/*.json, tests/capture.py 로 한 번 뽑음).
올리는 동안 이 파일과 expected/ 는 고치지 않는다. 결과가 달라지면 앱 쪽을 맞춘다.
"""
import json

from tests import observe
from tests.support import BakeryTestCase, expected


def norm(value):
    """JSON으로 한 번 오가게 해서 튜플 · 리스트 차이를 없앤다(기대값 파일은 JSON이라서)"""
    return json.loads(json.dumps(value))


class FeatureTests(BakeryTestCase):
    """줄 번호 = notes/keep.md 의 번호"""

    # ── keep 1 · 2 · 14 : 홈 · 메뉴 · 404
    def test_01_home_title(self):
        got = norm(observe.home(self.client))
        self.assertEqual(got['h1'], ['Welcome to the Wagtail Bakery!'])
        self.assertEqual(got['title_tag'], expected('home')['title_tag'])

    def test_02_menu_links(self):
        got = norm(observe.home(self.client))
        self.assertEqual(got['menu'], expected('home')['menu'])
        self.assertEqual([m[1] for m in got['menu'][:4]],
                         ['/breads/', '/locations/', '/blog/', '/gallery/'])

    def test_02_every_page_opens(self):
        self.assertEqual(norm(observe.status_codes(self.client)), expected('status_codes'))

    def test_14_not_found(self):
        self.assertEqual(self.client.get('/nonexistent/').status_code, 404)

    # ── keep 3 : ☰ 모바일 메뉴 — 서버가 낼 수 있는 부분(단추 · 대상 · JS 파일). 실제 펼침은 브라우저로 본다
    def test_03_mobile_menu_markup_and_scripts(self):
        got = norm(observe.home(self.client))
        exp = expected('home')
        self.assertEqual(got['toggle'], exp['toggle'])
        self.assertTrue(got['toggle_target_exists'])
        self.assertEqual(got['scripts'], exp['scripts'])
        assets = observe.static_assets(self.client)
        self.assertTrue(assets['static:js/jquery-1.12.4.min.js'])
        self.assertTrue(assets['static:js/bootstrap.min.js'])

    # ── keep 4 · 5 · 6 : 블로그
    def test_04_blog_order(self):
        got = norm(observe.blog(self.client))
        self.assertEqual(got['titles'], expected('blog')['titles'])

    def test_05_blog_tags_filter(self):
        got = norm(observe.blog(self.client))
        exp = expected('blog')
        self.assertEqual(got['tags'], exp['tags'])
        self.assertEqual(got['tag_pages'], exp['tag_pages'])

    def test_06_unknown_tag(self):
        got = norm(observe.blog(self.client))
        exp = expected('blog')
        self.assertEqual(got['unknown_tag'], exp['unknown_tag'])
        self.assertEqual(got['unknown_tag_messages'], exp['unknown_tag_messages'])

    def test_04_blog_posts(self):
        self.assertEqual(norm(observe.blog_posts(self.client)), expected('blog_posts'))

    # ── keep 7 : 빵의 원산지 · 종류
    def test_07_breads(self):
        self.assertEqual(norm(observe.breads(self.client)), expected('breads'))

    # ── keep 8 : 매장 영업시간 · 영업 상태 (시각을 고정해서)
    def test_08_locations(self):
        self.assertEqual(norm(observe.locations(self.client)), expected('locations'))

    # ── keep 9 · 10 : 검색
    def test_09_10_search(self):
        self.assertEqual(norm(observe.search(self.client)), expected('search'))

    # ── keep 11 : 문의
    def test_11_contact(self):
        self.assertEqual(norm(observe.contact(self.client)), expected('contact'))

    # ── keep 12 : 갤러리
    def test_12_gallery(self):
        self.assertEqual(norm(observe.gallery(self.client)), expected('gallery'))

    # ── keep 13 : 외부 연동 API
    def test_13_api(self):
        self.assertEqual(norm(observe.api(self.client)), expected('api'))

    # ── keep 15 : 데이터
    def test_15_data(self):
        self.assertEqual(norm(observe.data(self.client)), expected('data'))

    # ── keep 16 : 사이트맵
    def test_16_sitemap(self):
        self.assertEqual(norm(observe.sitemap(self.client)), expected('sitemap'))

    # ── P8 : 아이콘 CSS · 정적 파일
    def test_p8_static_assets_and_icons(self):
        self.assertEqual(norm(observe.static_assets(self.client)), expected('static_assets'))
        self.assertEqual(observe.home(self.client)['footer_icons'], expected('home')['footer_icons'])
