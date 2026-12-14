# bakerydemo 업그레이드 검증 기준 — 목표, 유지할 기능, 완료 기준, 변경 범위

- 검증 기준 = 올리기 전후에 바뀌면 안 되는 기능(회귀 테스트)과, 「됐다」고 볼 조건과, 고쳐도 되는 파일의 목록이다.
- 요청: `notes/request.md` · 지킬 기능 체크리스트: `notes/keep.md` · 문제 기록: `notes/problems.md` · 일하는 규칙: `CLAUDE.md`
- 테스트가 「맞다」고 볼 값은 **2022년 원본(커밋 `e6ce35a`)이 실제로 낸 출력**이다. 출력은 `tests/expected/`에 있다. 업무 규칙으로 계산한 값이나, 올리는 도중의 화면 값을 정답으로 쓰지 않는다.
- 표의 번호(A1 · B7 …)는 `notes/keep.md`의 절과 행에서 왔다. 「기능 한 줄 → 테스트 → 테스트 출력」을 잇는 고리로 쓴다.

| 이 문서의 절 | 채우는 때 | 채우는 사람 |
|---|---|---|
| 목표 · 완료 기준 · 변경 범위 | 올리기 전(지금) | Claude가 쓰고 사용자가 확인 |
| 유지할 기능 표의 「기대값」 칸 | `tests/expected/`를 받은 뒤 | 사용자(기대값 파일을 직접 받음) |
| 유지할 기능 표의 「테스트」 칸 | 기능 중심 테스트 단계 | feature-tests 스킬(사용자가 확인) |

## 목표

- Wagtail 2.16.3 · Django 4.0.10 · Python 3.10.22 → **Wagtail 8.1.0 · Django 6.0.x 또는 6.1.x · Python 3.12.x**
  - Wagtail은 키트 상한이 8.1.0이다. `setup/kit.json`의 exclude_newer가 2026-12-05라서 8.1.1은 쓸 수 없다.
- 유저가 쓰는 기능은 그대로 둔다(`notes/request.md`).
- 목표 판으로 한 번에 올린다(`CLAUDE.md` 「공통 규칙」).
  - 주의: StreamField 변환(P-10)과 검색어 기록 이동(P-08)은 중간 판에서만 하는 길이 문서에 있다. 이 충돌은 「열린 문제」에 둔다.

## 유지할 기능 (회귀 테스트: 올리기 전후 모두 통과)

- 「기대값」은 `tests/expected/` 안의 자리다. 아직 받지 않았다. 받는 스크립트(`capture_expected.sh`)가 만드는 이름을 적었고, 받은 뒤 사용자가 확정한다.
- 「비교에서 뺄 것」은 시각이나 요청마다 달라져서 2022 출력과 글자 그대로 견줄 수 없는 부분이다.

