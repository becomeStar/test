# 문제 기록 초안 — Wagtail 8.1 · Django 6 · Python 3.12 업그레이드

- 출처: `notes/gap.md`의 표(행 이름을 그대로 인용), `notes/keep.md`의 기능(A 공통, B-번호 화면, C 블록, D 검색, E API·숨은 결과). `notes/request.md`는 저장소에 없어서 대화의 요청("유저가 쓰는 기능은 그대로 둔다")을 기준으로 삼았다.
- 고른 기준:
  - gap.md에서 **막음**인 줄
  - keep.md의 기능을 **깨뜨릴 수 있는** 줄(추측 포함)
  - 나머지는 맨 아래 「올리지 않은 줄」에 이유와 함께 모았다.
- 이 초안은 **올릴 후보**다. 무엇을 올릴지는 사용자가 고른다.
- 명령 표기:
  - `python`은 프로젝트 venv의 파이썬이다. Windows는 `.\.venv\Scripts\python.exe`, macOS·Linux는 `.venv/bin/python`.
  - `kituv`는 `py -3.12 ..\setup\kituv.py`이다. macOS·Linux는 `python3 ../setup/kituv.py`.
  - `curl`은 개발 서버 `http://127.0.0.1:8040` 기준이다.

## 확인을 위한 준비 (문제가 아니라, 여러 문제의 확인이 기대는 것)

업그레이드를 **시작하기 전에** 지금 상태를 기준선으로 저장해 두면, 아래의 "같음" 확인을 비교로 할 수 있다.

1. **화면 HTML**: 공개 페이지 30개, `/search/?q=bread`, `/blog/tags/yeast/`, `/contact-us/`를 받아 둔다. 페이지 주소는 `curl "…/api/v2/pages/?limit=20&offset=0"`과 `offset=20`의 `meta.html_url`에서 얻는다.
2. **API JSON**: `/api/v2/pages/`, `/api/v2/pages/?type=breads.BreadPage&fields=*`, `/api/v2/images/`, `/api/v2/images/8/`, `/api/v2/documents/`
3. **DB 숫자**:

   ```
   python manage.py shell -c "from wagtail.core.models import Page; from wagtail.contrib.forms.models import FormSubmission; from wagtail.search.models import Query, QueryDailyHits; from wagtail.images.models import Rendition; print(Page.objects.live().count(), FormSubmission.objects.count(), Query.objects.count(), QueryDailyHits.objects.count(), Rendition.objects.count())"
   ```

   지금 값(실측): 공개 페이지 31(루트 포함), 문의 1, 검색어(아래 3번 확인으로 채움), 변환본 46
4. **DB 파일 사본**: `bakerydemodb`를 복사해 두면 마이그레이션을 다시 시험할 수 있다.

---

## 묶음 (서로 얽혀 함께 풀어야 하는 것)

| 묶음 | 문제 | 왜 함께인가 |
|---|---|---|
| G1 단계 경로 | P-01, P-02, P-04, P-05, P-06, P-08, P-10 | 지원 표상 판을 건너뛸 수 없다(Python 3.12는 Wagtail 5.2부터, Django 6은 7.2부터, `gap.md` 머리말). P-10은 Wagtail 3.0~5.x에서, P-08의 데이터 이동은 그 명령이 남아 있는 중간 판에서 해야 한다. 판을 올릴 때마다 P-04와 P-06의 import가 먼저 고쳐져 있어야 기동된다 |
| G2 Font Awesome | P-03 | 패키지, 템플릿, 프런트 CSS, setuptools 네 줄이 한 원인이다 |
| G3 검색어 기록 모델 이동 | P-08, P-09, (P-16) | 같은 모델 이동(`wagtailsearch.Query` → `search_promotions`)에서 나온 코드, 데이터, 픽스처 문제다 |
| G4 운영 배포 | P-11, P-12, P-13 | 모두 `requirements/production.txt`와 `settings/production.py`를 함께 바꿔야 한다 |
| G5 이미지 | P-14, P-19, (P-12) | Pillow 판, 변환본 재생성, 운영 저장 위치가 모두 "이미지가 나온다"는 같은 결과에 걸린다 |

---

## 문제

### P-01 Python 런타임이 3.12가 아님

