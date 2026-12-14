"""화면 · API에서 「유저가 보는 결과」를 뽑는 함수 모음.

기대값(tests/expected/*.json)은 2022년 원본이 이 함수들로 낸 결과다.
올린 뒤에도 같은 함수가 같은 결과를 내야 한다.
"""
import re
from datetime import datetime
from unittest import mock

from bs4 import BeautifulSoup
from django.contrib.staticfiles import finders


def soup(response):
    return BeautifulSoup(response.content.decode('utf-8'), 'html.parser')


def text(el):
    return ' '.join(el.get_text(' ').split()) if el is not None else None


def _page_model():
    try:
        from wagtail.models import Page
    except ImportError:
        from wagtail.core.models import Page
    return Page


# ───────────────────────── 메뉴 · 공통 화면 (keep 1 · 2 · 3 · 14)

def status_codes(c):
    urls = ['/', '/blog/', '/breads/', '/locations/', '/gallery/', '/contact-us/',
            '/search/', '/search/?q=bread', '/sitemap.xml',
            '/api/v2/pages/', '/api/v2/images/', '/api/v2/documents/',
            '/nonexistent/', '/blog/nonexistent/']
    out = {u: c.get(u).status_code for u in urls}
    for p in _page_model().objects.live().exclude(depth=1).order_by('path'):
        out['page:' + p.url] = c.get(p.url).status_code
    return out


def home(c):
    s = soup(c.get('/'))
    nav = s.select_one('#main-navigation')
    toggle = s.select_one('button.navbar-toggle')
    return {
        'title_tag': text(s.title),
        'h1': [text(h) for h in s.find_all('h1')],
        'menu': [(text(a), a.get('href')) for a in nav.select('a[href]')] if nav else None,
        'toggle': {k: toggle.get(k) for k in ('data-toggle', 'data-target', 'aria-expanded')} if toggle else None,
        'toggle_target_exists': bool(toggle and s.select_one(toggle.get('data-target', '#none'))),
        'scripts': sorted(sc.get('src') for sc in s.find_all('script') if sc.get('src')),
        'footer_icons': sorted(' '.join(i.get('class', [])) for i in s.select('footer i')),
    }


def static_assets(c):
    paths = ['js/jquery-1.12.4.min.js', 'js/bootstrap.min.js', 'css/bootstrap.min.css',
             'css/main.css', 'img/bread-favicon.ico']
    out = {'static:' + p: bool(finders.find(p)) for p in paths}
    # FontAwesome: 화면이 부르는 CSS가 실제로 있어야 한다(방식은 자유 — 저장소 파일이든 CDN이든)
    s = soup(c.get('/'))
    links = [l.get('href') for l in s.find_all('link', rel='stylesheet')
             if 'fontawesome' in (l.get('href') or '').lower()
             or 'font-awesome' in (l.get('href') or '').lower()]
    ok = []
    for href in links:
        if href.startswith(('http://', 'https://', '//')):
            ok.append(True)
        else:
            ok.append(bool(finders.find(re.sub(r'^/static/', '', href))))
    out['fontawesome_css_links'] = len(links) >= 1
    out['fontawesome_css_all_resolvable'] = bool(ok) and all(ok)
    return out


# ───────────────────────── 블로그 (keep 4 · 5 · 6)

def _blog_titles(s):
    return [text(h) for h in s.select('h2.blog-list-title')]


def blog(c):
    s = soup(c.get('/blog/'))
    tags = [(text(a), a.get('href')) for a in s.select('ul.blog-tags a')]
    out = {'titles': _blog_titles(s), 'tags': tags, 'tag_pages': {}}
    for name, href in tags:
        ts = soup(c.get(href, follow=True))
        out['tag_pages'][href] = {
            'titles': _blog_titles(ts),
            'viewing': text(ts.select_one('span.outline')),
        }
    r = c.get('/blog/tags/nonexistent/')
    out['unknown_tag'] = {'status': r.status_code, 'location': r.get('Location')}
    follow = c.get('/blog/tags/nonexistent/', follow=True)
    out['unknown_tag_messages'] = [str(m) for m in follow.context['messages']]
    return out


def blog_posts(c):
    s = soup(c.get('/blog/'))
    out = {}
    for a in s.select('li.blog-list-item > a'):
        d = soup(c.get(a.get('href')))
        out[a.get('href')] = {
            'h1': [text(h) for h in d.find_all('h1')],
            'tags': [text(t) for t in d.select('ul.tags a')],
            'list_footer': text(a.select_one('.footer')),
        }
    return out


