# 유지할 기능 — Wagtail 8.1 · Django 6 · Python 3.12 업그레이드

- 목표: Wagtail 2.16.3 · Django 4.0.10 · Python 3.10.22 → Wagtail 8.1 · Django 6 · Python 3.12. **유저가 쓰는 기능은 그대로 둔다.**
- 범위: 유저가 보는 화면, 외부 연동 API, 화면에 바로 안 보이는 결과(보낸 문의 등). 관리자 화면은 업그레이드를 막는 경우만 적는다.
- 출처: `notes/request.md`가 저장소에 없어서, 대화의 요청과 거기서 만든 체크리스트(처음 목록 + 빠진 항목 대조 + 고친 항목)를 합쳤다.
- 확인 방법(2026-12-14):
  - 코드는 `requirements/`, `bakerydemo/`를 읽었다.
  - 실측은 개발 서버 `:8040`에 요청을 보낸 결과다.
  - 설치된 판은 `kituv.py pip list -p .venv`로 봤다.
  - 대상 판은 Wagtail 8.1.0 휠을 **설치하지 않고** 열어 봤다.
  - 문서는 Wagtail 「Upgrading Wagtail」 지원 표와 Wagtail 3.0~8.1, Django 5.0~6.1 릴리스 노트다.
- 위험 표기: 없음 · 낮음 · 중간 · 높음. 직접 확인하지 못한 것은 **「추측」**으로 적었다.
- 키트 제약: `setup/kit.json`의 `exclude_newer`가 2026-12-05라서 그 뒤에 나온 Wagtail 8.1.1(2026-12-07)은 쓸 수 없다. 키트의 상한은 **Wagtail 8.1.0**이다. Django 6.0.11과 6.1.4는 2026-12-02에 나와 기준일 안이다.

---

## 1. 유지할 기능과 업그레이드 위험

경로는 `bakerydemo/` 기준이다. "8.1 확인"은 Wagtail 8.1.0 휠에 해당 API가 그대로 있는 것을 확인했다는 뜻이다.

### A. 공통 화면 요소

| 기능 | 지금 동작의 근거 | 위험 | 위험 근거 |
|---|---|---|---|
| 상단 메뉴: 메뉴 표시가 켜진 페이지, 드롭다운, 현재 페이지 강조 | `base/templatetags/navigation_tags.py:40-76`, `templates/tags/top_menu.html` | 낮음 | `wagtail.core` import(`navigation_tags.py:3`)만 바꾸면 됨. `live/in_menu/specific`, `Site.find_for_request`는 8.1 확인 |
| 브레드크럼: 홈과 그 바로 아래(depth ≤ 2)에서는 숨김, 마지막 항목은 링크 없음 | `navigation_tags.py:79-91`, `templates/tags/breadcrumbs.html:8-21` | 낮음 | `ancestor_of`는 8.1 확인. 홈 아이콘은 Font Awesome에 기댐(아래 행) |
| 푸터 문구(FooterText 스니펫) | `navigation_tags.py:94-102`, `templates/base/include/footer_text.html` | 낮음 | `register_snippet`은 8.1 확인. 관리자 메뉴는 ModelAdmin이 빠지면서 바뀜(표 2) |
| 푸터 외부 링크 3개(GitHub, Twitter, wagtail.org) | `templates/includes/footer.html:8,16,24` | 낮음 | 링크는 그대로. 아이콘은 Font Awesome에 기댐 |
| **Font Awesome 아이콘**(푸터, 브레드크럼 홈) | `templates/includes/head.html:30-31`(`{% fontawesome_css %}`) | **높음** | `wagtailfontawesome` 최신 1.2.1도 `wagtail.core`와 `pkg_resources`를 불러옴(휠 확인). setuptools 82.0.0에는 `pkg_resources`가 없음(휠 확인). 패키지만 빼면 모든 화면이 TemplateSyntaxError로 깨짐 |
| 탭 제목("Wagtail demo bakery" + seo_title/title), meta description | `templates/includes/head.html:11-23` | 낮음 | Page의 `seo_title`, `search_description` 필드는 8.1에도 있음(API 코드에서 확인) |
| 로고 → 홈, 모바일 메뉴 토글(jQuery, Bootstrap) | `templates/includes/header.html:7-13`, `templates/base.html:42-43` | 없음 | 저장소 안 static 파일이라 업그레이드와 무관 |
| 헤더 검색 폼: `/search`로 보내면 301로 `/search/?q=` | `templates/includes/header.html:15`, 실측 301 | 낮음 | Django `APPEND_SLASH` 동작은 그대로라고 봄(추측) |
| 안내 메시지(예: 없는 태그) | `templates/includes/messages.html`, `blog/models.py:189-190` | 없음 | Django messages 그대로 |
| 편집자용 Wagtail 유저바 | `templates/base.html:8` | 낮음 | `wagtailuserbar` 태그는 8.1 확인. 8.0에서 바뀐 유저바 훅은 이 프로젝트에서 쓰지 않음 |
| `body class="template-<페이지 종류>"` | `templates/base.html:7` | 낮음 | `get_verbose_name`이 그대로라고 봄(추측) |
| 404 화면(base.html 상속), 500 화면(독립 HTML) | `templates/404.html`, `templates/500.html` | 없음 | 템플릿만 있음 |
| 정적 파일, 업로드 이미지: **개발** | `urls.py:29-35` | 낮음 | Django `static()` 그대로 |
| 정적 파일, 업로드 이미지: **운영** | `settings/production.py:92,101,110` | **높음** | `STATICFILES_STORAGE`와 `DEFAULT_FILE_STORAGE`는 Django 5.1에서 삭제됨(릴리스 노트). 오류 없이 무시돼 whitenoise 매니페스트, S3, GCS가 꺼짐 → `STORAGES`로 옮겨야 함 |