- 분류: 패키지 · 판정: **막음** · 영향: 전체
- 근거:
  - `gap.md` 패키지 「Python」: Django 6.0/6.1 → Python ≥3.12, Wagtail 8.1 → ≥3.11
  - `.venv` 3.10.22, `runtime.txt:1`(python-3.10.2), `Dockerfile:1,33`(python:3.9-slim, `python3.9 -m venv`)
- 완료 상태: 개발 venv, `runtime.txt`, `Dockerfile`이 모두 Python 3.12.x를 가리키고, 그 위에서 서버가 뜬다.
- 확인 방법:
  1. `python --version` → `Python 3.12.x`
  2. `runtime.txt`와 `Dockerfile`의 `FROM`, venv 줄에 3.12가 적혀 있는지 본다.
  3. `python manage.py runserver 8040` 후 `curl -s -o NUL -w "%{http_code}" http://127.0.0.1:8040/` → `200` (macOS는 `NUL` 대신 `/dev/null`)
- 함께 풀 문제: G1. Wagtail 5.2 이전 판은 3.12를 지원하지 않으니, 5.2에 도달한 뒤에 바꾼다. P-14(Pillow)도 같이 걸린다.

### P-02 requirements의 핵심 패키지 범위가 대상 판을 막음

- 분류: 패키지 · 판정: **막음** · 영향: 전체(debug-toolbar는 서버 기동)
- 근거: `gap.md` 패키지 「Django」, 「Wagtail」, 「django-debug-toolbar」
  - `requirements/base.txt:1` `Django>=4.0,<4.1`. Wagtail 8.1은 `Django>=5.2`를 요구한다.
  - `requirements/base.txt:3` `wagtail>=2.16,<2.17`. 목표는 8.1.0이고, 키트 상한도 8.1.0이다(`setup/kit.json` exclude_newer 2026-12-05).
  - `requirements/base.txt:5` `django-debug-toolbar>=3.2,<4`(Django 4.1까지 표기). Django 6에 맞는 판은 8.0.0이다. 9.0.0은 기준일 뒤에 나왔다. 운영에서도 항상 켜져 있다(`settings/base.py:66,78`, `urls.py:5,24`).
- 완료 상태: 설치된 판이 Django 6.0.x 또는 6.1.x, wagtail 8.1.0, django-debug-toolbar 8.0.x 이상이고, 의존성 충돌이 없다.
- 확인 방법:
  1. `kituv pip list -p .venv`에서 `django`, `wagtail`, `django-debug-toolbar` 판을 본다.
  2. `kituv pip check -p .venv` → `All installed packages are compatible`
  3. `python manage.py check` → `System check identified no issues`
- 함께 풀 문제: G1. 한 번에 8.1로 올리지 말고 판마다 범위를 바꾼다. P-15도 함께 풀린다.

### P-03 wagtailfontawesome가 최신 Wagtail에서 import되지 않음 (모든 화면과 아이콘)

- 분류: 패키지 + 템플릿 + 프런트 · 판정: **막음** · 영향: A의 모든 화면, A Font Awesome 아이콘, A 푸터 링크 아이콘, A 브레드크럼 홈 아이콘
- 근거:
  - `gap.md` 패키지 「wagtailfontawesome」: `requirements/base.txt:4`, `settings/base.py:65`. 최신 1.2.1도 `wagtail_hooks.py:2,9-14`에서 `pkg_resources`와 `wagtail.core.hooks`를 불러온다.
  - `gap.md` 패키지 「setuptools」: `setup/lock-2022.txt:2,24`가 81.0.0에 묶여 있다. 82.0.0에는 `pkg_resources`가 없다.
  - `gap.md` 템플릿 첫 줄: `templates/includes/head.html:30-31`의 `{% load wagtailfontawesome %}{% fontawesome_css %}`. 패키지만 빼면 TemplateSyntaxError가 난다.
  - `gap.md` 프런트 「Font Awesome 아이콘 CSS」: `templates/includes/footer.html:9-27`, `templates/tags/breadcrumbs.html:11`
- 완료 상태:
  - `wagtailfontawesome`이 설치 목록과 `INSTALLED_APPS`에서 빠지고, 템플릿에 `fontawesome_css`가 없다.
  - setuptools 82 이상에서도 서버가 뜬다.
  - 푸터 소셜 아이콘 3개와 브레드크럼 홈 아이콘이 지금처럼 보인다.