| 번호 | 유지할 기능 (사람이 읽는 이름) | 기대값 (`tests/expected/`) | 비교에서 뺄 것 | 테스트 |
|---|---|---|---|---|
| A1 | 상단 메뉴: 메뉴 표시 페이지, 드롭다운, 현재 페이지 강조 | `pages/*.html`의 `<nav id="main-navigation">` | — | |
| A2 | 브레드크럼: 홈과 그 아래 단계에서는 숨김, 마지막 항목은 링크 없음 | `pages/*.html`의 `breadcrumb` | — | |
| A3 | 푸터 문구(FooterText)와 외부 링크 3개 | `pages/index.html`의 `<footer>` | — | |
| A4 | Font Awesome 아이콘(푸터, 브레드크럼 홈) | `pages/about.html`의 `fa-*` 요소와 아이콘 CSS 링크 | CSS 파일 이름(해시) | |
| A5 | 탭 제목과 meta description | `pages/*.html`의 `<title>`, `<meta name="description">` | — | |
| A6 | 로고 → 홈, 모바일 메뉴 토글 | `pages/index.html`의 `header` | — | |
| A7 | 헤더 검색 폼 `/search` → 301 `/search/?q=` | `other/status_redirects.tsv` | — | |
| A8 | 안내 메시지(없는 태그 → 메시지와 함께 이동) | `other/status_redirects.tsv`(`/blog/tags/nope/`) | — | |
| A9 | 편집자에게 보이는 Wagtail 유저바 | 없음(로그인 상태 출력은 받지 않음) | — | |
| A10 | `body class="template-<페이지 종류>"` | `pages/*.html`의 `<body>` | — | |
| A11 | 404 화면 | `other/404.html` | — | |
| A12 | 정적 파일과 업로드 이미지(개발) | `pages/*.html`의 `<img src>`, `background-image` 주소가 모두 200 | 변환본 파일 이름 | |
| B1 | 홈: 히어로, 홍보 영역, 본문, 추천 섹션 3개(최대 4/3/6개) | `pages/index.html` | 이미지 변환본 파일 이름 | |
| B2 | 빵 목록: 최근 발행순, 12개씩, 페이지 번호 보정, 원산지·종류 | `pages/breads.html`, `other/breads_p2.html` | — | |
| B3 | 빵 상세: 원산지, 종류, 재료, 본문, 이미지 | `pages/breads__*.html` | 이미지 변환본 파일 이름 | |
| B4 | 지점 목록: 이름순, 주소, Map 버튼 | `pages/locations.html` | — | |
| B5 | 지점 상세: 주소, 영업시간("Closed"), 영업 중 문구, 지도 | `pages/locations__*.html` | **영업 중 문구**(받은 시각에 따라 다름) | |
| B6 | 블로그 목록: 최신순, 카드, 태그 모음, 빈 목록 문구 | `pages/blog.html` | — | |
| B7 | 블로그 태그별 목록(지금은 빈 `<h1>`, 태그 모음 없음), 없는 태그와 `/blog/tags/`는 `/blog/`로 302 | `other/blog_tags_yeast.html`, `other/status_redirects.tsv` | — | |
| B8 | 블로그 글: 부제, 게시일, 저자, 태그 링크, 본문 | `pages/blog__*.html` | — | |
| B9 | 갤러리: 컬렉션 이미지 그리드, 이미지 제목 캡션 | `pages/gallery.html` | 이미지 변환본 파일 이름 | |
| B10 | 문의 폼: 항목 5개, 필수 표시, 도움말, 오류는 Subject만, 제출하면 같은 주소에서 감사 페이지 | `pages/contact-us.html` | **CSRF 토큰** | |
| B11 | 일반 페이지: 이미지, 제목, 본문(소개는 출력하지 않음) | `pages/about.html` | 이미지 변환본 파일 이름 | |
| C1~C5 | 본문 블록: 제목, 문단, 이미지, 인용, 임베드 | B1·B3·B5·B8·B9·B11의 본문 부분 | 이미지 변환본 파일 이름 | |
| D1 | 검색: 공개된 블로그·빵·지점만, 검색 필드 | `other/search_bread.html` | — | |
| D2 | 검색 결과 순서(페이지 트리 순) | `other/search_bread.html`의 결과 목록 순서 | — | |
| D3 | 검색 10개씩, 페이지 번호 보정 | `other/search_bread_p2.html` | — | |
| D4 | 검색 라벨, 안내 문구, 탭 제목 | `other/search_bread.html`, `other/search_empty.html` | — | |
| D5 | 검색할 때마다 검색어 횟수가 쌓임 | 없음(DB 결과. 받을 방법은 「열린 문제」) | — | |
| E1 | 페이지 API: 목록·상세·필터, meta 필드, limit 최대 20, 오류 형식 | `api/pages.json`, `api/pages_breads_all.json`, `api/page_61.json`, `api/pages_limit50_error.json`, `api/pages_bad_type_error.json` | — | |
| E2 | `pages/find/?html_path=` → 302 | `other/status_redirects.tsv` | — | |
| E3 | 이미지·문서 API(`width`, `height`, `download_url`) | `api/images.json`, `api/image_8.json`, `api/documents.json` | — | |
| E4 | 사이트맵 | `other/sitemap.xml` | — | |
| E5 | 문서 내려받기, 리다이렉트 | 없음(지금 둘 다 0건) | — | |
| E6 | 이미 받은 문의 기록 보존(1건)과 관리자 조회·CSV | 없음(DB 결과. 「열린 문제」) | — | |
| E7 | 문의 메일: "라벨: 값" 줄, 받는 주소, Auto-Submitted 헤더, 개발은 콘솔 출력 | 없음(콘솔 출력. 「열린 문제」) | — | |
| E8 | 기존 검색어 기록 보존 | 없음(DB 결과. 「열린 문제」) | — | |

- 범위 미정이라 표에 넣지 않은 것: **운영** 정적·이미지 저장소(A 운영), **운영** Elasticsearch 검색(D 운영), 관리자 화면. 넣을지는 `notes/request.md` 「사용자가 정할 것」에서 사용자가 정한다.

## 완료 기준 — 아래가 모두 참이면 「됐다」