### B. 페이지 종류별 화면

모든 페이지 본문은 StreamField에 저장돼 있다. 그래서 **데이터 변환(표 2 「데이터」)이 잘못되면 모든 행이 깨진다.** 아래 위험은 그 변환이 제대로 됐다는 전제에서 적었다.

| # | 화면 | 유지할 동작 | 근거 | 위험 | 위험 근거 |
|---|---|---|---|---|---|
| 1 | 홈 `/` | 히어로 문구와 이동 버튼(링크가 없으면 글자만), 홍보 영역(값이 있을 때만), 본문 블록, 추천 섹션 3개(최대 4/3/6개, 2번 섹션은 소개 15단어) | `templates/base/home_page.html:7-21,30-36,43,83,92,108` | 낮음 | `pageurl`, `image` 태그는 8.1 확인 |
| 2 | 빵 목록 `/breads/` | 최근 발행순, 12개씩, 잘못된 `?page=`는 첫 페이지로·범위 밖은 마지막 페이지로, 카드에 원산지와 종류, 이전/다음/번호 UI(2개 이상일 때만) | `breads/models.py:182-216`, `templates/breads/breads_index_page.html:16-49`, `templates/includes/pagination.html` | 낮음 | Django Paginator 그대로 |
| 3 | 빵 상세 | 원산지, 종류, 재료, 본문, 이미지 | `templates/breads/bread_page.html` | 낮음 | `ParentalManyToManyField`: modelcluster가 5.3에서 6.5 이상으로 올라감(추측: 동작 같음) |
| 4 | 지점 목록 `/locations/` | 이름순, 카드에 이미지와 주소, `google.com/maps/?q=<좌표>`를 새 탭으로 여는 Map 버튼 | `locations/models.py:114-119`, `templates/locations/locations_index_page.html:16-30` | 없음 | 템플릿과 쿼리만 씀 |
| 5 | 지점 상세 | 주소(줄바꿈 유지), 요일별 영업시간("Closed" 표시), 영업 중 여부(서버 시각, 휴무 체크는 보지 않음), `openingHours` 마이크로데이터, Google 지도(마커, 줌 15, 스크롤 줌 끔) | `locations/models.py:53-66,185-206`, `templates/locations/location_page.html:22-26,41-76,88-109` | 낮음 | `datetime.now()`는 Python 3.12에서도 그대로. `TIME_ZONE='UTC'`와 `USE_TZ`(`settings/base.py:148,154`)도 그대로 |
| 6 | 블로그 목록 `/blog/` | 최신순, 카드(이미지, 소개 15단어, "날짜 by 저자"), 태그 모음, 글이 없을 때 문구 | `blog/models.py:170-175,213-219`, `templates/blog/blog_index_page.html:16-52` | 낮음 | 날짜 표시는 `USE_L10N` 삭제(Django 5.0)의 영향을 받을 수 있음. 원래 True였으니 같을 것으로 봄(추측) |
| 7 | 블로그 태그별 목록 `/blog/tags/<slug>/` | "Viewing all blog posts by <태그>", 정렬 없음, 없는 태그는 메시지와 함께 `/blog/`로, `/blog/tags/`는 `/blog/`로 | `blog/models.py:181-198,206-210`, 실측 200/302 | 낮음 | 8.1에도 `route = re_path` 별칭이 남아 있음(`contrib/routable_page/models.py:46`, 확인). 8.1 mixin에 `serve_preview`가 생겼지만 `blog/models.py:200-202`의 덮어쓰기가 우선함 |
| 8 | 블로그 글 | 부제(히어로), 게시일, 저자 아바타(50x50)와 이름, 태그 링크(부모 주소 + `tags/<slug>`), 본문 | `blog/models.py:95-123`, `templates/blog/blog_page.html`, `templates/base/include/header-hero.html:11-13` | 낮음 | taggit이 2.1에서 5 이상으로 올라감(추측: `tags.all()`, `slug` 동작 같음) |
| 9 | 갤러리 `/gallery/` | 컬렉션 이미지 그리드, 이미지 제목이 캡션, 본문은 출력하지 않음(지금 동작) | `base/templatetags/gallery_tags.py:9-16`, `templates/tags/gallery.html`, `templates/base/gallery_page.html` | 낮음 | `{% image %}`는 8.1 확인. 8.0부터 WebP/AVIF를 PNG로 바꾸지 않지만, 지금 이미지는 jpg/png뿐(`media/original_images` 확인) |
| 10 | 문의 폼 `/contact-us/` | 항목 5개(모두 필수), `*` 표시와 도움말, CSRF, **오류 메시지는 Subject 것만**, 제출하면 저장·메일 발송·감사 페이지 | `base/models.py:330-367`, `templates/base/form_page.html:28-50`, `templates/base/form_page_landing.html` | 낮음 | `AbstractEmailForm`, `send_mail`, `landing_page_template`은 8.1 확인. 메일 본문 형식은 달라질 수 있음(추측) |
| 11 | 일반 페이지 `/about/` | 이미지(width-500), 제목, 본문. `introduction`은 출력하지 않음(지금 동작) | `templates/base/standard_page.html`, `templates/base/include/header.html` | 낮음 | 템플릿만 씀 |

