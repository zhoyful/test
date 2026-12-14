"""테스트 공통 준비 — 예제 데이터(fixture)를 테스트 DB에 올리고 미디어 폴더를 임시로 복사한다.

앱 코드가 아니라 데이터만 올린다. 판이 바뀌어도 같은 방식으로 돈다:
 - 옛 앱 라벨의 검색 기록(wagtailsearch.query 등)은 테스트에 필요 없어 뺀다.
"""
import json
import os
import shutil
import tempfile

from django.conf import settings
from django.core.management import call_command
from django.test import TestCase, override_settings

FIXTURE_DIR = os.path.join(settings.PROJECT_DIR, 'base', 'fixtures')
FIXTURE_FILE = os.path.join(FIXTURE_DIR, 'bakerydemo.json')
FIXTURE_MEDIA = os.path.join(FIXTURE_DIR, 'media')
EXPECTED_DIR = os.path.join(os.path.dirname(__file__), 'expected')

# 화면 · API 결과와 무관한 기록 — 판마다 앱 라벨이 달라져 올리면 loaddata가 깨진다
SKIP_MODELS = {
    'wagtailsearch.query',
    'wagtailsearch.querydailyhits',
    'wagtailforms.formsubmission',
}


def expected(name):
    with open(os.path.join(EXPECTED_DIR, name + '.json'), encoding='utf-8') as f:
        return json.load(f)


def _imports():
    try:
        from wagtail.models import Page, Site
    except ImportError:  # Wagtail < 3
        from wagtail.core.models import Page, Site
    return Page, Site


def load_data():
    Page, Site = _imports()
    with open(FIXTURE_FILE, encoding='utf-8') as f:
        objects = json.load(f)
    objects = [o for o in objects if o['model'] not in SKIP_MODELS]
    tmp = tempfile.NamedTemporaryFile('w', suffix='.json', delete=False, encoding='utf-8')
    try:
        json.dump(objects, tmp)
        tmp.close()
        # load_initial_data 와 같은 순서: 기본 사이트 · 환영 페이지를 지우고 올린다
        if Site.objects.filter(hostname='localhost').exists():
            Site.objects.get(hostname='localhost').delete()
        if Page.objects.filter(title='Welcome to your new Wagtail site!').exists():
            Page.objects.get(title='Welcome to your new Wagtail site!').delete()
        call_command('loaddata', tmp.name, verbosity=0)
        call_command('update_index', verbosity=0)
    finally:
        os.unlink(tmp.name)


class BakeryTestCase(TestCase):
    @classmethod
    def setUpClass(cls):
        cls._media_dir = tempfile.mkdtemp(prefix='bakery-media-')
        shutil.copytree(FIXTURE_MEDIA, cls._media_dir, dirs_exist_ok=True)
        cls._media_override = override_settings(MEDIA_ROOT=cls._media_dir)
        cls._media_override.enable()
        super().setUpClass()

    @classmethod
    def tearDownClass(cls):
        super().tearDownClass()
        cls._media_override.disable()
        shutil.rmtree(cls._media_dir, ignore_errors=True)

    @classmethod
    def setUpTestData(cls):
        load_data()