# ───────────────────────── 빵 (keep 7)

def _bread_items(s):
    items = []
    for a in s.select('a.bread-list-item'):
        meta = {}
        for li in a.select('ul.bread-meta li'):
            label = text(li.find('span'))
            meta[label] = text(li).replace(label, '', 1).strip()
        items.append({'title': text(a.find('h2')), 'href': a.get('href'), **meta})
    return items


def breads(c):
    out = {'index_pages': [], 'detail': {}}
    page = 1
    while True:
        r = c.get('/breads/', {'page': page})
        s = soup(r)
        items = _bread_items(s)
        out['index_pages'].append(items)
        has_next = any('page=%d' % (page + 1) in (a.get('href') or '') for a in s.find_all('a'))
        if not has_next or page >= 10:
            break
        page += 1
    for items in out['index_pages']:
        for it in items:
            d = soup(c.get(it['href']))
            meta = {}
            for li in d.select('ul.bread-meta > li'):
                h = li.find('h4')
                if h is None:
                    continue
                label = text(h)
                if label == 'Ingredients':
                    meta[label] = [text(x) for x in li.select('ul li')]
                else:
                    meta[label] = text(li.find('p'))
            out['detail'][it['href']] = {'h1': text(d.find('h1')), **meta}
    return out


# ───────────────────────── 매장 (keep 8)

FROZEN_TIMES = {
    'mon_noon': datetime(2022, 5, 2, 12, 0),
    'tue_late': datetime(2022, 5, 3, 22, 0),
    'wed_early': datetime(2022, 5, 4, 5, 30),
    'sun_noon': datetime(2022, 5, 8, 12, 0),
}


def locations(c):
    s = soup(c.get('/locations/'))
    out = {'index': [text(h) for h in s.find_all(['h2', 'h3']) if text(h)], 'pages': {}}
    hrefs = [a.get('href') for a in s.select('a[href^="/locations/"]') if a.get('href') != '/locations/']
    out['hrefs'] = sorted(set(hrefs))
    for href in out['hrefs']:
        d = soup(c.get(href))
        entry = {
            'h1': text(d.find('h1')),
            'hours': [text(t) for t in d.select('time.location-time')],
            'address': text(d.select_one('address')),
            'open_state': {},
        }
        for label, moment in FROZEN_TIMES.items():
            with mock.patch('bakerydemo.locations.models.datetime') as fake:
                fake.now.return_value = moment
                entry['open_state'][label] = text(soup(c.get(href)).select_one('p.stand-first'))
        out['pages'][href] = entry
    return out


# ───────────────────────── 검색 (keep 9 · 10)

QUERIES = ['bread', 'yeast', 'baking', 'iceland', 'Reykjavik', 'sourdough', 'zzzz', '']


def search(c):
    out = {}
    for q in QUERIES:
        s = soup(c.get('/search/', {'q': q}))
        results = []
        for li in s.select('div.col-md-8 li'):
            h4 = li.find('h4')
            if h4 is None:
                continue
            a = h4.find('a')
            kind = text(h4).replace(text(a), '').strip() if a else text(h4)
            results.append([kind, text(a), a.get('href') if a else None])
        body = text(s.select_one('div.col-md-8'))
        out[q] = {'results': results, 'page_text': body if not results else None}
    return out


# ───────────────────────── 문의 (keep 11)

def _form_fields(s):
    fields = []
    form = s.select_one('div.form-page form')
    for el in form.select('input, textarea, select'):
        if not el.get('name') or el.get('name') in ('csrfmiddlewaretoken',):
            continue
        fields.append([el.name, el.get('name'), el.get('type'), el.get('required') is not None])
    return fields


def _form_data(s, **override):
    form = s.select_one('div.form-page form')
    data = {}
    for el in form.select('input, textarea, select'):
        name = el.get('name')
        if not name or name == 'csrfmiddlewaretoken':
            continue
        if el.name == 'select':
            opts = [o.get('value') for o in el.find_all('option') if o.get('value')]
            data[name] = opts[0] if opts else ''
        elif el.get('type') == 'email':
            data[name] = 'baker@example.com'
        else:
            data[name] = 'test ' + name
    data.update(override)
    return data


