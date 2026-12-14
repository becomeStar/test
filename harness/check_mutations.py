"""원본의 임시 사본에 버그를 하나씩 넣고, 기존 기능 테스트의 assertion 실패를 확인한다.

실행: .venv/bin/python harness/check_mutations.py
앱·테스트의 미커밋 변경이 있으면 멈춘다. 원본 작업 트리·DB·기대값에는 쓰지 않는다.
"""
import argparse
import datetime
import hashlib
import json
import os
from pathlib import Path
import re
import subprocess
import tempfile
import time

REPO = Path(__file__).resolve().parents[1]
B = 'bakerydemo/'
T = 'bakerydemo/templates/'
A, P, C, D, E = ('tests.test_a_common.CommonScreenTests', 'tests.test_b_pages.PageScreenTests',
                 'tests.test_c_blocks.BlockTests', 'tests.test_d_search.SearchTests',
                 'tests.test_e_integrations.IntegrationTests')
API_SUB = ("from wagtail.api.v2.views import PagesAPIViewSet as _P\n"
           "class PagesAPIViewSet(_P):\n")

# (번호, 넣은 버그(사람이 읽는 말), 테스트, [(파일, 옛 글, 새 글)])
M = [
    ('A01', '메뉴에 초안 페이지도 나온다', A + '.test_a01_top_menu',
     [(B + 'base/templatetags/navigation_tags.py', 'parent.get_children().live().in_menu()', 'parent.get_children().in_menu()')]),
    ('A02', '브레드크럼을 depth 3에서도 숨긴다', A + '.test_a02_breadcrumbs',
     [(B + 'base/templatetags/navigation_tags.py', 'self.depth <= 2', 'self.depth <= 3')]),
    ('A03', '푸터 문구를 20자에서 자른다', A + '.test_a03_footer_text',
     [(B + 'base/templatetags/navigation_tags.py', 'footer_text = FooterText.objects.first().body', 'footer_text = FooterText.objects.first().body[:20]')]),
    ('A04', 'Twitter 링크 주소가 바뀐다', A + '.test_a04_footer_links',
     [(T + 'includes/footer.html', 'https://twitter.com/wagtailcms', 'https://x.com/wagtailcms')]),
    ('A05', 'GitHub 아이콘 클래스가 CSS에 없는 이름이 된다', A + '.test_a05_font_awesome',
     [(T + 'includes/footer.html', 'fa fa-github fa-stack-1x', 'fa fa-githubb fa-stack-1x')]),
    ('A06', 'seo_title을 무시한다', A + '.test_a06_title_meta',
     [(T + 'includes/head.html', '{% if self.seo_title %}', '{% if False %}')]),
    ('A07', '로고 링크가 /home/으로 간다', A + '.test_a07_logo_toggle',
     [(T + 'includes/header.html', '<a href="/" class="logo">', '<a href="/home/" class="logo">')]),
    ('A08', '헤더 검색 폼이 POST로 보낸다', A + '.test_a08_header_search',
     [(T + 'includes/header.html', 'action="/search" method="get"', 'action="/search" method="post"')]),
    ('A09', '없는 태그 메시지를 남기지 않는다', A + '.test_a09_messages',
     [(B + 'blog/models.py', 'messages.add_message(request, messages.INFO, msg)', 'None')]),
    ('A10', '유저바를 빼먹는다', A + '.test_a10_userbar',
     [(T + 'base.html', '{% wagtailuserbar %}', '')]),
    ('A11', 'body class 접두어가 page-로 바뀐다', A + '.test_a11_body_class',
     [(T + 'base.html', 'template-{{ self.get_verbose_name|slugify }}', 'page-{{ self.get_verbose_name|slugify }}')]),
    ('A12', '404 제목 글자가 바뀐다', A + '.test_a12_error_pages',
     [(T + '404.html', '<h1>Page not found</h1>', '<h1>Not found</h1>')]),
    ('A13', '개발 서버가 업로드 파일을 내주지 않는다', A + '.test_a13_dev_static_media',
     [(B + 'urls.py', '    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)\n', '')]),
    ('B01', '추천 섹션 2의 상한이 3 → 4', P + '.test_b01_home',
     [(T + 'base/home_page.html', '|slice:"3"', '|slice:"4"')]),
    ('B02', '빵 목록이 13개씩', P + '.test_b02_bread_index',
     [(B + 'breads/models.py', 'Paginator(self.get_breads(), 12)', 'Paginator(self.get_breads(), 13)')]),
    ('B03', '재료 제목 글자가 바뀐다', P + '.test_b03_bread_page',
     [(T + 'breads/bread_page.html', '<h4>Ingredients</h4>', '<h4>Ingredient</h4>')]),
    ('B04', '지점 목록이 이름 역순', P + '.test_b04_location_index',
     [(B + 'locations/models.py', "self).live().order_by(\n            'title')", "self).live().order_by(\n            '-title')")]),
    ('B05', '영업 중 판단의 마감 비교가 뒤집힌다', P + '.test_b05_location_page',
     [(B + 'locations/models.py', 'closing_time__gte=current_time', 'closing_time__lte=current_time')]),
    ('B06', '블로그 목록이 오래된 순', P + '.test_b06_blog_index',
     [(B + 'blog/models.py', "'-date_published')", "'date_published')")]),
    ('B07', '태그 화면이 그 태그가 없는 글을 보인다', P + '.test_b07_blog_tag_archive',
     [(B + 'blog/models.py', 'posts = posts.filter(tags=tag)', 'posts = posts.exclude(tags=tag)')]),
    ('B08', '글의 태그 링크가 tag/<slug>로 간다', P + '.test_b08_blog_page',
     [(B + 'blog/models.py', "                'tags',\n", "                'tag',\n")]),
    ('B09', '갤러리 캡션이 비어 있다', P + '.test_b09_gallery',
     [(T + 'tags/gallery.html', '<figcaption>{{ img.title }}</figcaption>', '<figcaption></figcaption>')]),
    ('B10', 'Subject 오류 메시지를 보이지 않는다', P + '.test_b10_contact_form',
     [(T + 'base/form_page.html', '{% if form.subject.errors %}', '{% if False %}')]),
    ('B11', '일반 페이지 이미지가 width-400', P + '.test_b11_standard_page',
     [(T + 'base/include/header.html', '{% image page.image width-500 as photo %}', '{% image page.image width-400 as photo %}')]),
    ('C01', 'h3 제목이 h2로 나온다', C + '.test_c01_heading',
     [(T + 'blocks/heading_block.html', '<h3>{{ self.heading_text }}</h3>', '<h2>{{ self.heading_text }}</h2>')]),
    ('C02', '문단의 태그(링크 포함)를 지운다', C + '.test_c02_paragraph',
     [(T + 'blocks/paragraph_block.html', '{{ self }}', '{{ self|striptags }}')]),
    ('C03', '캡션과 출처 사이가 " / "', C + '.test_c03_image',
     [(T + 'blocks/image_block.html', '{{ self.caption }} - {{ self.attribution }}', '{{ self.caption }} / {{ self.attribution }}')]),
    ('C04', '인용한 사람 이름을 빼먹는다', C + '.test_c04_quote',
     [(T + 'blocks/blockquote.html', '{{ self.attribute_name}}', '')]),
    ('C05', '임베드를 출력하지 않는다', C + '.test_c05_embed',
     [(T + 'blocks/embed_block.html', '{{ self }}', '')]),
    ('D01', '지점이 검색 결과에서 빠진다', D + '.test_d01_search_scope',
     [(B + 'search/views.py', 'location_result_ids = [p.page_ptr.id for p in location_results]', 'location_result_ids = []')]),
    ('D02', '결과 순서가 트리 역순', D + '.test_d02_result_order',
     [(B + 'search/views.py', 'Page.objects.live().filter(id__in=page_ids)', "Page.objects.live().filter(id__in=page_ids).order_by('-path')")]),
    ('D03', '검색이 11개씩', D + '.test_d03_paging',
     [(B + 'search/views.py', 'Paginator(search_results, 10)', 'Paginator(search_results, 11)')]),
    ('D04', '블로그 라벨이 "Blog:"', D + '.test_d04_labels_and_messages',
     [(T + 'search/search_results.html', 'Blog post:', 'Blog:')]),
    ('D05', '검색어 횟수를 기록하지 않는다', D + '.test_d05_query_hits',
     [(B + 'search/views.py', '        query.add_hit()', '        pass')]),
    ('D07', '추천 검색 결과가 화면에 나온다', D + '.test_d07_promotions_not_shown',
     [(B + 'search/views.py', "        'search_results': search_results,",
       "        'search_results': search_results,\n        'search_picks': __import__('wagtail.contrib.search_promotions.models', fromlist=['x']).SearchPromotion.objects.all(),"),
      (T + 'search/search_results.html', '<ul>', '<ul>{% for pick in search_picks %}<li>{{ pick.page.title }}</li>{% endfor %}')]),
    ('E01', '페이지 API meta에서 slug가 빠진다', E + '.test_e01_pages_api',
     [(B + 'api.py', 'from wagtail.api.v2.views import PagesAPIViewSet\n',
       API_SUB + "    meta_fields = [f for f in _P.meta_fields if f != 'slug']\n")]),
    ('E02', '빵 API에 introduction 필드가 나온다', E + '.test_e02_no_model_fields',
     [(B + 'breads/models.py', "    ingredients = ParentalManyToManyField('BreadIngredient', blank=True)\n",
       "    ingredients = ParentalManyToManyField('BreadIngredient', blank=True)\n"
       "    api_fields = [__import__('wagtail.api', fromlist=['APIField']).APIField('introduction')]\n")]),
    ('E03', 'find가 아무것도 찾지 못한다', E + '.test_e03_find',
     [(B + 'api.py', 'from wagtail.api.v2.views import PagesAPIViewSet\n',
       API_SUB + "    def find_object(self, queryset, request):\n        return None\n")]),
    ('E04', '문서 API를 등록하지 않는다', E + '.test_e04_images_documents_api',
     [(B + 'api.py', "api_router.register_endpoint('documents', DocumentsAPIViewSet)", '')]),
    ('E05', 'API 주소가 Site가 아닌 고정 주소를 따른다', E + '.test_e05_urls_follow_site',
     [(B + 'settings/base.py', 'WAGTAIL_SITE_NAME = "bakerydemo"',
       'WAGTAIL_SITE_NAME = "bakerydemo"\nWAGTAILAPI_BASE_URL = "http://api.example.com"')]),
    ('E06', '사이트맵이 정상 XML이지만 URL 목록이 비어 있다', E + '.test_e06_sitemap',
     [(B + 'urls.py', "    path('sitemap.xml', sitemap),\n",
       "    path('sitemap.xml', lambda request: __import__('django.http', fromlist=['HttpResponse']).HttpResponse('<urlset xmlns=\"http://www.sitemaps.org/schemas/sitemap/0.9\"></urlset>', content_type='application/xml')),\n")]),
    ('E07', '문서 주소가 /docs/로 바뀐다', E + '.test_e07_document_download',
     [(B + 'urls.py', "path('documents/', include(wagtaildocs_urls))", "path('docs/', include(wagtaildocs_urls))")]),
    ('E08', '리다이렉트 미들웨어를 빼먹는다', E + '.test_e08_redirects',
     [(B + 'settings/base.py', "    'wagtail.contrib.redirects.middleware.RedirectMiddleware',\n", '')]),
    ('E09', '지도 스크립트에 키를 넣지 않는다', E + '.test_e09_google_maps_js',
     [(T + 'locations/location_page.html', '?key={{ google_map_api_key }}&callback=initMap', '?callback=initMap')]),
    ('E10', '문의 목록과 CSV에서 마지막 항목(Body)이 빠진다', E + '.test_e10_form_submissions_admin',
     [(B + 'base/models.py', 'class FormPage(AbstractEmailForm):\n',
       'class FormPage(AbstractEmailForm):\n    def get_data_fields(self):\n        return super().get_data_fields()[:-1]\n\n')]),
    ('E11', '문의 메일 본문이 바뀐다', E + '.test_e11_contact_mail',
     [(B + 'base/models.py', 'class FormPage(AbstractEmailForm):\n',
       "class FormPage(AbstractEmailForm):\n    def render_email(self, form):\n        return 'mutated'\n\n")]),
]