- 확인 방법:
  1. `kituv pip list -p .venv`에 `wagtailfontawesome`이 없다. `setuptools`는 82 이상이어도 된다.
  2. `grep -rn "fontawesome" bakerydemo/settings bakerydemo/templates` → 대체 CSS를 불러오는 줄 말고는 없다.
  3. 기준선의 30페이지가 모두 `200`이다.
  4. 브라우저에서 `/about/`을 열어 푸터의 GitHub·Twitter·링크 아이콘과 브레드크럼의 집 아이콘을 눈으로 본다.
- 함께 풀 문제: G2. Wagtail 5.0 이상으로 넘어가기 전에 풀어야 한다(G1).

### P-04 앱 코드의 `wagtail.core` import (Wagtail 5.0에서 삭제)

- 분류: 코드 · 판정: **막음** · 영향: 전체
- 근거: `gap.md` 코드 「`wagtail.core` 삭제(5.0)」
  - `settings/base.py:60`, `urls.py:9`
  - `base/models.py:16-17`, `blog/models.py:14-15`, `breads/models.py:10-11`, `locations/models.py:9,11`
  - `base/blocks.py:3`, `base/templatetags/navigation_tags.py:3`, `search/views.py:5`, `base/management/commands/load_initial_data.py:8`
- 완료 상태: 마이그레이션을 뺀 앱 코드에 `wagtail.core`가 없고, 8.1에서 `manage.py check`를 통과한다.
- 확인 방법:
  1. `grep -rn "wagtail\.core" bakerydemo --include=*.py | grep -v /migrations/` → 0줄
  2. `python manage.py check` → 문제 없음
  3. 기준선 화면 비교: 메뉴, 브레드크럼, 푸터 문구가 같다(A 메뉴·브레드크럼·푸터 문구).
- 함께 풀 문제: G1. P-05, P-06과 같은 판(5.0 직전)에서 함께 고친다.

### P-05 앱 마이그레이션 8개가 `wagtail.core`를 불러옴

- 분류: 코드 · 판정: **막음**(`migrate`가 import 단계에서 실패) · 영향: 전체
- 근거: `gap.md` 코드 「앱 마이그레이션 8개」
  - `base/migrations/0001_initial.py:58`, `base/migrations/0002_auto_20170329_0055.py`
  - `blog/migrations/0001_initial.py`, `0003_auto_20170329_0055.py`
  - `breads/migrations/0001_initial.py`, `0003_auto_20170329_0055.py`
  - `locations/migrations/0001_initial.py`, `0003_auto_20170329_0055.py`
- 완료 상태: 지금 DB의 사본과 빈 DB 모두에서 `migrate`가 끝까지 돈다.
- 확인 방법:
  1. `grep -rln "wagtail\.core" bakerydemo/*/migrations` → 0개
  2. DB 사본으로 `python manage.py migrate` → 오류 없음. `python manage.py showmigrations`에서 모든 줄이 `[X]`이다.
  3. 빈 DB(`DATABASE_URL`을 새 파일로 지정하거나 DB 파일을 치운 상태)에서 `python manage.py migrate` → 오류 없음
- 함께 풀 문제: G1. P-04, P-10. 마이그레이션 파일을 고칠지 정리(squash)할지는 P-10의 변환 마이그레이션과 함께 정한다.

### P-06 편집 패널 모듈과 클래스 삭제 (Wagtail 5.0)

- 분류: 코드 · 판정: **막음**(모델 import 실패) · 영향: 기동 전체. 기능은 관리자 화면만.
- 근거: `gap.md` 코드 「편집 패널 모듈과 클래스 삭제(5.0)」
  - `base/models.py:8-19`, `blog/models.py:13,16,18`, `breads/models.py:7-9,14`, `locations/models.py:10,13`
- 완료 상태: `edit_handlers`, `StreamFieldPanel`, `ImageChooserPanel`, `SnippetChooserPanel`이 코드에 없고, 페이지 종류마다 관리자 편집 화면이 열려 저장된다.
- 확인 방법:
  1. `grep -rnE "edit_handlers|StreamFieldPanel|ImageChooserPanel|SnippetChooserPanel" bakerydemo --include=*.py | grep -v /migrations/` → 0줄
  2. `/admin/`에서 홈, 빵, 지점, 블로그 글, 갤러리, 문의 폼, 일반 페이지를 하나씩 열어 "초안 저장"을 눌러 본다. 오류가 없어야 한다.
- 함께 풀 문제: G1. P-04와 같은 판에서 고친다.

### P-07 ModelAdmin 삭제 (Wagtail 6.0)