def contact(c):
    from django.core import mail
    try:
        from wagtail.contrib.forms.models import FormSubmission
    except ImportError:
        from wagtail.contrib.forms.models import FormSubmission
    s = soup(c.get('/contact-us/'))
    out = {'fields': _form_fields(s), 'h1': [text(h) for h in s.find_all('h1')]}

    bad = c.post('/contact-us/', _form_data(s, your_email='not-an-email'))
    bs = soup(bad)
    out['invalid'] = {
        'status': bad.status_code,
        'still_form': bs.select_one('div.form-page form') is not None,
        'submissions': FormSubmission.objects.count(),
    }

    before = FormSubmission.objects.count()
    good = c.post('/contact-us/', _form_data(s))
    gs = soup(good)
    out['valid'] = {
        'status': good.status_code,
        'thanks': text(gs.select_one('div.form-page-thanks')),
        'no_form': gs.select_one('div.form-page form') is None,
        'submissions_added': FormSubmission.objects.count() - before,
        'mails': len(mail.outbox),
    }
    return out


# ───────────────────────── 갤러리 (keep 12)

def gallery(c):
    s = soup(c.get('/gallery/'))
    imgs = [i for i in s.find_all('img') if not i.find_parent(['header', 'footer', 'nav'])]
    return {
        'h1': [text(h) for h in s.find_all('h1')],
        'img_count': len(imgs),
        'alts': sorted(i.get('alt') or '' for i in imgs),
    }


# ───────────────────────── 외부 연동 API (keep 13)

def api(c):
    from bakerydemo.blog.models import BlogPage
    from bakerydemo.breads.models import BreadPage
    first_blog = BlogPage.objects.order_by('pk').first().pk
    first_bread = BreadPage.objects.order_by('pk').first().pk
    from wagtail.images.models import Image
    first_image = Image.objects.order_by('pk').first().pk
    urls = [
        '/api/v2/pages/',
        '/api/v2/pages/?type=blog.BlogPage&fields=title,date_published,tags',
        '/api/v2/pages/?type=breads.BreadPage&fields=title,origin,bread_type',
        '/api/v2/pages/?type=locations.LocationPage&fields=title,address',
        '/api/v2/pages/?search=bread',
        '/api/v2/pages/?order=title&limit=5&offset=3',
        '/api/v2/pages/%d/' % first_blog,
        '/api/v2/pages/%d/' % first_bread,
        '/api/v2/images/',
        '/api/v2/images/%d/' % first_image,
        '/api/v2/documents/',
        '/api/v2/pages/999999/',
        '/api/v2/pages/?type=no.Such',
    ]
    out = {}
    for u in urls:
        r = c.get(u)
        try:
            body = r.json()
        except Exception:
            body = r.content.decode('utf-8', 'replace')[:300]
        out[u] = {'status': r.status_code, 'body': body}
    return out


# ───────────────────────── 데이터 (keep 15) · 사이트맵 (keep 16)

def data(c):
    from bakerydemo.blog.models import BlogPage
    from bakerydemo.breads.models import BreadPage, Country, BreadType, BreadIngredient
    from bakerydemo.locations.models import LocationPage, LocationOperatingHours
    from bakerydemo.base.models import People, FormField
    from taggit.models import Tag
    from wagtail.images.models import Image
    try:
        from wagtail.models import Site
    except ImportError:
        from wagtail.core.models import Site
    Page = _page_model()
    return {
        'pages': Page.objects.count(),
        'live_pages': Page.objects.live().count(),
        'images': Image.objects.count(),
        'blog_pages': BlogPage.objects.count(),
        'bread_pages': BreadPage.objects.count(),
        'location_pages': LocationPage.objects.count(),
        'hours': LocationOperatingHours.objects.count(),
        'countries': Country.objects.count(),
        'bread_types': BreadType.objects.count(),
        'ingredients': BreadIngredient.objects.count(),
        'people': People.objects.count(),
        'form_fields': FormField.objects.count(),
        'tags': Tag.objects.count(),
        'page_titles': list(Page.objects.order_by('path').values_list('title', flat=True)),
        'sites': list(Site.objects.values_list('hostname', 'port', 'is_default_site')),
    }


def sitemap(c):
    r = c.get('/sitemap.xml')
    locs = sorted(re.findall(r'<loc>([^<]+)</loc>', r.content.decode('utf-8')))
    return {'status': r.status_code, 'count': len(locs), 'locs': locs}


ALL = ['status_codes', 'home', 'static_assets', 'blog', 'blog_posts', 'breads', 'locations',
       'search', 'contact', 'gallery', 'api', 'data', 'sitemap']