def git(*args):
    return subprocess.check_output(['git', *args], cwd=REPO, text=True).strip()


def hashes(directory):
    return {str(p.relative_to(directory)): hashlib.sha256(p.read_bytes()).hexdigest()
            for p in sorted(directory.rglob('*'))
            if p.is_file() and '__pycache__' not in p.parts}


def run_test(python, directory, label, env):
    started = time.monotonic()
    command = [str(python), '-B', '-W', 'ignore', 'manage.py', 'test', label]
    run = subprocess.run(command, cwd=directory, env=env, capture_output=True,
                         text=True, timeout=120)
    output = run.stdout + run.stderr
    ran = re.search(r'^Ran (\d+) tests? in ', output, re.MULTILINE)
    summary = re.search(r'^(OK(?: \([^\n]*\))?|FAILED \([^\n]*\))$',
                        output, re.MULTILINE)
    return {
        'returncode': run.returncode,
        'ran': int(ran.group(1)) if ran else 0,
        'failures': sum(int(n) for n in re.findall(r'failures=(\d+)', summary.group(0) if summary else '')),
        'errors': sum(int(n) for n in re.findall(r'errors=(\d+)', summary.group(0) if summary else '')),
        'skipped': sum(int(n) for n in re.findall(r'skipped=(\d+)', summary.group(0) if summary else '')),
        'summary': summary.group(0) if summary else 'NO TEST SUMMARY',
        'seconds': round(time.monotonic() - started, 3),
        'output': output,
    }