- 분류: 코드 · 판정: **막음** · 영향: A 푸터 문구(편집 메뉴 위치가 바뀜). 관리자의 빵 분류와 People 메뉴.
- 근거: `gap.md` 코드 「ModelAdmin 삭제(6.0)」: `settings/base.py:57`, `base/wagtail_hooks.py:1-2,71-72`
- 완료 상태:
  - `wagtail.contrib.modeladmin`이 설정과 코드에 없다.
  - 관리자에서 빵 재료, 빵 종류, 원산지, People, Footer Text를 계속 고칠 수 있다.
  - Footer Text를 고치면 사이트 푸터에 반영된다.
- 확인 방법:
  1. `grep -rn "modeladmin" bakerydemo` → 0줄
  2. `/admin/`의 사이드바에서 다섯 모델을 찾아 하나씩 연다.
  3. Footer Text를 바꾸고 저장한 뒤 `/` 푸터에 바뀐 문구가 나오는지 본다. 원래 문구로 되돌려 둔다.
- 함께 풀 문제: 없음. 6.0으로 올리기 전에 풀면 된다.

### P-08 검색어 기록 모델 `Query`의 이동 (코드와 데이터)

- 분류: 코드 + 데이터 · 판정: **막음**(코드), 위험(데이터) · 영향: D 검색 전체, D 검색어 기록, E 검색어 기록 보존
- 근거:
  - `gap.md` 코드 「`wagtail.search.models.Query` 삭제(6.0)」: `search/views.py:6`
  - `gap.md` 데이터 「기존 검색어 기록」: 기록을 옮기는 `copy_daily_hits_from_wagtailsearch` 명령이 8.1에 없다. 어느 판까지 있는지는 추측이다.
  - `wagtail.contrib.search_promotions`는 이미 `settings/base.py:44`에 들어 있다.
- 완료 상태:
  - `/search/?q=…`가 200이고, 검색할 때마다 새 위치(`wagtail.contrib.search_promotions.models.Query`)에 횟수가 쌓인다.
  - 업그레이드 전의 검색어와 일별 횟수가 새 위치에 같은 수로 남아 있다.
- 확인 방법:
  1. 업그레이드 **전**에 `python manage.py shell -c "from wagtail.search.models import Query, QueryDailyHits; print(Query.objects.count(), QueryDailyHits.objects.count())"`을 적어 둔다.
  2. 업그레이드 **후**에 `python manage.py shell -c "from wagtail.contrib.search_promotions.models import Query, QueryDailyHits; print(Query.objects.count(), QueryDailyHits.objects.count())"` → 1번과 같다.
  3. `curl -s "http://127.0.0.1:8040/search/?q=bread"`를 한 번 부르고 2번을 다시 실행한다. `bread`의 오늘 횟수가 1 늘었는지 본다.
- 함께 풀 문제: G1(데이터 이동은 그 명령이 있는 중간 판에서), G3(P-09, P-16)

### P-09 초기 데이터 픽스처가 옮겨진 모델을 가리킴

- 분류: 데이터 · 판정: **막음**(`load_initial_data`) · 영향: 초기 데이터를 다시 넣을 때 화면 전체(새 환경과 Docker 셋업)
- 근거:
  - `gap.md` 데이터 「픽스처의 `wagtailsearch.query`와 `querydailyhits`」: `base/fixtures/bakerydemo.json:1142`부터
  - `base/management/commands/load_initial_data.py:8`의 `wagtail.core` import(P-04)
- 완료 상태: 빈 DB에서 `migrate` 다음 `load_initial_data`가 끝까지 돌고, 공개 페이지 수와 화면이 기준선과 같다.
- 확인 방법:
  1. 빈 DB에서 `python manage.py migrate`, 이어서 `python manage.py load_initial_data` → 오류 없음
  2. 기준선의 DB 숫자 명령으로 공개 페이지 31을 확인한다.
  3. `/`, `/breads/`, `/blog/`가 기준선 HTML과 같은지 본다.
- 함께 풀 문제:
  - G3(P-08)
  - P-04
  - P-10: 픽스처 안의 StreamField 값은 문자열이다. JSON 저장 방식에서 그대로 읽히는지는 **추측**이다.

### P-10 StreamField 저장 방식을 text에서 JSON으로 변환

