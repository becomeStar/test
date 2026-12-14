"""기능 중심 테스트의 공용 도구.

- 지키는 것은 「옳은 동작」이 아니라 2022년 원본(태그 legacy-start, .venv)의 「지금 동작」이다.
- 기대값은 원본으로 같은 시나리오를 돌린 출력이다(tests/expected/<번호>.json).
  - 받기:  BAKERY_CAPTURE=1 BAKERY_EXPECTED_DIR=<tests/expected 밖의 자리> python manage.py test tests
    (원본 판이 아니면, 또는 자리가 tests/expected/이면 받지 않는다. 옮기는 것은 사람이 한다)
  - 견주기: python manage.py test   (기본 자리는 tests/expected/, BAKERY_EXPECTED_DIR로 바꿀 수 있다)
- 견주는 것은 유저가 보는 글, 순서, 링크다. 공백, 태그 구조, 이미지 변환본의 해시는 견주지 않는다.
- 원본의 버그는 고치지 않고 지킨다. 테스트 안에 「원본 버그(지킴)」로 적는다.
"""
import datetime
import importlib
import json
import os
import re
import shutil
import sys
import tempfile
from contextlib import contextmanager
from unittest import mock

from bs4 import BeautifulSoup
from bs4.element import NavigableString, Tag
from django.conf import settings
from django.core.management import call_command
from django.test import TestCase, override_settings
from django.urls import clear_url_caches

try:  # Wagtail 3.0 이후
    from wagtail.models import Page, Site
except ImportError:  # Wagtail 2.16(원본)
    from wagtail.core.models import Page, Site

FIXTURE = os.path.join(settings.PROJECT_DIR, 'base', 'fixtures', 'bakerydemo.json')
FIXTURE_MEDIA = os.path.join(settings.PROJECT_DIR, 'base', 'fixtures', 'media')
EXPECTED_DIR = os.environ.get('BAKERY_EXPECTED_DIR') or os.path.join(
    os.path.dirname(os.path.abspath(__file__)), 'expected')
CAPTURE = os.environ.get('BAKERY_CAPTURE') == '1'

UTC = datetime.timezone.utc
# 고정 시각: 2026-12-14(월) 10:00 UTC. 원본의 TIME_ZONE은 UTC다.
FROZEN = datetime.datetime(2026, 12, 14, 10, 0, tzinfo=UTC)
# 테스트에서 새로 만드는 페이지의 발행 시각(픽스처의 2019년 페이지보다 뒤)
PUBLISHED = datetime.datetime(2026, 1, 1, 9, 0, tzinfo=UTC)

ORIGINAL = {'wagtail': '2.16.3', 'django': '4.0.10', 'python': (3, 10)}


def check_original():
    """기대값은 원본에서만 받는다."""
    import django
    import wagtail
    actual = (wagtail.__version__, django.get_version(), sys.version_info[:2])
    wanted = (ORIGINAL['wagtail'], ORIGINAL['django'], ORIGINAL['python'])
    if actual != wanted:
        raise RuntimeError(
            '기대값은 원본(Wagtail 2.16.3 · Django 4.0.10 · Python 3.10)에서만 받는다. '
            '지금: Wagtail %s · Django %s · Python %s.%s' % (actual[0], actual[1], *actual[2]))


# ---------------------------------------------------------------- 화면 읽기

SKIP_TAGS = {'script', 'style', 'noscript', 'template', 'head', 'title'}


def norm(value):
    return ' '.join(str(value).split()) if value is not None else None


def html(resp):
    return BeautifulSoup(resp.content.decode('utf-8'), 'html.parser')


BLOCK_TAGS = {
    'address', 'article', 'blockquote', 'br', 'dd', 'div', 'dl', 'dt', 'figcaption', 'figure',
    'footer', 'form', 'h1', 'h2', 'h3', 'h4', 'h5', 'h6', 'header', 'hr', 'label', 'li', 'main',
    'nav', 'ol', 'option', 'p', 'section', 'select', 'table', 'td', 'th', 'tr', 'ul',
}


def _walk(node, parts):
    for child in node.children:
        if isinstance(child, Tag):
            if child.name in SKIP_TAGS:
                continue
            block = child.name in BLOCK_TAGS
            if block:
                parts.append(' ')
            _walk(child, parts)
            if block:
                parts.append(' ')
        elif type(child) is NavigableString:
            parts.append(str(child))


