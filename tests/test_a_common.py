"""notes/keep.md 「A. 공통 화면 요소」 — 한 줄이 테스트 하나."""
import re
import unittest
from unittest import mock

from django.contrib.auth import get_user_model
from django.test import Client

from bakerydemo.base.models import FooterText, HomePage, StandardPage

from .support import (
    BakeryTestCase, Page, add_page, dev_urls, get_page, html, images, links, main,
    nav_breadcrumb, nav_primary, norm, paragraph, src, text_of, title_of,
)


def body_bytes(resp):
    data = b''.join(resp.streaming_content) if resp.streaming else resp.content
    resp.close()
    return data


def menu(doc):
    nav = nav_primary(doc)
    items = []
    for li in nav.find('ul').find_all('li', recursive=False):
        first = li.find('a', href=True)
        items.append({
            'text': text_of(first),
            'href': first.get('href'),
            'active': 'active' in (li.get('class') or []),  # 현재 페이지 강조
            'submenu': links(li.find('ul')),
        })
    return items


class CommonScreenTests(BakeryTestCase):

    def test_a01_top_menu(self):
        """상단 메뉴: 메뉴 표시가 켜진 페이지, 드롭다운, 현재 페이지 강조."""
        observed = {}
        observed['bread_detail'] = menu(html(self.client.get('/breads/anpan/')))
        observed['home'] = menu(html(self.client.get('/')))
        # 드롭다운: 메뉴 표시가 켜진 자식이 있을 때. 초안은 메뉴에 나오지 않는다.
        Page.objects.filter(url_path='/home/breads/anpan/').update(show_in_menus=True)
        home = get_page('/home/')
        add_page(home, StandardPage(title='Draft In Menu', slug='draft-in-menu', live=False,
                                    show_in_menus=True, body=paragraph('draft')))
        observed['dropdown_and_draft'] = menu(html(self.client.get('/about/')))
        self.check('A01', observed)

    def test_a02_breadcrumbs(self):
        """브레드크럼: 홈과 그 바로 아래에서는 숨김, 마지막 항목은 링크 없음."""
        observed = {}
        for url in ['/', '/breads/', '/breads/anpan/', '/blog/wild-yeast/']:
            nav = nav_breadcrumb(html(self.client.get(url)))
            observed[url] = [
                {'text': text_of(li), 'href': (li.find('a') or {}).get('href') if li.find('a') else None}
                for li in nav.find_all('li')
            ] if nav else None
        self.check('A02', observed)

    def test_a03_footer_text(self):
        """푸터 문구(FooterText 스니펫). 없으면 빈 칸."""
        observed = {'fixture': text_of(html(self.client.get('/')).find('footer'))}
        FooterText.objects.all().delete()
        observed['no_footer_text'] = text_of(html(self.client.get('/')).find('footer'))
        self.check('A03', observed)

    def test_a04_footer_links(self):
        """푸터 외부 링크 3개(GitHub, Twitter, wagtail.org)."""
        footer = html(self.client.get('/')).find('footer')
        observed = {'links': [{'href': a.get('href'), 'target': a.get('target')}
                              for a in footer.find_all('a', href=True)]}
        self.check('A04', observed)

    def test_a05_font_awesome(self):
        """Font Awesome 아이콘(푸터, 브레드크럼 홈): 쓰인 아이콘이 연결된 CSS에 정의돼 있다."""
        doc = html(self.client.get('/about/'))
        used = sorted({c for tag in doc.find_all(True) for c in (tag.get('class') or [])
                       if c.startswith('fa-')})
        css_urls = [link.get('href') for link in doc.find_all('link', href=True)
                    if 'stylesheet' in (link.get('rel') or [])]
        with dev_urls():
            css = ''
            for url in css_urls:
                if url.startswith('/'):
                    resp = self.client.get(url)
                    if resp.status_code == 200:
                        css += body_bytes(resp).decode('utf-8', 'replace')
        observed = {
            'icons_used': used,
            'defined_in_css': {c: bool(re.search(r'\.%s(?![\w-])' % re.escape(c), css)) for c in used},
        }
        self.check('A05', observed)

    def test_a06_title_meta(self):
        """탭 제목("Wagtail demo bakery" + seo_title/title), meta description."""
        def head(url):
            doc = html(self.client.get(url))
            meta = doc.find('meta', attrs={'name': 'description'})
            return {'title': title_of(doc), 'description': meta.get('content') if meta else None}
        observed = {url: head(url) for url in
                    ['/', '/about/', '/breads/anpan/', '/blog/wild-yeast/', '/search/?q=bread']}
        Page.objects.filter(url_path='/home/about/').update(
            seo_title='About The Bakery (SEO)', search_description='Facts about the demo bakery.')
        observed['/about/ with seo_title and search_description'] = head('/about/')
        self.check('A06', observed)

    def test_a07_logo_toggle(self):
        """로고 → 홈, 모바일 메뉴 토글(jQuery, Bootstrap)."""
        doc = html(self.client.get('/'))
        banner = doc.find(attrs={'role': 'banner'})
        logo = banner.find('a', href=True)
        button = banner.find('button')
        scripts = [s.get('src') for s in doc.find_all('script', src=True)]
        with dev_urls():
            served = {url: self.client.get(url).status_code for url in scripts if url.startswith('/')}
        observed = {
            'logo': {'text': text_of(logo), 'href': logo.get('href')},
            'toggle': {'label': button.get('aria-label'), 'text': text_of(button),
                       'controls': button.get('data-target')},
            'toggled_menu_exists': doc.find(id=(button.get('data-target') or '#').lstrip('#')) is not None,
            'scripts': scripts,
            'scripts_served': served,
        }
        self.check('A07', observed)

    def test_a08_header_search(self):
        """헤더 검색 폼: /search 로 보내면 301로 /search/?q= ."""
        form = html(self.client.get('/')).find('form', attrs={'role': 'search'})
        resp = self.client.get('/search?q=bread')
        observed = {
            'form': {'action': form.get('action'), 'method': form.get('method'),
                     'inputs': [{'name': i.get('name'), 'placeholder': i.get('placeholder')}
                                for i in form.find_all('input')]},
            'submit': {'status': resp.status_code, 'location': resp.get('Location')},
            'after_redirect': title_of(html(self.client.get(resp.get('Location')))),
        }
        self.check('A08', observed)

    def test_a09_messages(self):
        """안내 메시지(예: 없는 태그) — 다음 화면에 한 번만 보인다."""
        resp = self.client.get('/blog/tags/nope/', follow=True)
        doc = html(resp)
        again = html(self.client.get('/blog/'))
        observed = {
            'redirect_chain': [[url, code] for url, code in resp.redirect_chain],
            'message_shown': text_of(doc.find(attrs={'role': 'alertdialog'})),
            'message_on_next_page': text_of(again.find(attrs={'role': 'alertdialog'})),
        }
        self.check('A09', observed)

    def test_a10_userbar(self):
        """편집자용 Wagtail 유저바: 로그인한 편집자에게만 관리자 링크가 보인다."""
        def admin_links(url):
            doc = html(self.client.get(url))
            return [{'text': norm(a.get_text(' ')), 'href': a.get('href')}
                    for a in doc.find_all('a', href=True) if a.get('href').startswith('/admin/')]
        observed = {'anonymous': admin_links('/about/')}
        editor = get_user_model().objects.create_superuser('editor', 'editor@example.com', 'pw')
        self.client.force_login(editor)
        observed['editor'] = admin_links('/about/')
        self.check('A10', observed)

    def test_a11_body_class(self):
        """body class="template-<페이지 종류>"."""
        urls = ['/', '/breads/', '/breads/anpan/', '/locations/', '/locations/new-york/', '/blog/',
                '/blog/wild-yeast/', '/blog/tags/yeast/', '/gallery/', '/contact-us/', '/about/',
                '/search/', '/nonexistent/']
        observed = {}
        for url in urls:
            body = html(self.client.get(url)).find('body')
            observed[url] = (body.get('class') or []) if body else None
        self.check('A11', observed)

    def test_a12_error_pages(self):
        """404 화면(base.html 상속), 500 화면(독립 HTML).

        원본 버그(지킴): 404.html의 title 블록이 head.html(include)에 닿지 않아,
        404 화면의 탭 제목은 "404 - Page not found"가 아니라 "Wagtail demo bakery"다.
        """
        resp = self.client.get('/nonexistent/')
        doc = html(resp)
        observed = {'404': {'status': resp.status_code, 'title': title_of(doc), 'text': text_of(main(doc)),
                            'has_site_menu': nav_primary(doc) is not None}}
        client = Client(raise_request_exception=False)
        with mock.patch.object(HomePage, 'serve', side_effect=RuntimeError('boom')):
            with self.assertLogs('django.request', 'ERROR'):
                resp = client.get('/')
        doc = html(resp)
        observed['500'] = {'status': resp.status_code, 'title': title_of(doc), 'text': text_of(doc.body),
                           'has_site_menu': nav_primary(doc) is not None}
        self.check('A12', observed)

    def test_a13_dev_static_media(self):
        """정적 파일, 업로드 이미지(개발 서버): 홈 화면이 부르는 파일이 모두 열린다."""
        doc = html(self.client.get('/'))
        urls = [l.get('href') for l in doc.find_all('link', href=True)
                if 'stylesheet' in (l.get('rel') or [])]
        urls += [s.get('src') for s in doc.find_all('script', src=True)]
        raw_images = [img.get('src') for img in doc.find_all('img', src=True)]
        raw_images += re.findall(r"url\('([^']+)'\)", ' '.join(t.get('style') or '' for t in doc.find_all(style=True)))
        urls += raw_images
        with dev_urls():
            observed = {'files': [{'url': src(u), 'status': self.client.get(u).status_code}
                                  for u in urls if u.startswith('/')]}
        self.check('A13', observed)

    @unittest.skip('운영 정적 · 이미지 저장소: 운영 범위가 미정이고(notes/request.md) 운영 패키지가 설치돼 있지 않다')
    def test_a14_production_static_media(self):
        """정적 파일, 업로드 이미지: 운영."""
