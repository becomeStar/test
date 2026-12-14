# 업그레이드를 막는 것과 깨질 위험 — Wagtail 8.1 · Django 6 · Python 3.12

- 목표: Wagtail 2.16.3 · Django 4.0.10 · Python 3.10.22 → Wagtail 8.1 · Django 6 · Python 3.12. 유저가 쓰는 기능은 그대로 둔다.
- 기준 체크리스트: `notes/keep.md`. `notes/request.md`는 저장소에 없다.
- 확인 방법(2026-12-14). 이 표를 만드는 동안 아무것도 고치거나 설치하지 않았다.
  - 설치된 판: `python3 ../setup/kituv.py pip list -p .venv`(Windows에서는 `py -3.12 ..\setup\kituv.py pip list -p .venv`). 2022 원본 그대로다.
  - 대상 판: PyPI 메타데이터를 보고, Wagtail 8.1.0 휠은 설치하지 않고 받아서 코드만 열어 봤다.
  - 문서: 「Upgrading Wagtail」 지원 표(`docs/releases/upgrading.md`), Wagtail 3.0~8.1 릴리스 노트, Django 5.0~6.1 릴리스 노트.
- 키트 제약: `setup/kit.json`의 `exclude_newer`가 2026-12-05이므로 Wagtail 8.1.1(2026-12-07)은 쓸 수 없다. **키트의 상한은 Wagtail 8.1.0**이다. Django 6.0.11과 6.1.4는 2026-12-02에 나와 기준일 안이다.
- 경로 조건:
  - 지원 표에서 Python 3.12는 Wagtail 5.2부터, Django 6은 Wagtail 7.2부터 된다(`upgrading.md:88-110`).
  - 문서는 기능 판을 하나씩 올리라고 권한다(`upgrading.md:18`).

## 표 읽는 법

- **막음**: 그대로 두면 설치, 서버 기동, `migrate` 중 하나가 실패한다.
- **위험**: 기동은 되지만 동작이 달라질 수 있다.
- **8.1 확인**: Wagtail 8.1.0 휠 코드에서 직접 확인했다.
- **추측**: 직접 확인하지 못했다.
- **영향받는 기능**: `notes/keep.md`의 절과 행 이름이다(A 공통, B-번호 화면, C 블록, D 검색, E API·숨은 결과).
- 코드 경로는 `bakerydemo/` 기준이다(`requirements/`, `setup/`, 루트 파일은 예외).

## 표

