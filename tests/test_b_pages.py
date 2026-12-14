"""notes/keep.md 「B. 페이지 종류별 화면」 — 한 줄이 테스트 하나."""
import datetime
import re

from bakerydemo.base.models import HomePage
from bakerydemo.blog.models import BlogPage
from bakerydemo.breads.models import BreadPage
from bakerydemo.locations.models import LocationOperatingHours, LocationPage

from .support import (
    UTC, BakeryTestCase, Page, add_page, frozen_at, get_page, html, main, paragraph,
    screen, text_of,
)

TWENTY_WORDS = ('one two three four five six seven eight nine ten '
                'eleven twelve thirteen fourteen fifteen sixteen seventeen eighteen nineteen twenty')


def status(resp):
    return {'status': resp.status_code, 'location': resp.get('Location')}


class PageScreenTests(BakeryTestCase):

    def test_b01_home(self):
        """홈: 히어로 문구와 이동 버튼(링크가 없으면 글자만), 홍보 영역(값이 있을 때만), 본문 블록,
        추천 섹션 3개(최대 4/3/6개, 2번 섹션은 소개 15단어)."""
        observed = {'fixture': screen(self.client.get('/'))}
        # 섹션 상한보다 자식이 많게: 빵 11 > 4, 지점 6 > 3, 블로그 6 → 7 > 6. 2번 섹션의 첫 지점 소개를 20단어로.
        add_page(get_page('/home/blog/'), BlogPage(
            title='Seventh Post', slug='seventh-post', introduction='seventh', body=paragraph('seventh')))
        LocationPage.objects.filter(slug='new-york').update(introduction=TWENTY_WORDS)
        observed['sections_over_limit_and_long_intro'] = screen(self.client.get('/'))
        # 이동 버튼에 링크가 없고, 홍보 영역의 값이 모두 비었을 때
        HomePage.objects.filter(pk=get_page('/home/').pk).update(
            hero_cta_link=None, promo_image=None, promo_title='', promo_text='')
        observed['no_cta_link_no_promo'] = screen(self.client.get('/'))
        self.check('B01', observed)

    def test_b02_bread_index(self):
        """빵 목록: 최근 발행순, 12개씩, 잘못된 ?page=는 첫 페이지로 · 범위 밖은 마지막 페이지로,
        카드에 원산지와 종류, 이전/다음/번호 UI(2개 이상일 때만).

        원본 버그(지킴): 번호 링크가 "?page=&page=2" 꼴이다(pagination.html의 query_string이 비어 있음).
        원본 동작(지킴): 번호 UI는 「페이지가 2개 이상」이 아니라 「빵이 2개 이상」일 때 나온다.
        """
        breads = get_page('/home/breads/')
        add_page(breads, BreadPage(title='Newest Plain Bread', slug='newest-plain-bread',
                                   body=paragraph('plain')),
                 published=datetime.datetime(2026, 2, 1, tzinfo=UTC))
        add_page(breads, BreadPage(title='Second Newest Bread', slug='second-newest-bread',
                                   body=paragraph('second')),
                 published=datetime.datetime(2026, 1, 15, tzinfo=UTC))
        observed = {}
        for query in ['', '?page=2', '?page=abc', '?page=99']:
            observed['13 breads ' + (query or 'first page')] = screen(self.client.get('/breads/' + query))
        Page.objects.filter(url_path__startswith='/home/breads/', depth=4).exclude(
            url_path='/home/breads/anpan/').update(live=False)
        observed['1 bread'] = screen(self.client.get('/breads/'))
        self.check('B02', observed)

    def test_b03_bread_page(self):
        """빵 상세: 원산지, 종류, 재료, 본문, 이미지."""
        # 픽스처의 빵에는 재료가 하나도 없어서, 원산지 · 종류 · 재료 · 이미지를 모두 가진 빵을 더한다.
        from bakerydemo.breads.models import BreadIngredient, BreadType, Country
        from wagtail.images import get_image_model
        full = add_page(get_page('/home/breads/'), BreadPage(
            title='Full Bread', slug='full-bread', introduction='Has everything.',
            origin=Country.objects.order_by('pk').first(), bread_type=BreadType.objects.order_by('pk').first(),
            image=get_image_model().objects.get(pk=9), body=paragraph('full body')))
        full.ingredients.set(BreadIngredient.objects.order_by('pk')[:3])
        full.save()
        observed = {
            '/breads/anpan/': screen(self.client.get('/breads/anpan/')),
            'origin, type, 3 ingredients, image': screen(self.client.get('/breads/full-bread/')),
        }
        add_page(get_page('/home/breads/'), BreadPage(
            title='Bare Bread', slug='bare-bread', introduction='No origin, type, image or ingredients.',
            body=paragraph('bare body')))
        observed['no origin, type, ingredients, image'] = screen(self.client.get('/breads/bare-bread/'))
        self.check('B03', observed)

    def test_b04_location_index(self):
        """지점 목록: 이름순, 카드에 이미지와 주소, google.com/maps/?q=<좌표>를 새 탭으로 여는 Map 버튼."""
        observed = {'fixture': screen(self.client.get('/locations/'))}
        index = get_page('/home/locations/')
        add_page(index, LocationPage(title='Aardvark Bakery', slug='aardvark', address='1 Aardvark Way',
                                     lat_long='51.5, -0.12', body=paragraph('aardvark')))
        add_page(index, LocationPage(title='Draft Bakery', slug='draft-bakery', address='Hidden',
                                     lat_long='1, 1', body=paragraph('draft'), live=False))
        doc = html(self.client.get('/locations/'))
        observed['new first by name, draft hidden'] = screen(self.client.get('/locations/'))
        observed['map buttons'] = [{'text': text_of(a), 'href': a.get('href'), 'target': a.get('target')}
                                   for a in main(doc).find_all('a', href=re.compile('google'))]
        self.check('B04', observed)

    def test_b05_location_page(self):
        """지점 상세: 주소(줄바꿈 유지), 요일별 영업시간("Closed" 표시), 영업 중 여부(서버 시각,
        휴무 체크는 보지 않음), openingHours 마이크로데이터, Google 지도(마커, 줌 15, 스크롤 줌 끔).

        원본 버그(지킴): 영업 중 여부는 「휴무」 체크를 보지 않는다(같은 요일에 시간이 맞으면 영업 중).
        """
        def observe():
            doc = html(self.client.get('/locations/new-york/'))
            address = main(doc).find('address')
            script = ' '.join(s.string or '' for s in doc.find_all('script') if not s.get('src'))
            return {
                'screen': screen(self.client.get('/locations/new-york/')),
                'address_lines': [l.strip() for l in address.get_text('\n').split('\n') if l.strip()],
                'opening_hours_microdata': [t.get('datetime') for t in doc.find_all(attrs={'itemprop': 'openingHours'})],
                'map': {
                    'lat': re.findall(r'lat:\s*([-\d.]+)', script),
                    'lng': re.findall(r'lng:\s*([-\d.]+)', script),
                    'zoom': re.findall(r'zoom:\s*(\d+)', script),
                    'scrollwheel': re.findall(r'scrollwheel:\s*(\w+)', script),
                    'marker_title': re.findall(r"title:\s*'([^']*)'", script),
                },
            }
        observed = {}
        cases = [
            ('Mon 10:00 (MON 08-18)', datetime.datetime(2026, 12, 14, 10, 0, tzinfo=UTC)),
            ('Mon 19:00 (after closing)', datetime.datetime(2026, 12, 14, 19, 0, tzinfo=UTC)),
            ('Sat 10:00 (SAT closed)', datetime.datetime(2026, 12, 19, 10, 0, tzinfo=UTC)),
        ]
        for name, when in cases:
            with frozen_at(when):
                observed[name] = observe()
        LocationOperatingHours.objects.filter(location__slug='new-york', day='MON').update(closed=True)
        with frozen_at(cases[0][1]):
            observed['Mon 10:00 with MON closed checked'] = observe()
        self.check('B05', observed)

    def test_b06_blog_index(self):
        """블로그 목록: 최신순, 카드(이미지, 소개 15단어, "날짜 by 저자"), 태그 모음, 글이 없을 때 문구."""
        observed = {'fixture': screen(self.client.get('/blog/'))}
        Page.objects.filter(url_path__startswith='/home/blog/', depth=4).update(live=False)
        observed['no posts'] = screen(self.client.get('/blog/'))
        self.check('B06', observed)

    def test_b07_blog_tag_archive(self):
        """블로그 태그별 목록: "Viewing all blog posts by <태그>", 정렬 없음, 없는 태그는 메시지와 함께
        /blog/로, /blog/tags/는 /blog/로.

        원본 버그(지킴): 태그 화면의 제목(<h1>)이 비어 있고 태그 모음이 나오지 않는다(템플릿에 page가 없음).
        """
        observed = {
            '/blog/tags/yeast/': screen(self.client.get('/blog/tags/yeast/')),
            '/blog/tags/baking/': screen(self.client.get('/blog/tags/baking/')),
            '/blog/tags/': status(self.client.get('/blog/tags/')),
            '/blog/tags/nope/': status(self.client.get('/blog/tags/nope/')),
        }
        self.check('B07', observed)

    def test_b08_blog_page(self):
        """블로그 글: 부제(히어로), 게시일, 저자 아바타(50x50)와 이름, 태그 링크(부모 주소 + tags/<slug>), 본문."""
        observed = {'/blog/wild-yeast/': screen(self.client.get('/blog/wild-yeast/'))}
        add_page(get_page('/home/blog/'), BlogPage(
            title='Bare Post', slug='bare-post', subtitle='', introduction='',
            body=paragraph('bare post body')))
        observed['no image, subtitle, date, authors, tags'] = screen(self.client.get('/blog/bare-post/'))
        self.check('B08', observed)

    def test_b09_gallery(self):
        """갤러리: 컬렉션 이미지 그리드, 이미지 제목이 캡션, 본문은 출력하지 않음(지금 동작)."""
        observed = {'fixture': screen(self.client.get('/gallery/'))}
        from bakerydemo.base.models import GalleryPage
        gallery = GalleryPage.objects.get(slug='gallery')
        gallery.body = paragraph('GALLERY BODY TEXT')
        gallery.save()
        observed['with body'] = screen(self.client.get('/gallery/'))
        self.check('B09', observed)

    def test_b10_contact_form(self):
        """문의 폼: 항목 5개(모두 필수), * 표시와 도움말, CSRF, 오류 메시지는 Subject 것만,
        제출하면 저장 · 메일 발송 · 감사 페이지(같은 주소).

        원본 동작(지킴): 오류 메시지는 Subject 항목 것만 보인다.
        """
        from wagtail.contrib.forms.models import FormSubmission
        doc = html(self.client.get('/contact-us/'))
        form = main(doc).find('form')
        fields = []
        for el in form.find_all(['input', 'select', 'textarea']):
            fields.append({
                'tag': el.name, 'name': el.get('name'), 'type': el.get('type'),
                'value': None if el.get('name') == 'csrfmiddlewaretoken' else el.get('value'),
                'required': el.has_attr('required'),
                'options': [text_of(o) for o in el.find_all('option')],
            })
        observed = {
            'form screen': screen(self.client.get('/contact-us/')),
            'form fields': fields,
            'form method': form.get('method'),
            'form action': form.get('action'),
        }
        before = FormSubmission.objects.count()
        observed['empty submit'] = screen(self.client.post('/contact-us/', {}))
        observed['empty submit saved'] = FormSubmission.objects.count() - before
        resp = self.client.post('/contact-us/', {
            'subject': 'Hello', 'your_name': 'Kim', 'your_email': 'kim@example.com',
            'purpose': 'Question', 'body': 'Do you bake rye?'})
        observed['valid submit'] = screen(resp)
        observed['valid submit redirect'] = resp.get('Location')
        observed['valid submit saved'] = FormSubmission.objects.count() - before
        self.check('B10', observed)

    def test_b11_standard_page(self):
        """일반 페이지: 이미지(width-500), 제목, 본문. introduction은 출력하지 않음(지금 동작)."""
        about = get_page('/home/about/')
        observed = {
            '/about/': screen(self.client.get('/about/')),
            'introduction (not shown)': about.introduction,
        }
        self.check('B11', observed)