### C. 본문 블록

| 블록 | 유지할 동작 | 근거 | 위험 | 위험 근거 |
|---|---|---|---|---|
| 제목 | h2/h3/h4. 크기를 고르지 않으면 출력하지 않음 | `base/blocks.py:22-36`, `templates/blocks/heading_block.html` | 중간 | 블록 정의는 `wagtail.blocks`로 import만 바꾸면 됨(8.1 확인). 위험은 데이터 변환(표 2) |
| 문단 | 리치 텍스트, 내부 링크 | `base/blocks.py:58-61` | 중간 | 같은 이유 |
| 이미지 | fill-600x600, "캡션 - 출처" | `base/blocks.py:8-19`, `templates/blocks/image_block.html` | 중간 | 같은 이유 |
| 인용 | 인용한 사람 이름 포함 | `base/blocks.py:39-49` | 중간 | 같은 이유 |
| 임베드 | oEmbed | `base/blocks.py:64-67` | 낮음 | 6.3과 6.4에서 일부 oEmbed 제공자가 빠짐(릴리스 노트). 픽스처에는 임베드 URL이 없음(확인) |

### D. 검색 `/search/`

| 기능 | 근거 | 위험 | 위험 근거 |
|---|---|---|---|
| `?q=` 검색: 공개된 블로그·빵·지점만. 검색 필드는 블로그(제목, 본문), 빵(제목, 본문), 지점(제목, 주소, 본문) | `search/views.py:13-36`, `blog/models.py:91-93`, `breads/models.py:143-145`, `locations/models.py:160-163` | **높음** | `from wagtail.search.models import Query`(`search/views.py:6`)는 6.0에서 삭제돼 ImportError → **화면 전체가 실패** |
| 결과 순서는 페이지 트리 순서(DB 검색일 때) | `search/views.py:35` | 중간 | 7.2부터 검색 엔진이 `modelsearch`로 바뀜. `wagtail.search.backends.database`는 8.1에 호환용으로 남아 있어 기동은 됨(확인). 결과와 순서가 같은지는 추측 |
| 10개씩 나누고 페이지 번호 보정, 이동 UI는 없음(`?page=`만) | `search/views.py:46-53`, `templates/search/search_results.html` | 낮음 | Django Paginator 그대로 |
| 결과 라벨("Blog post:", "Location:", "Bread"), `search_description`, 안내 문구, 탭 제목 | `templates/search/search_results.html:4,14-37` | 낮음 | 템플릿만 씀 |
| 검색어 사용 횟수 기록(`Query.add_hit`) | `search/views.py:38-41` | 중간 | 새 위치 `wagtail.contrib.search_promotions.models.Query`(`get`, `add_hit`)는 8.1 확인. 기존 기록을 옮기는 `copy_daily_hits_from_wagtailsearch` 명령은 **8.1에 없음**(확인) → 중간 판에서 실행해야 함. 몇 판까지 있는지는 추측 |
| 운영 Elasticsearch 검색 | `settings/production.py:48-85`, `search/views.py:17` | **높음** | ES5 백엔드는 6.0에서 삭제됨. 8.1에는 ES7/8/9와 OpenSearch만 있음(확인) |
| (참고) 추천 검색 결과는 **표시하지 않음** | `search/views.py:13-58` | — | 유지할 기능이 아님. 처음 체크리스트의 잘못된 항목을 고친 것 |