| 분류 | 항목 | 요구하는 쪽 → 범위 | 지금 | 근거 | 판정 | 영향받는 기능 (keep.md) |
|---|---|---|---|---|---|---|
| 패키지 | Python | Django 6.0/6.1 → ≥3.12. Wagtail 8.1 → ≥3.11(지원 표 3.11–3.15) | 3.10.22(`.venv`), `runtime.txt:1` 3.10.2, `Dockerfile:1,33` 3.9 | PyPI 메타데이터, `upgrading.md:91` | **막음** | 전체 |
| 패키지 | Django | Wagtail 8.1 → `Django>=5.2`. Django 6.0 지원은 Wagtail 7.2부터 | 4.0.10, `requirements/base.txt:1` `>=4.0,<4.1` | PyPI wagtail 8.1, `upgrading.md:95` | **막음** | 전체 |
| 패키지 | Wagtail | 목표는 8.1.0(키트 상한) | 2.16.3, `requirements/base.txt:3` `<2.17` | `setup/kit.json`(exclude_newer 2026-12-05), PyPI 업로드 날짜 | **막음** | 전체 |
| 패키지 | django-debug-toolbar | Django 6 → 8.0.0(`django>=5.2`, 기준일 안). 9.0.0은 기준일 뒤 | 3.8.1(Django 4.1까지 표기), `requirements/base.txt:5` `<4`. 운영에서도 항상 켜져 있음(`settings/base.py:66,78`, `urls.py:5,24`) | PyPI | **막음** | (서버 기동) |
| 패키지 | wagtailfontawesome | 최신 1.2.1도 `wagtail.core.hooks`와 `pkg_resources`가 필요 → Wagtail 5.0 이상에서 import 실패 | 1.1.4, `requirements/base.txt:4`, `settings/base.py:65` | 1.2.1 휠 `wagtail_hooks.py:2,9-14` | **막음** | A Font Awesome 아이콘. 템플릿 행 때문에 모든 화면 |
| 패키지 | setuptools | 2022 원본은 `pkg_resources`가 있는 81에 기댐. 82.0.0에는 `pkg_resources`가 없음 | 81.0.0 | `setup/lock-2022.txt:2,24`, setuptools 81/82 휠 비교 | 위험 | 위 행과 같음 |
| 패키지 | Wagtail 8.1이 끌고 오는 패키지 | modelcluster ≥6.5,<7 · taggit ≥5,<7 · treebeard ≥4.8,<6 · DRF ≥3.18 · django-filter ≥23.3 · draftjs_exporter ≥7.3 · bs4 ≥4.13.3 · Willow ≥1.11 · 새로 들어옴: django-ninja, pydantic, laces, django-tasks, modelsearch ≥1.3.2,<1.4, swapper, permissionedforms | 5.3 · 2.1.0 · 4.7.1 · 3.15.1 · 21.1 · 2.1.7 · 4.9.3 · 1.4.1 · 없음 | PyPI wagtail 8.1 requires_dist, pip list | 위험(자동으로 풀림) | B-3 재료(modelcluster), B-8 태그(taggit), C 문단(draftjs), 이미지(Willow). 동작이 같은지는 **추측** |
| 패키지 | Pillow | Django 6.0 → Python 3.12와 맞는 첫 판이 10.1.0 | 9.5.0(Python 3.11까지 표기) | Django 6.0 노트 | 위험. 3.12에서 설치되는지는 **추측** | 이미지가 나오는 모든 화면 |
| 패키지 | 운영 패키지 | Wagtail 6.0 → ES ≥7. Django 6.0 → psycopg2 ≥2.9.9. whitenoise <5.1(Django 3.0까지), django-storages <1.9(Django 3.0까지), django-redis 5.2.0(Django 4.0까지), boto3 1.9(Python 3.7까지), dj-database-url 0.4.1, django_cache_url 2.0.0(Python 3.5까지)은 모두 지원 표기 범위 밖 | 설치 안 됨 | `requirements/production.txt:2-15`, PyPI 분류자 | 운영은 **막음**. 3.12에서 설치되는지는 **추측** | A 정적·이미지(운영), D 운영 Elasticsearch |
| 패키지 | django-dotenv | 표준 라이브러리만 씀 | 1.4.1 | `.venv/.../dotenv.py:1-4` | 낮음 | 없음 |
| 코드 | `wagtail.core` 삭제(5.0) | → `wagtail` | `settings/base.py:60`, `urls.py:9`, `base/models.py:16-17`, `blog/models.py:14-15`, `breads/models.py:10-11`, `locations/models.py:9,11`, `base/blocks.py:3`, `base/templatetags/navigation_tags.py:3`, `search/views.py:5`, `base/management/commands/load_initial_data.py:8` | 5.0 노트, 8.1 휠에 `wagtail/core/` 없음 | **막음** | 전체 |
| 코드 | 앱 마이그레이션 8개가 `wagtail.core.*`를 불러옴 | → 같음 | `base/migrations/0001_initial.py:58`, `0002_auto_20170329_0055.py`, `blog/…0001,0003`, `breads/…0001,0003`, `locations/…0001,0003` | grep | **막음**(`migrate`) | 전체 |
| 코드 | 편집 패널 모듈과 클래스 삭제(5.0) | → `wagtail.admin.panels.FieldPanel` | `base/models.py:8-19`, `blog/models.py:13,16,18`, `breads/models.py:7-9,14`, `locations/models.py:10,13` | 5.0 노트 | **막음** | (관리자만) |
| 코드 | ModelAdmin 삭제(6.0) | → SnippetViewSet 또는 외부 패키지 `wagtail-modeladmin` | `settings/base.py:57`, `base/wagtail_hooks.py:1-2,71-72` | 6.0 노트, 8.1 휠에 없음 | **막음** | A 푸터 문구(편집 메뉴 위치가 바뀜) |
| 코드 | `wagtail.search.models.Query` 삭제(6.0) | → `wagtail.contrib.search_promotions.models.Query`(`get`, `add_hit`는 8.1 확인) | `search/views.py:6` | 5.0과 6.0 노트 | **막음** | D 검색 전체 |
| 코드 | Elasticsearch 5 백엔드, `INDEX` 옵션 | → ES7/8/9 또는 OpenSearch. ES의 `INDEX`는 8.0에서 `INDEX_PREFIX`로 바뀜. DB 백엔드에서는 7.2부터 쓰지 않음 | `settings/production.py:54`, `settings/base.py:182` | 6.0, 7.2, 8.0 노트, 8.1 휠 백엔드 목록 | 운영은 **막음** | D 운영 Elasticsearch 검색 |
| 코드 | 검색 엔진이 modelsearch로 바뀜(7.2) | `wagtail.search.backends.database`는 호환용으로 남아 있음(8.1 확인) | `settings/base.py:181`, `search/views.py:21-35` | 7.2 노트, 8.1 휠 | 위험. 결과와 순서가 같은지는 **추측** | D 검색 대상, 결과 순서 |
| 코드 | 저장소 설정 삭제(Django 5.1) | → `STORAGES`(오류 없이 무시됨) | `settings/production.py:92,101,110` | Django 5.1 노트 | **위험(높음)** | A 정적·이미지(운영) |
| 코드 | `BASE_URL`이 인식되지 않음(5.0) | → `WAGTAILADMIN_BASE_URL` | `settings/dev.py:8`, `settings/production.py:34` | 5.0 노트 | 낮음 | (관리자 알림 메일) |
| 코드 | `USE_L10N` 삭제(Django 5.0) | 줄 정리 | `settings/base.py:152` | Django 5.0 노트 | 낮음. 날짜 표시가 같은지는 **추측** | B-6, B-8 게시일 |
| 코드 | `DEFAULT_AUTO_FIELD` 기본값 변경(Django 6.0) | — | `settings/base.py:91`에서 AutoField로 고정 | Django 6.0 노트 | 없음 | 없음 |
| 코드 | 블로그 태그 주소(`@route`)와 미리보기 덮어쓰기 | 8.1에도 `route = re_path`가 있고, 덮어쓴 `serve_preview`가 우선함 | `blog/models.py:181-183,200-202` | 8.1 휠 `contrib/routable_page/models.py:46,216` | 낮음 | B-7 |
| 코드 | 태그 페이지를 `render()`로 그리면서 `page`를 넘기지 않음(지금은 빈 `<h1>`, 태그 모음 없음) | 업그레이드하면서 `self.render()`로 바꾸면 화면이 달라짐 | `blog/models.py:194-198`, 실측 | 8.1 휠 `routable_page/models.py:175` | 위험(바꿀 때만) | B-7 |
| 코드 | 메뉴, 브레드크럼, 푸터 템플릿 태그가 쓰는 API | `live`, `in_menu`, `specific`, `ancestor_of`, `Site.find_for_request`, `register_snippet` | `base/templatetags/navigation_tags.py:12-102` | 8.1 확인 | 낮음(import만 수정) | A 메뉴, 브레드크럼, 푸터 문구 |
| 코드 | 지점 "영업 중" 판단 | Python 3.12에서도 `datetime.now()` 그대로 | `locations/models.py:185-197` | — | 낮음 | B-5 |
| 코드 | 문의 폼 처리 | `AbstractEmailForm`의 `serve`, `render_email`, Auto-Submitted 헤더가 8.1에서도 같음 | `base/models.py:330-367` | 8.1 휠 `contrib/forms/models.py:284-300,364-385`, `admin/mail.py:83` | 낮음 | B-10, E 메일 설정·운영 메일 backend(Django 6.0 메일 변경의 영향은 **추측**) |
| 코드 | API v2 | 8.1의 `PagesAPIViewSet` 필드 목록이 지금 응답과 같음. **8.2부터 경고**, v3로 넘어갈 예정 | `api.py:1-16` | 8.1 휠 `api/v2/views.py`, 8.1 노트 | 낮음. 응답이 바이트 단위로 같은지는 **추측** | E API 행 전체, `find`, images, documents |
| 코드 | 사이트맵 | 8.1부터 모든 언어의 페이지가 들어감 | `urls.py:20`, `settings/base.py:189` | 8.1 노트 | 낮음(지금은 en만) | E 사이트맵 |
| 코드 | RedirectMiddleware, 문서 내려받기 주소 | 미들웨어 클래스는 8.1에 있음 | `settings/base.py:87`, `urls.py:16` | 8.1 휠 `contrib/redirects/middleware.py:41` | 낮음. 문서 주소는 **추측** | E 리다이렉트, 문서 내려받기 |
| 코드 | 슬래시 붙이기 301, 안내 메시지, 페이지 나누기 | Django CommonMiddleware, messages, Paginator | `settings/base.py:81,84`, `breads/models.py:195-204`, `search/views.py:46-53` | — | 낮음(**추측**) | A 검색 폼 301, A 메시지, B-2, D 페이지 나누기 |
| 코드 | 블록과 메뉴의 `fa-*` 아이콘, 패널 `classname` | 아이콘 폰트 삭제(6.0), `classname="full"` 무시(4.0) | `base/blocks.py:48,59,66`, `base/wagtail_hooks.py:43,51,64`, `base/models.py:55-56,279` | 4.0과 6.0 노트 | 낮음 | (관리자만) |
| 템플릿 | `{% load wagtailfontawesome %}{% fontawesome_css %}` | 패키지를 빼면 TemplateSyntaxError | `templates/includes/head.html:30-31` | 위 패키지 행 | **막음** | A의 모든 화면 |
| 템플릿 | Wagtail 태그 `pageurl`, `richtext`, `image`, `wagtailuserbar`, 페이지 필드 `seo_title`, `search_description`, `get_verbose_name` | 모두 8.1에 있음 | 템플릿 전체, `templates/base.html:7-8`, `templates/includes/head.html:11-23` | 8.1 확인(`wagtail/models/__init__.py:1789` 등) | 없음 | A 탭 제목, 유저바, body class. B-1~11 |
| 템플릿 | 홈 홍보 문구를 `|safe`로 출력 | — | `templates/base/home_page.html:34` | — | 낮음(**추측**) | B-1 |
| 템플릿 | 검색 결과, 페이지 나누기, 404, 500 화면 | Django에서 삭제된 템플릿 태그를 쓰지 않음 | `templates/search/search_results.html`, `templates/includes/pagination.html`, `templates/404.html`, `templates/500.html` | grep 0건 | 없음 | D 결과 라벨·안내 문구, A 404/500 |
| 프런트 | Font Awesome 아이콘 CSS | 패키지를 빼면 대체 CSS가 필요함 | `templates/includes/footer.html:9-27`, `templates/tags/breadcrumbs.html:11` | 패키지 행 | 위험 | A Font Awesome 아이콘, 푸터 링크, 브레드크럼 홈 아이콘 |
| 프런트 | jQuery 1.12.4, Bootstrap(저장소 안 static) | — | `templates/base.html:42-43` | — | 없음 | A 로고, 모바일 토글 |
| 프런트 | Google Maps JS, 지도 링크 | 외부 서비스 | `templates/locations/location_page.html:109`, `templates/locations/locations_index_page.html:28` | — | 없음 | B-4, B-5, E Google Maps |
| 프런트 | 개발 환경의 static·media 제공 | Django `static()` | `urls.py:29-35` | — | 낮음 | A 정적·이미지(개발) |
| 데이터 | **StreamField 저장 방식(text → JSON)** | 5.0이 변환을 요구하고, 6.0부터 `use_json_field`를 무시함 → **3.0~5.x 판에서** `use_json_field=True`를 붙이고 마이그레이션해야 함 | DB의 `base_homepage.body`가 `text`(실측), 마이그레이션에 `use_json_field` 0건 | 3.0, 5.0, 6.0 노트 | **막음** | B-1, 3, 5, 8, 9, 10, 11 본문, C 블록 전부 |
| 데이터 | 픽스처의 `wagtailsearch.query`와 `querydailyhits` | 모델이 옮겨짐 | `base/fixtures/bakerydemo.json:1142` | 5.0과 6.0 노트 | **막음**(`load_initial_data`) | (초기 데이터를 다시 넣을 때) |
| 데이터 | 기존 검색어 기록 | `copy_daily_hits_from_wagtailsearch` 명령이 **8.1에 없음** → 중간 판에서 실행해야 함 | DB | 5.0 노트, 8.1 휠의 commands 목록 | 위험. 어느 판까지 있는지는 **추측** | D 검색어 기록, E 검색어 기록 보존 |
| 데이터 | 기존 문의 기록(1건) | 저장 형식 변환 마이그레이션이 있을 수 있음 | 실측 `FormSubmission` 1건 | — | 위험(**추측**) | E 문의 기록 보존 |
| 데이터 | 이미지 변환본(rendition) 46건 | 다시 만들어지면 파일 이름이나 주소가 바뀔 수 있음 | 실측 | 5.1 노트(변환본 기본 캐시) | 위험(**추측**) | 이미지가 나오는 모든 화면 |
| 데이터 | 원본 이미지 형식 | 8.0부터 WebP/AVIF를 PNG로 바꾸지 않음 | jpg/png만 있음(`media/original_images`) | 8.0 노트 | 없음 | B-9, 이미지 블록 |
| 데이터 | 임베드 | 6.3과 6.4에서 oEmbed 제공자 일부 삭제 | 임베드 0건, 픽스처에도 URL 없음 | 6.3과 6.4 노트, 실측 | 낮음 | C 임베드 |
| 데이터 | Wagtail 자체 마이그레이션 의존성 | 앱이 기대는 `wagtailcore 0032`, `wagtailimages 0018`이 8.1에 있음 | — | 8.1 휠(`wagtail/migrations/0001…0098`) | 없음 | 없음 |
| 데이터 | Site 설정 `127.0.0.1:8000` | API 주소를 만드는 기준 | DB | 실측 | 없음 | E `detail_url`, `html_url` |

## 요약

- `keep.md`의 모든 기능이 위 표의 어느 행에 들어 있다.
- 기능을 구현한 코드는 import만 바꾸면 되는 경우가 대부분이다.
- 실제로 화면을 깨뜨릴 수 있는 것은 네 가지다.
  - Font Awesome 패키지(모든 화면)
  - StreamField 데이터 변환(모든 본문)
  - `Query` 이동(검색 화면)
  - 운영 저장소 설정(운영 이미지와 CSS)
- 빠진 기능 대조에서 찾았지만 아직 `keep.md`에 없는 항목(태그 페이지의 빈 제목, 이미지 변환본 등)은, 위험이 있는 것만 이 표에 넣었다.