- 분류: 데이터 · 판정: **막음** · 영향: B-1, 3, 5, 8, 9, 10, 11 본문, C 블록 전부(제목, 문단, 이미지, 인용, 임베드)
- 근거: `gap.md` 데이터 「StreamField 저장 방식(text → JSON)」
  - DB의 `base_homepage.body`가 `text`(실측). 마이그레이션에 `use_json_field`가 0건이다.
  - Wagtail 5.0이 변환을 요구하고, 6.0부터 `use_json_field`를 무시한다. 그래서 3.0~5.x 판에서 변환 마이그레이션을 만들어야 한다(3.0, 5.0, 6.0 노트).
- 완료 상태:
  - 모든 StreamField에 JSON 변환 마이그레이션이 적용됐다.
  - 기준선의 모든 페이지 본문이 같은 HTML로 나온다.
  - 관리자에서 본문을 고쳐 저장할 수 있다.
- 확인 방법:
  1. `python manage.py showmigrations base blog breads locations`에서 변환 마이그레이션이 `[X]`이다.
  2. `python manage.py makemigrations --check --dry-run` → `No changes detected`
  3. 기준선 HTML과 비교한다. 홈, 빵 상세 1개, 지점 상세 1개, 블로그 글 1개, 갤러리, 문의 폼, 일반 페이지에서 본문 부분이 같아야 한다.
  4. 관리자에서 `/about/` 본문에 제목 블록을 하나 넣어 저장하고, 화면에 나왔다가 지우면 원래대로 돌아오는지 본다.
- 함께 풀 문제: G1. Wagtail 3.0~5.x 판에서만 할 수 있다. P-05와 P-09도 걸린다.

### P-11 운영 Elasticsearch 5 백엔드

- 분류: 코드 + 패키지 · 판정: 운영은 **막음** · 영향: D 운영 Elasticsearch 검색
- 근거:
  - `gap.md` 코드 「Elasticsearch 5 백엔드, `INDEX` 옵션」: `settings/production.py:54`(`elasticsearch5`), `settings/base.py:182`(`INDEX`)
  - `gap.md` 패키지 「운영 패키지」: `requirements/production.txt:2` `elasticsearch==5.5.3`. ES5 백엔드는 Wagtail 6.0에서 삭제됐고, 8.1에는 ES7/8/9와 OpenSearch만 있다.
- 완료 상태: `ELASTICSEARCH_ENDPOINT`를 설정한 운영 설정이 8.1의 ES7 이상 또는 OpenSearch 백엔드를 가리키고, 색인을 만든 뒤 검색 결과가 나온다.
- 확인 방법:
  1. 운영 설정으로 `python manage.py diffsettings --settings=bakerydemo.settings.production`을 실행해 `WAGTAILSEARCH_BACKENDS`의 `BACKEND`에 `elasticsearch5`가 없는지 본다. `ELASTICSEARCH_ENDPOINT`와 DB 환경변수가 필요하다.
  2. 시험용 ES 또는 OpenSearch에 대고 `python manage.py update_index` → 오류 없음
  3. `/search/?q=bread` 결과가 0건이 아닌지 본다.
- 함께 풀 문제: G4(P-13), P-16

### P-12 운영 정적 파일과 업로드 파일 저장 설정 (Django 5.1에서 삭제)

- 분류: 코드 + 패키지 · 판정: **위험(높음)**. 오류 없이 무시된다. · 영향: A 정적·이미지(운영). 운영의 모든 화면 CSS와 이미지.
- 근거:
  - `gap.md` 코드 「저장소 설정 삭제(Django 5.1)」: `settings/production.py:92`(`STATICFILES_STORAGE`), `:101`, `:110`(`DEFAULT_FILE_STORAGE`)
  - `gap.md` 패키지 「운영 패키지」: `requirements/production.txt:7`(whitenoise <5.1), `:10`(django-storages <1.9), `:8,12`(boto3, botocore), `:9`(google-cloud-storage)
- 완료 상태:
  - 운영 설정에 `STORAGES`가 있고, `collectstatic`이 해시 붙은 매니페스트 파일을 만든다.
  - S3나 GCS 환경변수를 주면 업로드가 그쪽으로 간다.
- 확인 방법:
  1. 운영 설정으로 `python manage.py diffsettings --settings=bakerydemo.settings.production`을 실행해 `STORAGES`가 나오고 `STATICFILES_STORAGE`와 `DEFAULT_FILE_STORAGE`가 없는지 본다.
  2. 운영 설정으로 `python manage.py collectstatic --noinput`을 실행하고 `collect_static/staticfiles.json`이 생겼는지 본다(`Dockerfile:60`과 같은 방식).
  3. 운영 설정으로 띄운 서버에서 `/`의 CSS 주소에 해시가 붙어 있고 `200`인지 본다.