### E. 외부 연동 API, 화면에 바로 안 보이는 결과

| 기능 | 근거 | 위험 | 위험 근거 |
|---|---|---|---|
| `GET /api/v2/pages/`, `/pages/{id}/`, 걸러 보기(`type`, `fields`, `search`, `limit`, `offset`, `child_of`, `locale`) | `api.py:1-15`, 실측 200 | 낮음 | 8.1의 `PagesAPIViewSet` 필드 목록이 지금 응답과 같음(`api/v2/views.py`, 확인). 목록 meta는 type, detail_url, html_url, slug, show_in_menus, seo_title, search_description, first_published_at, alias_of, locale이고, `parent`는 상세에서만 나옴. 실제 응답이 바이트 단위로 같은지는 추측. **8.2부터 v2 경고**(8.1 노트) |
| 모델 고유 필드는 나오지 않음(`api_fields` 없음, `fields=*`도 id/meta/title) | 모델 전체, 실측 | 낮음 | 8.1도 `api_fields`가 없으면 기본 필드만 줌(확인) |
| `GET /api/v2/pages/find/?html_path=` → 302 | 실측 | 낮음 | `find_view`는 8.1 확인 |
| `GET /api/v2/images/`, `/documents/` | `api.py:3-4,15-16`, 실측 | 낮음 | 두 ViewSet 모두 8.1 확인 |
| API의 `detail_url`과 `html_url`이 Site 설정(`127.0.0.1:8000`) 기준으로 만들어짐 | 실측 | 없음 | DB 값 그대로 |
| `/sitemap.xml` | `urls.py:20` | 낮음 | 8.1부터 모든 언어의 페이지가 들어감(8.1 노트). 지금은 en만 있음 |
| `/documents/<id>/<파일명>` 내려받기 | `urls.py:16` | 낮음 | 지금 문서 0건 |
| 리다이렉트(RedirectMiddleware) | `settings/base.py:87` | 낮음 | 모듈 경로가 그대로라고 봄(추측). 지금 0건 |
| Google Maps JS(`GOOGLE_MAP_API_KEY`) | `settings/base.py:176`, `templates/locations/location_page.html:109` | 없음 | 외부 서비스 |
| **이미 받은 문의 기록 보존**(지금 1건)과 관리자에서 조회·CSV 내보내기 | `base/models.py:342`, 실측 `FormSubmission` 1건 | 중간 | 3.0 이후 저장 형식 변환 마이그레이션이 있을 수 있음(추측) |
| 문의 메일 설정: 받는 주소 `us@example.com`, 보내는 주소 `you@example.com`, 제목 | `base/models.py:360-365`(DB 값) | 낮음 | 필드 그대로 |
| 운영 메일 backend(console) | `settings/production.py:31` | 낮음 | Django 6.0 메일 API 변경은 Wagtail이 처리한다고 봄(추측) |
| 기존 검색어 기록 보존 | `search/views.py:38-41`, 픽스처 `base/fixtures/bakerydemo.json:1142` | 중간 | D의 "검색어 사용 횟수 기록"과 같음 |

