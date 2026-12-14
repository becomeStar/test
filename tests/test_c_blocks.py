"""notes/keep.md 「C. 본문 블록」 — 한 줄이 테스트 하나. 블록마다 그 블록만 든 일반 페이지를 만들어 본다."""
from django.test import override_settings

from bakerydemo.base.models import StandardPage

from .support import BakeryTestCase, add_page, get_page, html, main, screen, stream


class BlockTests(BakeryTestCase):

    def page_with(self, slug, *blocks):
        add_page(get_page('/home/'), StandardPage(title='Blocks ' + slug, slug=slug, body=stream(*blocks)))
        return self.client.get('/%s/' % slug)

    def test_c01_heading(self):
        """제목 블록: h2/h3/h4. 크기를 고르지 않으면 출력하지 않음."""
        resp = self.page_with(
            'headings',
            ('heading_block', {'heading_text': 'Heading Two', 'size': 'h2'}),
            ('heading_block', {'heading_text': 'Heading Three', 'size': 'h3'}),
            ('heading_block', {'heading_text': 'Heading Four', 'size': 'h4'}),
            ('heading_block', {'heading_text': 'Heading Without Size', 'size': ''}),
        )
        body = main(html(resp))
        observed = {
            'screen': screen(resp),
            'headings': [[h.name, h.get_text(strip=True)] for h in body.find_all(['h2', 'h3', 'h4', 'h5', 'h6'])],
        }
        self.check('C01', observed)

    def test_c02_paragraph(self):
        """문단 블록: 리치 텍스트, 내부 링크."""
        resp = self.page_with(
            'paragraphs',
            ('paragraph_block', '<p><b>Bold</b> and <i>italic</i> text with an '
                                '<a linktype="page" id="76">internal link</a> and an '
                                '<a href="https://example.com/">external link</a>.</p><p>Second paragraph.</p>'),
        )
        observed = {'screen': screen(resp)}
        self.check('C02', observed)

    def test_c03_image(self):
        """이미지 블록: fill-600x600, "캡션 - 출처"."""
        resp = self.page_with(
            'images',
            ('image_block', {'image': 9, 'caption': 'A loaf', 'attribution': 'Photographer'}),
            ('image_block', {'image': 10, 'caption': '', 'attribution': ''}),
        )
        observed = {'screen': screen(resp)}
        self.check('C03', observed)

    def test_c04_quote(self):
        """인용 블록: 인용한 사람 이름 포함."""
        resp = self.page_with(
            'quotes',
            ('block_quote', {'text': 'Bread is life.', 'attribute_name': 'A Baker'}),
            ('block_quote', {'text': 'Anonymous wisdom.', 'attribute_name': ''}),
        )
        observed = {'screen': screen(resp)}
        self.check('C04', observed)

    @override_settings(WAGTAILEMBEDS_FINDERS=[{'class': 'tests.support'}])
    def test_c05_embed(self):
        """임베드 블록: oEmbed. 네트워크 대신 가짜 finder(tests.support.FakeEmbedFinder)가 HTML을 준다."""
        resp = self.page_with('embeds', ('embed_block', 'https://video.example.com/watch?v=1'))
        body = main(html(resp))
        observed = {
            'screen': screen(resp),
            'iframes': [{'src': f.get('src'), 'title': f.get('title')} for f in body.find_all('iframe')],
        }
        self.check('C05', observed)