def text_of(el):
    """유저가 보는 글(공백은 하나로, 블록 요소 사이는 띄운다). script · style · 주석은 뺀다."""
    if el is None:
        return None
    if type(el) is NavigableString:
        return norm(el)
    parts = []
    _walk(el, parts)
    return norm(''.join(parts))


def src(url):
    """이미지 주소를 판과 무관한 꼴로: 변환본이면 「원본 파일|크기 지정」, 아니면 그대로.

    변환본 파일 이름(잘림, 해시, 겹칠 때 붙는 임의 글자)은 판마다 달라서 견주지 않는다.
    """
    if not url or not url.startswith(settings.MEDIA_URL + 'images/'):
        return url
    from wagtail.images import get_image_model
    rel = url[len(settings.MEDIA_URL):]
    rendition = get_image_model().get_rendition_model().objects.filter(file=rel).first()
    if rendition is None:
        return 'rendition-not-found:' + url
    return '%s|%s' % (rendition.image.file.name, rendition.filter_spec)


def links(el):
    if el is None:
        return []
    return [{'text': text_of(a), 'href': a.get('href')} for a in el.find_all('a', href=True)]


def images(el):
    """보이는 이미지: <img>의 alt · 주소 · 크기, 배경 이미지 주소."""
    if el is None:
        return []
    out = []
    for tag in el.find_all(True):
        if tag.name == 'img':
            out.append({'alt': tag.get('alt'), 'src': src(tag.get('src')),
                        'width': tag.get('width'), 'height': tag.get('height')})
        style = tag.get('style') or ''
        for url in re.findall(r"url\(['\"]?([^'\")]+)['\"]?\)", style):
            out.append({'background': src(url)})
    return out


def title_of(doc):
    return norm(doc.title.string if doc.title else None)


def main(doc):
    return doc.find('main')


def nav_primary(doc):
    return doc.find('nav', attrs={'aria-label': 'Primary site navigation'})


def nav_breadcrumb(doc):
    return doc.find('nav', attrs={'aria-label': 'breadcrumb'})


def screen(resp):
    """한 화면의 요약: 상태, 탭 제목, 본문 글, 본문 링크, 본문 이미지."""
    doc = html(resp)
    body = main(doc)
    return {
        'status': resp.status_code,
        'title': title_of(doc),
        'text': text_of(body),
        'links': links(body),
        'images': images(body),
    }


# ---------------------------------------------------------------- 데이터 · 시각

def stream(*blocks):
    """StreamField 값(JSON 글자). blocks: (type, value) 짝."""
    return json.dumps([{'type': t, 'value': v} for t, v in blocks])


def paragraph(text):
    return stream(('paragraph_block', '<p>%s</p>' % text))


def add_page(parent, page, published=PUBLISHED):
    if page.first_published_at is None:
        page.first_published_at = published
    if getattr(page, 'last_published_at', None) is None:
        page.last_published_at = published
    parent.add_child(instance=page)
    return page


def get_page(url_path):
    return Page.objects.get(url_path=url_path).specific


class FrozenDateTime(datetime.datetime):
    frozen = FROZEN

    @classmethod
    def now(cls, tz=None):
        if tz is None:  # 원본의 지점 영업 여부는 시간대 없는 서버 시각(UTC)을 쓴다
            return cls.frozen.astimezone(UTC).replace(tzinfo=None)
        return cls.frozen.astimezone(tz)


@contextmanager
def frozen_at(when):
    """시각 고정: django.utils.timezone.now 와, 앱 모듈이 직접 부르는 datetime.now."""
    FrozenDateTime.frozen = when
    patches = [mock.patch('django.utils.timezone.now', return_value=when)]
    module = importlib.import_module('bakerydemo.locations.models')
    if isinstance(getattr(module, 'datetime', None), type):
        patches.append(mock.patch.object(module, 'datetime', FrozenDateTime))
    for p in patches:
        p.start()
    try:
        yield
    finally:
        for p in reversed(patches):
            p.stop()
        FrozenDateTime.frozen = FROZEN