- 함께 풀 문제: G4(P-13), G5(P-19)

### P-13 그 밖의 운영 패키지가 Python 3.12와 Django 6 지원 범위 밖

- 분류: 패키지 · 판정: 운영은 **막음**. 3.12에서 설치되는지는 **추측**. · 영향: 운영 배포 전체
- 근거: `gap.md` 패키지 「운영 패키지」
  - `requirements/production.txt:4` dj-database-url 0.4.1, `:5` uwsgi, `:6` psycopg2 `>=2.7,<3.0`(Django 6.0은 2.9.9 이상), `:14` django-redis 5.2.0(Django 4.0까지), `:15` django_cache_url 2.0.0(Python 3.5까지)
  - ES 패키지는 P-11에서, 저장소 패키지는 P-12에서 다룬다.
- 완료 상태: Python 3.12에서 `requirements/production.txt`가 키트 기준일 안의 판으로 풀리고, 충돌이 없다.
- 확인 방법:
  1. 설치하지 않고 풀어만 본다: `kituv pip compile requirements.txt --python-version 3.12` → 오류 없이 판 목록이 나온다.
  2. 운영 venv를 따로 만들어 설치한 뒤 `kituv pip check -p <운영 venv>` → 충돌 없음
- 함께 풀 문제: G4(P-11, P-12), P-01

### P-14 Pillow 9.5.0이 Python 3.12에 맞지 않을 수 있음

- 분류: 패키지 · 판정: 위험. 설치되는지는 **추측**. · 영향: 이미지가 나오는 모든 화면(B-1~11의 이미지, C 이미지 블록, B-9 갤러리)
- 근거: `gap.md` 패키지 「Pillow」. 지금 9.5.0이고 분류자는 Python 3.11까지다. Django 6.0 노트는 Python 3.12와 맞는 첫 판을 10.1.0으로 적는다.
- 완료 상태: Pillow 10.1 이상이 설치돼 있고, 원본 이미지 37장과 화면의 모든 이미지가 뜬다.
- 확인 방법:
  1. `kituv pip list -p .venv`에서 `pillow`가 10.1 이상이다.
  2. `/gallery/`를 열어 이미지가 모두 보이는지 본다.
  3. 기준선 HTML의 `<img src>`를 모두 `curl -s -o NUL -w "%{http_code}"`로 불러 `200`인지 본다.
- 함께 풀 문제: G5, P-01

### P-15 Wagtail 8.1이 끌고 오는 패키지의 큰 판 변경

- 분류: 패키지 · 판정: 위험. 동작이 같은지는 **추측**. · 영향: B-3 빵 재료(modelcluster), B-8 블로그 태그(taggit), C 문단 리치 텍스트(draftjs_exporter), 이미지(Willow)
- 근거: `gap.md` 패키지 「Wagtail 8.1이 끌고 오는 패키지」
  - modelcluster 5.3 → ≥6.5,<7
  - taggit 2.1.0 → ≥5,<7
  - draftjs_exporter 2.1.7 → ≥7.3
  - Willow 1.4.1 → ≥1.11
  - 그 밖에 treebeard, DRF, django-filter, bs4와 새 패키지들
- 완료 상태: 아래 화면이 기준선과 같다.
- 확인 방법: 기준선 HTML과 비교한다.
  - `/breads/anadama-bread/`의 재료 목록
  - `/blog/wild-yeast/`의 태그 링크
  - `/blog/`의 태그 모음
  - `/blog/tags/yeast/`의 글 목록
  - 문단 블록이 있는 페이지 하나의 리치 텍스트(내부 링크 포함)
- 함께 풀 문제: P-02. 판을 올릴 때마다 함께 바뀐다.

### P-16 검색 엔진 교체(modelsearch)로 결과나 순서가 달라질 수 있음

- 분류: 코드 · 판정: 위험. 결과와 순서가 같은지는 **추측**. · 영향: D 검색 대상, D 결과 순서
- 근거: `gap.md` 코드 「검색 엔진이 modelsearch로 바뀜(7.2)」
  - `settings/base.py:181`, `search/views.py:21-35`
  - DB 백엔드 경로는 8.1에도 호환용으로 남아 있다(확인).