| 번호 | 조건 | 확인 명령 또는 방법 | 기대 출력 |
|---|---|---|---|
| D-1 | 목표 판으로 설치됐다 | 키트로 새 가상환경의 `pip list`와 `pip check` | Python 3.12.x, django 6.0.x 또는 6.1.x, wagtail 8.1.0, `All installed packages are compatible` |
| D-2 | Django 점검을 통과한다 | `manage.py check` | `System check identified no issues` |
| D-3 | 모델과 마이그레이션이 맞다 | `manage.py makemigrations --check --dry-run` | `No changes detected` |
| D-4 | 2022 DB의 **사본**에서 마이그레이션이 끝까지 돈다 | 사본을 가리키는 설정으로 `manage.py migrate` | 오류 없음. `showmigrations`가 모두 `[X]` |
| D-5 | 유지할 기능 테스트가 **모두 있고** 모두 통과한다 | `manage.py test` | `Ran N tests` · `OK`. **N은 「유지할 기능」 표에서 테스트 칸이 찬 줄 수 이상**이고, `Ran 0 tests`는 「됐다」가 아니다 |
| D-6 | 유지할 기능의 출력이 기대값과 같다 | D-5의 테스트가 `tests/expected/`와 견준다 | 「비교에서 뺄 것」 말고는 같음 |
| D-7 | 기대값을 받은 뒤로 기대값이 그대로다 | `git diff --stat <기대값을 받은 커밋> -- tests/expected/` | 빈 출력 |
| D-8 | 「변경 범위」의 고칠 파일만 바뀌었다 | `git diff --name-only e6ce35a` | 아래 「고칠 파일」과 새 마이그레이션, `notes/`, `harness/`, `.claude/`, `CLAUDE.md`, `tests/` 말고는 없음 |
| D-9 | `notes/problems.md`의 막는 문제가 풀렸다 | 각 문제의 「완료 상태」와 「확인 방법」 | P-01~P-10 모두 완료 상태(P-11~P-13은 범위가 정해지면) |

## 변경 범위

### 고칠 파일 (`notes/problems.md`의 근거에서)

| 파일 | 왜 | 문제 |
|---|---|---|
| `requirements/base.txt` | 판 범위, wagtailfontawesome 제거(**고치기 전에 묻는다**, CLAUDE.md 「폴더」) | P-02, P-03 |
| `runtime.txt` · `Dockerfile` | Python 3.12 | P-01 |
| `bakerydemo/settings/base.py` · `dev.py` | `wagtail.core`, ModelAdmin, wagtailfontawesome, `BASE_URL`, `USE_L10N` | P-03, P-04, P-07 |
| `bakerydemo/urls.py` | `wagtail.core` | P-04 |
| `bakerydemo/base/models.py` · `blog/models.py` · `breads/models.py` · `locations/models.py` | `wagtail.core`, 편집 패널 | P-04, P-06 |
| `bakerydemo/base/blocks.py` · `base/templatetags/navigation_tags.py` · `base/management/commands/load_initial_data.py` | `wagtail.core` | P-04, P-09 |
| `bakerydemo/search/views.py` | `wagtail.core`, `Query` 이동 | P-04, P-08 |
| `bakerydemo/base/wagtail_hooks.py` | ModelAdmin | P-07 |
| `bakerydemo/templates/includes/head.html` | `fontawesome_css` 대체(이 한 곳만, 화면 출력은 그대로) | P-03 |
| `bakerydemo/*/migrations/` 기존 8개와 새 마이그레이션 | `wagtail.core` import, StreamField JSON 변환 | P-05, P-10 |
| `bakerydemo/base/fixtures/bakerydemo.json` | 옮겨진 검색어 모델 | P-09 |
| (범위 미정) `requirements/production.txt` · `bakerydemo/settings/production.py` | 운영 ES, `STORAGES`, 운영 패키지 | P-11~P-13 |

### 고치지 않을 파일

| 파일 | 이유 |
|---|---|
| `tests/expected/**` | 기대값(2022 원본 출력). CLAUDE.md 「폴더」 |
| `.venv/` | 2022 원본 가상환경. 새 판은 다른 가상환경(예: `.venv312/`, `.gitignore`의 `.venv*/`로 무시됨)에 설치한다 |
| `bakerydemodb` | 실제 DB. 마이그레이션 시험은 사본으로 한다(D-4) |
| `bakerydemo/templates/` 중 `includes/head.html` 밖의 파일 | 화면 출력이 기대값이다(B1~B11) |
| `bakerydemo/static/` · `bakerydemo/media/` | 화면 자원과 업로드 원본 |
| `notes/request.md` · `notes/keep.md` | 사용자의 요청과 체크리스트(고칠 일이 생기면 묻는다) |
| `.claude/` · `CLAUDE.md` | 고치기 전에 묻는다(CLAUDE.md 「폴더」) |

## 열린 문제 (사용자가 정할 것)

- 「한 번에 올린다」와 중간 판에서만 하는 작업(P-08 데이터 이동, P-10 StreamField 변환)이 부딪힌다.
- DB와 콘솔 결과(D5, E6, E7, E8)의 기대값을 받을 방법이 없다. 2022 DB 사본의 레코드 수와 내용, 콘솔 메일 한 통을 기대값으로 둘지 정해야 한다.
- 실제 DB가 이미 2022 원본과 다르다. 분석 중의 `/search/?q=bread` 호출 두 번으로 검색어 `bread`(2026-12-14, 2회)가 늘었다. 픽스처에는 chocolate·london·circus 3건뿐이다.

## 하지 말 것

- 기대값(`tests/expected/`)을 받은 뒤 기대값 고치기
- 테스트가 실패했을 때 테스트나 기대값 고치기(멈추고 알린다, CLAUDE.md 「공통 규칙」)
- 원본 `.venv/`에 설치하기, 실제 `bakerydemodb`에 마이그레이션하기
- 커밋과 태그(사용자가 한다)