@contextmanager
def dev_urls():
    """개발 서버처럼 DEBUG일 때만 붙는 정적 · 업로드 파일 주소를 켠다(urls.py를 다시 읽는다)."""
    def reload_urls():
        clear_url_caches()
        module = sys.modules.get(settings.ROOT_URLCONF)
        if module is not None:
            importlib.reload(module)
        clear_url_caches()
    with override_settings(DEBUG=True):
        reload_urls()
        try:
            yield
        finally:
            pass
    reload_urls()


class FakeEmbedFinder:
    """네트워크 없이 임베드를 돌려주는 finder(WAGTAILEMBEDS_FINDERS 설정으로 끼운다)."""

    def __init__(self, **options):
        pass

    def accept(self, url):
        return url.startswith('https://video.example.com/')

    def find_embed(self, url, max_width=None, max_height=None):
        return {
            'title': 'Example video',
            'author_name': 'Example author',
            'provider_name': 'Example provider',
            'type': 'video',
            'thumbnail_url': None,
            'width': 480,
            'height': 270,
            'html': '<iframe src="%s" title="Example video"></iframe>' % url,
        }


embed_finder_class = FakeEmbedFinder


# ---------------------------------------------------------------- 기반 클래스

class BakeryTestCase(TestCase):
    """원본 서버와 같은 예제 데이터(load_initial_data와 같은 순서)를 넣고, 시각을 고정한다."""

    @classmethod
    def setUpClass(cls):
        cls._media_root = tempfile.mkdtemp(prefix='bakerydemo-test-media-')
        # 원본 이미지만 복사한다(변환본은 테스트가 새로 만든다)
        shutil.copytree(os.path.join(FIXTURE_MEDIA, 'original_images'),
                        os.path.join(cls._media_root, 'original_images'))
        cls._media_override = override_settings(MEDIA_ROOT=cls._media_root)
        cls._media_override.enable()
        super().setUpClass()

    @classmethod
    def tearDownClass(cls):
        super().tearDownClass()
        cls._media_override.disable()
        shutil.rmtree(cls._media_root, ignore_errors=True)

    @classmethod
    def setUpTestData(cls):
        # bakerydemo/base/management/commands/load_initial_data.py 와 같은 순서
        Site.objects.filter(hostname='localhost').delete()
        Page.objects.filter(title='Welcome to your new Wagtail site!').delete()
        call_command('loaddata', FIXTURE, verbosity=0)
        call_command('update_index', verbosity=0, stdout=open(os.devnull, 'w'))

    def setUp(self):
        super().setUp()
        # Wagtail은 사이트 주소 등을 캐시에 둔다. 테스트끼리 섞이지 않게 비운다.
        from django.core.cache import caches
        for cache in caches.all():
            cache.clear()
        self._frozen = frozen_at(FROZEN)
        self._frozen.__enter__()
        self.addCleanup(self._frozen.__exit__, None, None, None)

    # 기대값과 견주기 --------------------------------------------------
    def check(self, key, observed):
        """observed(시나리오 이름 → 관찰값)를 tests/expected/<key>.json 과 견준다."""
        data = json.loads(json.dumps(observed, ensure_ascii=False, default=str))
        path = os.path.join(EXPECTED_DIR, key + '.json')
        if CAPTURE:
            check_original()
            # 받기는 따로 정한 자리에만 한다. tests/expected/는 사람이 옮긴다(CLAUDE.md 「폴더」).
            default = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'expected')
            if not os.environ.get('BAKERY_EXPECTED_DIR') or \
                    os.path.realpath(EXPECTED_DIR) == os.path.realpath(default):
                raise RuntimeError('받기는 BAKERY_EXPECTED_DIR로 tests/expected/ 밖의 자리를 정해야 한다')
            os.makedirs(EXPECTED_DIR, exist_ok=True)
            with open(path, 'w', encoding='utf-8') as f:
                json.dump(data, f, ensure_ascii=False, indent=2)
                f.write('\n')
            return
        if not os.path.exists(path):
            self.fail('기대값 파일이 없다: %s (원본에서 받아야 한다)' % path)
        with open(path, encoding='utf-8') as f:
            expected = json.load(f)
        self.maxDiff = None
        missing = object()
        for scenario in list(expected) + [k for k in data if k not in expected]:
            with self.subTest(scenario=scenario):
                self.assertEqual(
                    expected.get(scenario, missing), data.get(scenario, missing),
                    '%s · %s: 원본 출력과 다르다' % (key, scenario))