def baseline_passed(result):
    return result['returncode'] == 0 and result['ran'] == 49 and result['skipped'] == 3


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--python', type=Path, default=REPO / '.venv/bin/python')
    parser.add_argument('--output', type=Path, default=REPO / 'notes/mutation-baseline.json')
    args = parser.parse_args()
    python = args.python.absolute()
    output = args.output.absolute()
    if not python.is_file():
        parser.error('앱 Python이 없다: %s' % python)
    # 결과 파일을 보호 대상 경로에 쓰는 입력도 막는다.
    allowed = (REPO / 'notes').resolve()
    if output.is_symlink() or allowed not in output.resolve().parents:
        parser.error('--output은 notes/ 아래의 일반 파일이어야 한다')
    if git('status', '--porcelain', '--untracked-files=all', '--', 'bakerydemo', 'tests'):
        parser.error('앱 또는 테스트에 미커밋 변경이 있다. HEAD 사본으로 검증할 수 없다')

    env = dict(os.environ)
    for name in ('BAKERY_CAPTURE', 'BAKERY_EXPECTED_DIR', 'PYTHONPATH'):
        env.pop(name, None)
    env.update(DJANGO_SETTINGS_MODULE='bakerydemo.settings.dev', PYTHONDONTWRITEBYTECODE='1')
    report = {
        'started_at': datetime.datetime.now(datetime.timezone.utc).isoformat(),
        'source_commit': git('rev-parse', 'HEAD'),
        'expected_commit': git('rev-parse', 'baseline-expected^{commit}'),
        'isolation': 'git archive HEAD in a temporary directory; original venv Python; test database and temporary media',
        'expected_sha256': hashes(REPO / 'tests/expected'),
        'baseline': None,
        'mutations': [],
        'post_restore': None,
        'complete': False,
    }

    def save():
        output.parent.mkdir(parents=True, exist_ok=True)
        output.write_text(json.dumps(report, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')

    with tempfile.TemporaryDirectory(prefix='bakery-mutations-') as temporary:
        directory = Path(temporary)
        archive = subprocess.check_output(['git', 'archive', 'HEAD'], cwd=REPO)
        subprocess.run(['tar', '-x', '-C', str(directory)], input=archive, check=True)
        pristine = hashes(directory / 'bakerydemo')
        test_hashes = hashes(directory / 'tests')
        report['baseline'] = run_test(python, directory, 'tests', env)
        save()
        print('BASELINE:', report['baseline']['summary'], flush=True)
        if not baseline_passed(report['baseline']):
            print(report['baseline']['output'], flush=True)
            return 1

        for key, bug, test, edits in M:
            originals = {relative: (directory / relative).read_bytes() for relative, _, _ in edits}
            try:
                for relative, old, new in edits:
                    path = directory / relative
                    source = path.read_text(encoding='utf-8')
                    if source.count(old) != 1:
                        raise RuntimeError('%s: 옛 글이 %d번 나온다 (%s)' % (key, source.count(old), relative))
                    path.write_text(source.replace(old, new), encoding='utf-8')
                result = run_test(python, directory, test, env)
            finally:
                for relative, content in originals.items():
                    (directory / relative).write_bytes(content)

            restored = hashes(directory / 'bakerydemo') == pristine
            tests_unchanged = hashes(directory / 'tests') == test_hashes
            # 환경·기동 오류를 기능 검증 성공으로 세지 않는다.
            detected = (result['returncode'] == 1 and result['ran'] == 1
                        and result['failures'] > 0 and result['errors'] == 0
                        and result['skipped'] == 0 and '원본 출력과 다르다' in result['output'])
            details = [line for line in result.pop('output').splitlines()
                       if line.startswith(('FAIL:', 'ERROR:', 'AssertionError:'))
                       or '원본 출력과 다르다' in line]
            report['mutations'].append({
                'id': key, 'bug': bug, 'test': test, 'files': sorted(originals),
                **result, 'detected_by_assertion': detected,
                'restored': restored, 'tests_unchanged': tests_unchanged,
                'diagnostic': details,
            })
            save()
            print('%s %s: %s; restored=%s' %
                  (key, 'DETECTED' if detected else 'NOT DETECTED', result['summary'], restored), flush=True)
            if not restored or not tests_unchanged or result['errors'] or result['ran'] != 1:
                return 1

        report['post_restore'] = run_test(python, directory, 'tests', env)
        report['expected_unchanged'] = hashes(REPO / 'tests/expected') == report['expected_sha256']
        report['complete'] = (len(report['mutations']) == len(M)
                              and all(r['detected_by_assertion'] for r in report['mutations'])
                              and baseline_passed(report['post_restore'])
                              and report['expected_unchanged'])
        report['finished_at'] = datetime.datetime.now(datetime.timezone.utc).isoformat()
        save()
        print('POST RESTORE:', report['post_restore']['summary'], flush=True)
        print('Detected %d/%d; report: %s' %
              (sum(r['detected_by_assertion'] for r in report['mutations']), len(M), output), flush=True)
        return 0 if report['complete'] else 1


if __name__ == '__main__':
    raise SystemExit(main())