- 완료 상태: 정해 둔 검색어에서 결과 목록과 순서가 기준선과 같다. 다르면 사용자가 받아들일지 정한 기록이 있다.
- 확인 방법:
  1. 업그레이드 전후로 `curl -s "http://127.0.0.1:8040/search/?q=<검색어>"`를 받아 결과 `<li>` 목록을 비교한다. 검색어 예: `bread`, `yeast`, `rye`, `new york`, `iceland`, `없는말`
  2. 두 번째 페이지도 비교한다: `/search/?q=bread&page=2`
- 함께 풀 문제: G3(P-08), P-11

### P-17 블로그 태그 페이지를 고칠 때 지금 화면이 바뀔 수 있음

- 분류: 코드 · 판정: 위험(그 코드를 바꿀 때만) · 영향: B-7 블로그 태그별 목록
- 근거: `gap.md` 코드 「태그 페이지를 `render()`로 그리면서 `page`를 넘기지 않음」
  - `blog/models.py:194-198`. 지금은 빈 `<h1></h1>`이고 태그 모음이 없다(실측).
  - 8.1의 `RoutablePageMixin.render()`(`contrib/routable_page/models.py:175`)로 바꾸면 제목과 태그 모음이 생긴다.
- 완료 상태: `/blog/tags/yeast/`가 기준선과 같다. 또는 바뀐 화면을 사용자가 받아들인 기록이 있다. 없는 태그는 메시지와 함께 `/blog/`로 302 이동한다.
- 확인 방법:
  1. `/blog/tags/yeast/` HTML을 기준선과 비교한다. `<h1>`, `blog-tags`, "Viewing all blog posts by", 글 3개를 본다.
  2. `curl -s -o NUL -w "%{http_code} %{redirect_url}" http://127.0.0.1:8040/blog/tags/nope/` → `302 …/blog/`
  3. `/blog/tags/` → `302 …/blog/`
- 함께 풀 문제: P-04와 P-06(같은 파일 `blog/models.py`를 고칠 때 함께 본다)

### P-18 이미 받은 문의 기록이 그대로 남는지

- 분류: 데이터 · 판정: 위험(**추측**) · 영향: E 문의 기록 보존, B-10 제출 결과
- 근거: `gap.md` 데이터 「기존 문의 기록(1건)」. 저장 형식을 바꾸는 마이그레이션이 있을 수 있다(추측). `base/models.py:342`(`AbstractEmailForm`)
- 완료 상태:
  - 문의 1건의 내용이 그대로 있고, 관리자 Forms에서 보이고 CSV로 내려받아진다.
  - 새로 제출하면 1건이 늘고, 콘솔 메일에 "라벨: 값" 줄들이 나온다.
- 확인 방법:
  1. 전후로 `python manage.py shell -c "from wagtail.contrib.forms.models import FormSubmission as F; s=F.objects.first(); print(F.objects.count(), s.submit_time, s.form_data)"`를 실행해 값이 같은지 본다.
  2. `/admin/forms/`에서 문의 폼을 열고 CSV 내보내기를 눌러 본다.
  3. `/contact-us/`에서 다섯 칸을 채워 제출한다. 감사 페이지가 나오고, 서버 콘솔에 `Subject: Contact message from Wagtail Demo site` 메일이 찍히는지 본다. 1번의 개수도 1 늘어야 한다.
- 함께 풀 문제: G1(어느 판의 마이그레이션에서 바뀌는지는 추측이라 판마다 1번을 실행)

### P-19 이미지 변환본이 다시 만들어지면 주소가 바뀌거나 깨질 수 있음

- 분류: 데이터 · 판정: 위험(**추측**) · 영향: 이미지가 나오는 모든 화면
- 근거: `gap.md` 데이터 「이미지 변환본(rendition) 46건」(실측), 5.1 노트(변환본을 기본으로 캐시)
- 완료 상태: 업그레이드 뒤 모든 화면의 `<img>`와 히어로 배경 이미지 주소가 `200`이다.
- 확인 방법:
  1. 기준선의 30페이지에서 `src="…"`와 `background-image:url('…')` 주소를 뽑아 모두 `200`인지 본다.
  2. 변환본 개수를 전후로 비교한다. 개수가 늘어도 되지만, 깨진 이미지는 없어야 한다.
  3. 브라우저에서 `/`, `/breads/`, `/locations/`, `/gallery/`를 눈으로 본다.
