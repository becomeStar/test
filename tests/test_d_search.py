"""notes/keep.md 「D. 검색 /search/」 — 한 줄이 테스트 하나."""
import unittest

from bakerydemo.base.models import StandardPage
from bakerydemo.blog.models import BlogPage
from bakerydemo.breads.models import BreadPage
from bakerydemo.locations.models import LocationPage

from .support import BakeryTestCase, add_page, get_page, html, links, main, paragraph, screen, text_of


def results(resp):
    body = main(html(resp))
    ul = body.find('ul')
    return [{'text': text_of(li), 'links': links(li)} for li in ul.find_all('li', recursive=False)] if ul else []


def query_model():
    # Wagtail 6.0부터 Query는 search_promotions로 옮겨졌다. 원본(2.16)도 이 이름으로 불러올 수 있다.
    from wagtail.contrib.search_promotions.models import Query
    return Query


class SearchTests(BakeryTestCase):

    def add_zebra_pages(self):
        """검색어 zebra가 들어간 페이지: 공개 블로그(제목) · 지점(주소) · 빵(본문), 초안 빵, 일반 페이지."""
        add_page(get_page('/home/blog/'), BlogPage(title='Zebra Blog', slug='zebra-blog', body=paragraph('stripes'),
                                                   search_description='A blog post about zebras.'))
        add_page(get_page('/home/locations/'), LocationPage(title='Striped Bakery', slug='striped',
                                                            address='1 Zebra Street', lat_long='1, 1',
                                                            body=paragraph('stripes')))
        add_page(get_page('/home/breads/'), BreadPage(title='Striped Loaf', slug='striped-loaf',
                                                      body=paragraph('a zebra loaf')))
        add_page(get_page('/home/breads/'), BreadPage(title='Zebra Draft', slug='zebra-draft',
                                                      body=paragraph('zebra'), live=False))
        add_page(get_page('/home/'), StandardPage(title='Zebra Standard', slug='zebra-standard',
                                                  body=paragraph('zebra')))

    def test_d01_search_scope(self):
        """?q= 검색: 공개된 블로그 · 빵 · 지점만. 검색 필드는 블로그(제목, 본문), 빵(제목, 본문), 지점(제목, 주소, 본문)."""
        self.add_zebra_pages()
        observed = {
            'q=bread': results(self.client.get('/search/?q=bread')),
            'q=zebra': results(self.client.get('/search/?q=zebra')),
            'q=stripes (body)': results(self.client.get('/search/?q=stripes')),
        }
        self.check('D01', observed)

    def test_d02_result_order(self):
        """결과 순서는 페이지 트리 순서(DB 검색일 때): 빵 → 지점 → 블로그."""
        self.add_zebra_pages()
        observed = {
            'q=zebra': [r['links'][0]['text'] for r in results(self.client.get('/search/?q=zebra'))],
            'q=bread': [r['links'][0]['text'] for r in results(self.client.get('/search/?q=bread'))],
        }
        self.check('D02', observed)

    def test_d03_paging(self):
        """10개씩 나누고 페이지 번호 보정, 이동 UI는 없음(?page=만)."""
        for n in range(1, 13):
            add_page(get_page('/home/breads/'), BreadPage(title='Paging Loaf %02d' % n, slug='paging-loaf-%02d' % n,
                                                          body=paragraph('pagingword')))
        observed = {}
        for query in ['', '&page=2', '&page=abc', '&page=99']:
            resp = self.client.get('/search/?q=pagingword' + query)
            observed['12 results ' + (query or 'first page')] = {
                'results': [r['links'][0]['text'] for r in results(resp)],
                'links_outside_results': [l for l in links(main(html(resp)))
                                          if not l['href'].startswith('/breads/')],
            }
        self.check('D03', observed)

    def test_d04_labels_and_messages(self):
        """결과 라벨("Blog post:", "Location:", "Bread"), search_description, 안내 문구, 탭 제목.

        원본 동작(지킴): 빵 결과의 라벨은 콜론 없는 "Bread"다.
        원본 버그(지킴): search_results.html의 title 블록이 head.html(include)에 닿지 않아 탭 제목이
        "Search results"가 아니라 "Wagtail demo bakery"다.
        """
        self.add_zebra_pages()
        observed = {
            'q=zebra': screen(self.client.get('/search/?q=zebra')),
            'no query': screen(self.client.get('/search/')),
            'no results': screen(self.client.get('/search/?q=qqqxxxnothing')),
        }
        self.check('D04', observed)

    def test_d05_query_hits(self):
        """검색어 사용 횟수 기록(Query.add_hit): 검색할 때마다 그날 횟수가 1씩 쌓인다. 기존 기록은 그대로."""
        Query = query_model()

        def snapshot():
            return {q.query_string: [[h.date.isoformat(), h.hits] for h in q.daily_hits.order_by('date')]
                    for q in Query.objects.order_by('query_string')}
        observed = {'fixture': snapshot()}
        self.client.get('/search/?q=Bread')
        self.client.get('/search/?q=bread')
        self.client.get('/search/?q=zebra')
        self.client.get('/search/')  # 검색어가 없으면 기록하지 않는다
        observed['after Bread, bread, zebra, (empty)'] = snapshot()
        self.check('D05', observed)

    @unittest.skip('운영 Elasticsearch 검색: ES 서버가 필요하고 운영 범위가 미정이다(notes/request.md)')
    def test_d06_production_elasticsearch(self):
        """운영 Elasticsearch 검색."""

    def test_d07_promotions_not_shown(self):
        """(참고) 추천 검색 결과는 표시하지 않음(지금 동작)."""
        from wagtail.contrib.search_promotions.models import SearchPromotion
        Query = query_model()
        SearchPromotion.objects.create(query=Query.get('bread'), page=get_page('/home/about/'),
                                       sort_order=0, description='Promoted: read about us')
        observed = {'q=bread with a promotion for /about/': screen(self.client.get('/search/?q=bread'))}
        self.check('D07', observed)
