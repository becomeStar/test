"""notes/keep.md 「E. 외부 연동 API, 화면에 바로 안 보이는 결과」 — 한 줄이 테스트 하나."""
import csv
import io
import json
import re
import unittest
import xml.etree.ElementTree as ET
from urllib.parse import urljoin

from django.contrib.auth import get_user_model
from django.core import mail
from django.core.files.base import ContentFile
from django.test import override_settings

from .support import BakeryTestCase, Site, get_page, html, norm, text_of


def api(client, url):
    resp = client.get(url)
    try:
        body = json.loads(resp.content.decode('utf-8'))
    except ValueError:
        body = resp.content.decode('utf-8')
    return {'status': resp.status_code, 'json': body}


def add_document(file_name):
    from wagtail.documents import get_document_model
    doc = get_document_model()(title='Price list')
    doc.file.save(file_name, ContentFile(b'Rye 3.50\nBaguette 2.00\n'), save=False)
    doc.save()
    return doc


def valid_contact(client):
    return client.post('/contact-us/', {
        'subject': 'Hello', 'your_name': 'Kim', 'your_email': 'kim@example.com',
        'purpose': 'Question', 'body': 'Do you bake rye?\nThanks.'})


class IntegrationTests(BakeryTestCase):

    def test_e01_pages_api(self):
        """GET /api/v2/pages/, /pages/{id}/, 걸러 보기(type, fields, search, limit, offset, child_of, locale)."""
        urls = [
            '/api/v2/pages/',
            '/api/v2/pages/62/',
            '/api/v2/pages/?type=breads.BreadPage',
            '/api/v2/pages/?fields=seo_title,search_description',
            '/api/v2/pages/?search=bread',
            '/api/v2/pages/?limit=5&offset=5',
            '/api/v2/pages/?child_of=61',
            '/api/v2/pages/?locale=en',
            '/api/v2/pages/?limit=50',
            '/api/v2/pages/?type=nope.Nope',
        ]
        self.check('E01', {url: api(self.client, url) for url in urls})

    def test_e02_no_model_fields(self):
        """모델 고유 필드는 나오지 않음(api_fields 없음, fields=*도 id/meta/title)."""
        urls = ['/api/v2/pages/?type=breads.BreadPage&fields=*', '/api/v2/pages/34/?fields=*',
                '/api/v2/pages/?type=blog.BlogPage&fields=*']
        observed = {}
        for url in urls:
            body = api(self.client, url)['json']
            items = body['items'] if 'items' in body else [body]
            observed[url] = sorted({key for item in items for key in item})
        self.check('E02', observed)

    def test_e03_find(self):
        """GET /api/v2/pages/find/?html_path= → 302."""
        observed = {}
        for path in ['/blog/', '/breads/anpan/', '/nope/']:
            resp = self.client.get('/api/v2/pages/find/?html_path=' + path)
            observed[path] = {'status': resp.status_code, 'location': resp.get('Location')}
        self.check('E03', observed)

    def test_e04_images_documents_api(self):
        """GET /api/v2/images/, /documents/ (문서는 픽스처에 없어 1건을 더해 본다)."""
        observed = {url: api(self.client, url) for url in
                    ['/api/v2/images/', '/api/v2/images/8/', '/api/v2/documents/']}
        doc = add_document('price-list-e04.txt')
        observed['documents after adding one'] = api(self.client, '/api/v2/documents/')
        observed['document detail'] = api(self.client, '/api/v2/documents/%d/' % doc.pk)
        self.check('E04', observed)

    def test_e05_urls_follow_site(self):
        """API의 detail_url과 html_url이 Site 설정(127.0.0.1:8000) 기준으로 만들어짐."""
        def urls():
            body = api(self.client, '/api/v2/pages/62/')['json']
            return {'detail_url': body['meta']['detail_url'], 'html_url': body['meta']['html_url'],
                    'parent_html_url': body['meta']['parent']['meta']['html_url']}
        observed = {'fixture site 127.0.0.1:8000': urls()}
        site = Site.objects.get()
        site.hostname, site.port = 'bakery.example.com', 443
        site.save()
        observed['site bakery.example.com:443'] = urls()
        self.check('E05', observed)

    def test_e06_sitemap(self):
        """/sitemap.xml"""
        resp = self.client.get('/sitemap.xml')
        ns = {'s': 'http://www.sitemaps.org/schemas/sitemap/0.9'}
        root = ET.fromstring(resp.content)
        observed = {
            'status': resp.status_code,
            'content_type': resp['Content-Type'],
            'urls': [{'loc': u.findtext('s:loc', namespaces=ns), 'lastmod': u.findtext('s:lastmod', namespaces=ns)}
                     for u in root.findall('s:url', ns)],
        }
        self.check('E06', observed)

    def test_e07_document_download(self):
        """/documents/<id>/<파일명> 내려받기 (문서 1건을 더해 본다)."""
        doc = add_document('price-list-e07.txt')
        resp = self.client.get('/documents/%d/price-list-e07.txt' % doc.pk)
        body = b''.join(resp.streaming_content) if resp.streaming else resp.content
        observed = {
            'status': resp.status_code,
            'content_type': resp.get('Content-Type'),
            'content_disposition': resp.get('Content-Disposition'),
            'body': body.decode('utf-8'),
            'wrong file name': self.client.get('/documents/%d/other.txt' % doc.pk).status_code,
        }
        self.check('E07', observed)

    def test_e08_redirects(self):
        """리다이렉트(RedirectMiddleware): 영구(페이지로) · 임시(외부 링크로)."""
        from wagtail.contrib.redirects.models import Redirect
        Redirect.objects.create(old_path=Redirect.normalise_path('/old-about'),
                                redirect_page=get_page('/home/about/'), is_permanent=True)
        Redirect.objects.create(old_path=Redirect.normalise_path('/old-wagtail'),
                                redirect_link='https://wagtail.org/', is_permanent=False)
        observed = {}
        for path in ['/old-about', '/old-about/', '/old-wagtail', '/old-wagtail/', '/never-redirected/']:
            resp = self.client.get(path)
            observed[path] = {'status': resp.status_code, 'location': resp.get('Location')}
        self.check('E08', observed)

    @override_settings(GOOGLE_MAP_API_KEY='TEST-MAP-KEY')
    def test_e09_google_maps_js(self):
        """Google Maps JS(GOOGLE_MAP_API_KEY): 지점 화면이 키를 넣어 지도 스크립트를 부른다."""
        doc = html(self.client.get('/locations/new-york/'))
        scripts = [s for s in doc.find_all('script', src=True) if 'maps.googleapis.com' in s.get('src')]
        observed = {'scripts': [{'src': s.get('src'), 'async': s.has_attr('async'), 'defer': s.has_attr('defer')}
                                for s in scripts]}
        self.check('E09', observed)

    def test_e10_form_submissions_admin(self):
        """이미 받은 문의 기록 보존과 관리자에서 조회 · CSV 내보내기.

        관리자 주소는 판마다 바뀌므로 화면의 링크 글자("Contact Us", "CSV")를 따라간다.
        """
        valid_contact(self.client)  # 픽스처의 1건 + 고정 시각에 보낸 1건
        editor = get_user_model().objects.create_superuser('editor', 'editor@example.com', 'pw')
        self.client.force_login(editor)
        forms = html(self.client.get('/admin/forms/'))
        listing_link = next(a.get('href') for a in forms.find_all('a', href=True)
                            if norm(a.get_text(' ')) == 'Contact Us')
        listing = html(self.client.get(listing_link))
        table = listing.find('table')
        csv_link = next(a.get('href') for a in listing.find_all('a', href=True) if 'CSV' in a.get_text())
        resp = self.client.get(urljoin(listing_link, csv_link))
        body = b''.join(resp.streaming_content) if resp.streaming else resp.content
        observed = {
            # 표의 칸 중 글이 있는 칸만(선택 상자 · 버튼 줄은 판마다 달라서 뺀다)
            'listing rows': [row for row in ([text_of(c) for c in tr.find_all(['th', 'td']) if text_of(c)]
                                             for tr in table.find_all('tr')) if len(row) >= 2],
            'csv': list(csv.reader(io.StringIO(body.decode('utf-8')))),
        }
        self.check('E10', observed)

    def test_e11_contact_mail(self):
        """문의 메일: 받는 주소 us@example.com, 보내는 주소 you@example.com, 제목, 본문."""
        valid_contact(self.client)
        observed = {
            'count': len(mail.outbox),
            'messages': [{
                'subject': m.subject, 'to': m.to, 'from': m.from_email, 'body': m.body.splitlines(),
                'auto_submitted': m.message().get('Auto-Submitted'),
            } for m in mail.outbox],
        }
        self.check('E11', observed)

    @unittest.skip('운영 메일 backend(console): settings/production.py가 설치되지 않은 dj_database_url을 '
                   '불러오고, 운영 범위가 미정이다(notes/request.md)')
    def test_e12_production_mail_backend(self):
        """운영 메일 backend(console)."""