---

## 2. 업그레이드를 막는 것과 깨질 위험

### 공식 지원 범위 (Upgrading Wagtail 지원 표, `docs/releases/upgrading.md:88-110`)

| Wagtail | Django | Python |
|---|---|---|
| 2.16(지금) | 3.2, 4.0 | 3.7–3.10 |
| 4.1 LTS | 3.2, 4.0, 4.1 | 3.7–3.11 |
| 5.2 LTS | 3.2, 4.1, 4.2, 5.0 | 3.8–**3.12** |
| 6.3 LTS | 4.2, 5.0, 5.1, 5.2 | 3.9–3.13 |
| 7.2 | 4.2, 5.1, 5.2, **6.0** | 3.10–3.14 |
| 8.1(목표) | 5.2, 6.0, 6.1 | 3.11–3.15 |

이 표에서 나오는 조건:
- Python 3.12는 Wagtail 5.2부터, Django 6은 Wagtail 7.2부터 쓸 수 있다.
- 문서는 기능 판을 하나씩 올리라고 권한다(`upgrading.md:18`).

### 막는 것과 위험 (분류별)

| 분류 | 막는 것 / 위험 | 요구하는 쪽 → 범위 | 지금 | 근거 | 막음? |
|---|---|---|---|---|---|
| 패키지 | Python | Django 6.x → Python ≥3.12. Wagtail 8.1 → Python ≥3.11 | 3.10.22(`.venv`), `runtime.txt:1` 3.10.2, `Dockerfile:1,33` 3.9 | PyPI 메타데이터, `kit.json` | 막음 |
| 패키지 | Django | Wagtail 8.1 → Django ≥5.2 | 4.0.10, `requirements/base.txt:1` `>=4.0,<4.1` | PyPI wagtail 8.1 | 막음 |
| 패키지 | Wagtail | 목표 8.1.0(키트 상한) | 2.16.3, `requirements/base.txt:3` `<2.17` | pip list, `kit.json` exclude_newer | 막음 |
| 패키지 | django-debug-toolbar | Django 6 → debug-toolbar 8.0.0(django≥5.2, Django 6.1 표기, 기준일 안). 9.0.0은 기준일 뒤 | 3.8.1, `requirements/base.txt:5` `<4`(Django 4.1까지 표기) | PyPI | 막음 |
| 패키지 | wagtailfontawesome | 최신 1.2.1도 `wagtail.core`와 `pkg_resources`가 필요. Wagtail 5.0 이상과 setuptools 82 이상에서 import 실패 | 1.1.4, `requirements/base.txt:4`, `settings/base.py:65` | 1.2.1 휠의 `wagtail_hooks.py:2,9-14`, setuptools 82.0.0 휠에 `pkg_resources` 없음 | 막음 |
| 패키지 | setuptools | 2022 원본은 `pkg_resources`가 있는 81.0.0에 기댐 | 81.0.0 | `setup/lock-2022.txt:2,24` | 위험(위 패키지와 함께 해소) |
| 패키지 | Wagtail 8.1이 끌고 오는 패키지 | modelcluster ≥6.5,<7 · taggit ≥5,<7 · treebeard ≥4.8,<6 · DRF ≥3.18 · django-filter ≥23.3 · draftjs_exporter ≥7.3 · bs4 ≥4.13.3 · Willow ≥1.11 · 새로 들어옴: django-ninja, pydantic, laces, django-tasks, modelsearch ≥1.3.2,<1.4, swapper, permissionedforms | 5.3 · 2.1.0 · 4.7.1 · 3.15.1 · 21.1 · 2.1.7 · 4.9.3 · 1.4.1 · 없음 | PyPI wagtail 8.1 requires_dist, pip list | 위험(자동으로 풀림. 블로그 태그, 빵 재료 행 참조) |
| 패키지 | Pillow | Django 6.0 → Python 3.12와 맞는 첫 판이 10.1.0 | 9.5.0(Python 3.11까지 표기) | Django 6.0 노트 | 위험(9.5로 3.12에 설치되는지는 추측) |
| 패키지 | 운영 패키지: elasticsearch 5.5.3, whitenoise <5.1, django-storages <1.9, django-redis 5.2.0, boto3 1.9 / botocore <1.13, dj-database-url 0.4.1, django_cache_url 2.0.0, psycopg2 <3 | Wagtail 6.0 → ES ≥7. Django 6.0 → psycopg2 ≥2.9.9. 나머지는 Django와 Python 지원 표기 범위 밖 | 설치 안 됨 | `requirements/production.txt:2-15`, PyPI 분류자 | 운영은 막음. Python 3.12에서 설치되는지는 추측 |
| 패키지 | django-dotenv | — | 1.4.1 | `.venv/.../dotenv.py:1-4`(표준 라이브러리만 씀) | 낮음 |
| 코드 | `wagtail.core` 삭제(5.0) | → `wagtail` | `settings/base.py:60`, `urls.py:9`, `base/models.py:16-17`, `blog/models.py:14-15`, `breads/models.py:10-11`, `locations/models.py:9,11`, `base/blocks.py:3`, `navigation_tags.py:3`, `search/views.py:5`, `load_initial_data.py:8` | 5.0 노트, 8.1 휠에 `wagtail/core/` 없음 | 막음 |
| 코드 | 앱 마이그레이션 8개가 `wagtail.core.blocks/fields`를 불러옴 | → 같음 | `base/migrations/0001_initial.py:58`, `0002_auto_20170329_0055.py`, `blog/…0001,0003`, `breads/…0001,0003`, `locations/…0001,0003` | grep | 막음(`migrate` 실패) |
| 코드 | 편집 패널 모듈과 클래스 삭제(5.0) | → `wagtail.admin.panels.FieldPanel` | `base/models.py:8-19`, `blog/models.py:13,16,18`, `breads/models.py:7-9,14`, `locations/models.py:10,13` | 5.0 노트 | 막음 |
| 코드 | ModelAdmin 삭제(6.0) | → SnippetViewSet 또는 외부 패키지 `wagtail-modeladmin` | `settings/base.py:57`, `base/wagtail_hooks.py:1-2,71-72` | 6.0 노트, 8.1 휠에 없음 | 막음(관리자 메뉴 구성이 바뀜) |
| 코드 | `wagtail.search.models.Query` 삭제(6.0) | → `wagtail.contrib.search_promotions.models` | `search/views.py:6` | 5.0과 6.0 노트, 8.1 휠 | 막음(`/search/`) |
| 코드 | Elasticsearch 5 백엔드 | → ES7/8/9 또는 OpenSearch. `INDEX` → `INDEX_PREFIX`(8.0) | `settings/production.py:54`, `settings/base.py:182` | 6.0, 7.2, 8.0 노트 | 운영은 막음 |
| 코드 | 저장소 설정 삭제(Django 5.1) | → `STORAGES` | `settings/production.py:92,101,110` | Django 5.1 노트 | 위험(오류 없이 무시) |
| 코드 | `BASE_URL`이 인식되지 않음(5.0) | → `WAGTAILADMIN_BASE_URL` | `settings/dev.py:8`, `settings/production.py:34` | 5.0 노트 | 위험(관리자 메일 링크) |
| 코드 | `USE_L10N` 삭제(Django 5.0) | 줄 정리 | `settings/base.py:152` | Django 5.0 노트 | 낮음 |
| 코드 | `DEFAULT_AUTO_FIELD` 기본값 변경(Django 6.0) | — | `settings/base.py:91`에서 이미 AutoField로 고정 | Django 6.0 노트 | 없음 |
| 코드 | 블록과 메뉴의 `fa-*` 아이콘, 패널 `classname` | 아이콘 폰트 삭제(6.0), `classname="full"` 무시(4.0) | `base/blocks.py:48,59,66`, `base/wagtail_hooks.py:43,51,64`, `base/models.py:55-56,279` 등 | 4.0과 6.0 노트 | 낮음(관리자만) |
| 템플릿 | `{% load wagtailfontawesome %}{% fontawesome_css %}` | 패키지를 빼면 TemplateSyntaxError | `templates/includes/head.html:30-31` | 위 패키지 행 | 막음(모든 화면) |
| 템플릿 | Wagtail 템플릿 태그 `pageurl`, `richtext`, `image`, `wagtailuserbar` | — | 템플릿 전체 | 8.1 휠에서 확인 | 없음 |
| 프런트 | Font Awesome 아이콘 CSS | 대체 CSS 필요 | `templates/includes/footer.html:9-27`, `templates/tags/breadcrumbs.html:11` | 위 패키지 행 | 위험 |
| 프런트 | jQuery 1.12.4, Bootstrap(저장소 안 static) | — | `templates/base.html:42-43` | — | 없음 |
| 데이터 | **StreamField text → JSON** | 5.0이 변환을 요구하고, 6.0부터 `use_json_field`를 무시함 → 3.0~5.x 사이에서 `use_json_field=True`를 붙이고 마이그레이션해야 함 | DB의 `base_homepage.body`가 `text`(실측), 마이그레이션에 `use_json_field` 0건 | 3.0, 5.0, 6.0 노트 | 막음(모든 페이지 본문) |
| 데이터 | 픽스처의 `wagtailsearch.query`와 `querydailyhits` | 모델이 옮겨짐 | `base/fixtures/bakerydemo.json:1142` | 5.0과 6.0 노트 | 막음(`load_initial_data`) |
| 데이터 | 기존 검색어 기록 | `copy_daily_hits_from_wagtailsearch`(8.1에 없음) | DB | 5.0 노트, 8.1 휠 | 위험(중간 판에서 옮김) |
| 데이터 | 기존 문의 기록 | 형식 변환 마이그레이션(추측) | 1건 | 실측 | 위험(추측) |
| 데이터 | Wagtail 자체 마이그레이션 | 앱이 기대는 `wagtailcore 0032`, `wagtailimages 0018`이 8.1에도 있음 | — | 8.1 휠(`wagtail/migrations/0001…0098`) | 없음. 다만 문서는 한 판씩 올리라고 권함 |

---

## 3. 이 파일이 따른 업그레이드 경로 (지원 표에서 나온 순서)

1. Python 3.10 그대로: 2.16 → 3.0 → 4.0 → 4.1 LTS → … → 5.1. 이 구간에서 StreamField JSON 변환, `Query` 기록 이동, `wagtail.core`와 패널 import 정리를 한다.
2. 5.2 LTS에서 Python 3.12로 바꾼다.
3. 6.x: ModelAdmin과 ES5를 걷어 낸다. Django는 4.2 → 5.x.
4. 7.2 이상에서 Django 6.0으로 올린다.
5. 8.0 → 8.1.0(키트 상한)으로 올리고, Django는 6.0 또는 6.1.

판마다 이 파일의 1장을 다시 확인한다.