- 함께 풀 문제: G5(P-14, P-12)

---

## 올리지 않은 줄

`gap.md`에서 「막음」이 아니고, `keep.md`의 기능을 깨뜨리지 않는다고 본 줄이다. 다른 문제에 합친 줄도 여기에 적었다.

| gap.md의 줄 | 이유 |
|---|---|
| 패키지 「setuptools」 | P-03에 합침(같은 원인) |
| 패키지 「django-dotenv」 | 표준 라이브러리만 써서(`dotenv.py:1-4`) 3.12에서 깨질 곳이 없음 |
| 코드 「`BASE_URL`이 인식되지 않음(5.0)」 | 관리자 알림 메일 링크에만 영향. 체크리스트 기능이 아니고 기동도 막지 않음 |
| 코드 「`USE_L10N` 삭제(Django 5.0)」 | 원래 `True`였고 Django 5.0부터는 그 값이 고정됨. 날짜 표시는 P-10과 P-15의 기준선 비교에서 함께 보임 |
| 코드 「`DEFAULT_AUTO_FIELD` 기본값 변경」 | `settings/base.py:91`에서 이미 고정. 영향 없음 |
| 코드 「블로그 태그 주소(`@route`)와 미리보기 덮어쓰기」 | 8.1에도 `route`가 있고 덮어쓰기가 우선함(확인). 화면이 바뀌는 경우는 P-17로 올림 |
| 코드 「메뉴, 브레드크럼, 푸터 템플릿 태그가 쓰는 API」 | 쓰는 API가 8.1에 모두 있음(확인). import만 고치면 되니 P-04에 포함 |
| 코드 「지점 "영업 중" 판단」 | Python 3.12에서도 `datetime.now()` 동작이 같음 |
| 코드 「문의 폼 처리」 | 8.1의 `serve`, `render_email`, 메일 헤더가 지금과 같음(확인). 데이터와 제출 결과 확인은 P-18에 넣음 |
| 코드 「API v2」 | 8.1의 필드 목록이 지금 응답과 같음(확인). 경고는 8.2부터라 목표 밖 |
| 코드 「사이트맵」 | 바뀐 점은 다국어 페이지 포함뿐인데 지금은 en만 있음 |
| 코드 「RedirectMiddleware, 문서 내려받기 주소」 | 미들웨어는 8.1에 있음(확인). 리다이렉트와 문서가 모두 0건이라 지금 깨질 것이 없음 |
| 코드 「슬래시 붙이기 301, 안내 메시지, 페이지 나누기」 | Django 기본 동작이 바뀌었다는 근거가 없음(추측). 기준선 비교(P-16, P-17)에서 함께 보임 |
| 코드 「블록과 메뉴의 `fa-*` 아이콘, 패널 `classname`」 | 관리자 화면의 아이콘과 배치만 바뀜. 기동을 막지 않음 |
| 템플릿 「Wagtail 태그 `pageurl`, `richtext`, `image`, `wagtailuserbar` …」 | 8.1에 모두 있음(확인) |
| 템플릿 「홈 홍보 문구를 `\|safe`로 출력」 | 업그레이드로 출력이 달라질 근거가 없음(추측). P-10의 홈 기준선 비교에서 함께 보임 |
| 템플릿 「검색 결과, 페이지 나누기, 404, 500 화면」 | Django에서 삭제된 템플릿 태그를 쓰지 않음(grep 0건) |
| 프런트 「Font Awesome 아이콘 CSS」 | P-03에 합침 |
| 프런트 「jQuery 1.12.4, Bootstrap」 | 저장소 안 static 파일이라 업그레이드와 무관 |
| 프런트 「Google Maps JS, 지도 링크」 | 외부 서비스라 업그레이드와 무관 |
| 프런트 「개발 환경의 static·media 제공」 | Django `static()` 동작이 같음 |
| 데이터 「원본 이미지 형식」 | jpg/png뿐이라 8.0의 WebP/AVIF 변경과 무관 |
| 데이터 「임베드」 | 임베드 0건, 픽스처에도 URL이 없음 |
| 데이터 「Wagtail 자체 마이그레이션 의존성」 | 앱이 기대는 `wagtailcore 0032`, `wagtailimages 0018`이 8.1에 있음(확인) |
| 데이터 「Site 설정 `127.0.0.1:8000`」 | DB 값이라 그대로 |
