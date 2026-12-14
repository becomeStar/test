# bakerydemo 업그레이드 검증 기준 — 목표, 유지할 기능, 완료 기준, 변경 범위

- 검증 기준 = 올리기 전후에 바뀌면 안 되는 기능(회귀 테스트)과, 「됐다」고 볼 조건과, 고쳐도 되는 파일의 목록이다.
- 요청: `notes/request.md` · 지킬 기능 체크리스트: `notes/keep.md` · 문제 기록: `notes/problems.md` · 일하는 규칙: `CLAUDE.md`
- 테스트가 「맞다」고 볼 값은 **2022년 원본(커밋 `e6ce35a`)이 실제로 낸 출력**이다. 출력은 `tests/expected/`에 있다. 업무 규칙으로 계산한 값이나, 올리는 도중의 화면 값을 정답으로 쓰지 않는다.
- 표의 번호(A01 · B07 …)는 `notes/keep.md`의 절과 행에서 왔다. E13(기존 검색어 기록 보존)은 D05와 같은 테스트를 쓴다. 체크리스트 50행을 서로 다른 테스트 49개와 잇는다.

| 이 문서의 절 | 작성 상태 | 작성·확인 근거 |
|---|---|---|
| 목표 · 완료 기준 · 변경 범위 | 올리기 전(지금) | Claude가 쓰고 사용자가 확인 |
| 유지할 기능 표의 「기대값」 칸 | 원본 출력 채집 완료 | `baseline-expected`의 JSON 46개와 `CAPTURE.txt` |
| 유지할 기능 표의 「테스트」 칸 | 기존 테스트 연결 완료 | 기능·데이터 상세는 `notes/tests-baseline.md` |

## 목표

- Wagtail 2.16.3 · Django 4.0.10 · Python 3.10.22 → **Wagtail 8.1.0 · Django 6.0.x 또는 6.1.x · Python 3.12.x**
  - Wagtail은 키트 상한이 8.1.0이다. `setup/kit.json`의 exclude_newer가 2026-12-05라서 8.1.1은 쓸 수 없다.
- 유저가 쓰는 기능은 그대로 둔다(`notes/request.md`).
- 목표 판으로 한 번에 올린다(`CLAUDE.md` 「공통 규칙」).
  - 공식 중간 판 절차를 대체하는 직접 이전 마이그레이션을 추가했다. 현재 SQLite DB 사본과 빈 DB에서 검증했다(`notes/upgrade-result.md`).

## 이번 업그레이드의 승인 범위 (2026-12-14)

- 사용자가 계획을 승인했다. 키트 Python 3.12.16으로 `.venv312`를 만들고, `requirements/base.txt`를 목표 판으로 변경한다.
- 이번 작업에서는 기능 테스트가 실패하면 앱 코드와 호환 템플릿을 고치고 재실행한다. `tests/` 전체와 기대값은 변경하지 않는다. 커밋·태그는 사용자가 한다.
- 관리 명령에는 `--settings=bakerydemo.settings.upgrade`를 사용한다. DB·미디어·정적 파일 수집 경로는 `data/upgrade/` 아래다. 원본 `.venv`·`bakerydemodb`·미디어와 `legacy-start`는 보존한다.
- `bakerydemo/static/wagtailfontawesome/`에 원본 패키지와 동일한 CSS·폰트를 추가하는 것은 정적 자원 변경 금지의 제한적 예외다. 기존 테마 CSS·JS·업로드 원본은 변경하지 않는다.
- 과거 StreamField의 TEXT 상태는 `base/migration_fields.py`로 보존하고, 새 마이그레이션에서 JSON으로 변경한다. 검색 기록은 옛 테이블 삭제 전에 복사하고, 기존 추천의 FK를 전환한 뒤 삭제하도록 의존성을 지정한다.
- 운영 배포와 운영 테스트 3행은 기존대로 범위 미정이다. Docker의 Python 표기는 갱신하지만 운영 이미지 빌드·ES·S3/GCS 전환의 완료를 뜻하지 않는다.

## 유지할 기능 (회귀 테스트: 올리기 전후 모두 통과)

- 기대값 경로는 `tests/expected/` 아래다. 원본 출력의 출처는 `CAPTURE.txt`, 기능별 확인 결과와 입력 데이터는 `notes/tests-baseline.md`에 기록한다.
- 테스트 파일은 A=`tests/test_a_common.py`, B=`tests/test_b_pages.py`, C=`tests/test_c_blocks.py`, D=`tests/test_d_search.py`, E=`tests/test_e_integrations.py`다. E13은 D 파일의 D05를 공유한다.
- 시각은 2026-12-14 10:00 UTC(영업 여부는 시나리오별 시각)로 고정한다. 이미지 주소는 원본 파일과 크기 지정으로 정규화한다.

| 번호 | 유지할 기능 | 기대값 (`tests/expected/`) | 비교에서 뺄 것 | 테스트 |
|---|---|---|---|---|
| A01 | 상단 메뉴 | `A01.json` | 공백·변환본 파일 이름(해당 시) | `test_a01_top_menu` |
| A02 | 브레드크럼 | `A02.json` | 공백·변환본 파일 이름(해당 시) | `test_a02_breadcrumbs` |
| A03 | 푸터 문구 | `A03.json` | 공백·변환본 파일 이름(해당 시) | `test_a03_footer_text` |
| A04 | 푸터 외부 링크 | `A04.json` | 공백·변환본 파일 이름(해당 시) | `test_a04_footer_links` |
| A05 | Font Awesome | `A05.json` | 공백·변환본 파일 이름(해당 시) | `test_a05_font_awesome` |
| A06 | 탭 제목·description | `A06.json` | 공백·변환본 파일 이름(해당 시) | `test_a06_title_meta` |
| A07 | 로고·모바일 메뉴 | `A07.json` | 공백·변환본 파일 이름(해당 시) | `test_a07_logo_toggle` |
| A08 | 헤더 검색 폼 | `A08.json` | 공백·변환본 파일 이름(해당 시) | `test_a08_header_search` |
| A09 | 안내 메시지 | `A09.json` | 공백·변환본 파일 이름(해당 시) | `test_a09_messages` |
| A10 | 편집자 유저바 | `A10.json` | 공백·변환본 파일 이름(해당 시) | `test_a10_userbar` |
| A11 | body class | `A11.json` | 공백·변환본 파일 이름(해당 시) | `test_a11_body_class` |
| A12 | 404·500 화면 | `A12.json` | 공백·변환본 파일 이름(해당 시) | `test_a12_error_pages` |
| A13 | 개발 정적 파일·미디어 | `A13.json` | 공백·변환본 파일 이름(해당 시) | `test_a13_dev_static_media` |
| A14 | 운영 정적 파일·미디어 | 없음(범위 미정·건너뜀) | — | `test_a14_production_static_media` |
| B01 | 홈 | `B01.json` | 공백·변환본 파일 이름(해당 시) | `test_b01_home` |
| B02 | 빵 목록 | `B02.json` | 공백·변환본 파일 이름(해당 시) | `test_b02_bread_index` |
| B03 | 빵 상세 | `B03.json` | 공백·변환본 파일 이름(해당 시) | `test_b03_bread_page` |
| B04 | 지점 목록 | `B04.json` | 공백·변환본 파일 이름(해당 시) | `test_b04_location_index` |
| B05 | 지점 상세 | `B05.json` | 공백·변환본 파일 이름(해당 시) | `test_b05_location_page` |
| B06 | 블로그 목록 | `B06.json` | 공백·변환본 파일 이름(해당 시) | `test_b06_blog_index` |
| B07 | 블로그 태그 목록 | `B07.json` | 공백·변환본 파일 이름(해당 시) | `test_b07_blog_tag_archive` |
| B08 | 블로그 상세 | `B08.json` | 공백·변환본 파일 이름(해당 시) | `test_b08_blog_page` |
| B09 | 갤러리 | `B09.json` | 공백·변환본 파일 이름(해당 시) | `test_b09_gallery` |
| B10 | 문의 폼 | `B10.json` | CSRF 토큰 값 | `test_b10_contact_form` |
| B11 | 일반 페이지 | `B11.json` | 공백·변환본 파일 이름(해당 시) | `test_b11_standard_page` |
| C01 | 제목 블록 | `C01.json` | 공백·변환본 파일 이름(해당 시) | `test_c01_heading` |
| C02 | 문단 블록 | `C02.json` | 공백·변환본 파일 이름(해당 시) | `test_c02_paragraph` |
| C03 | 이미지 블록 | `C03.json` | 공백·변환본 파일 이름(해당 시) | `test_c03_image` |
| C04 | 인용 블록 | `C04.json` | 공백·변환본 파일 이름(해당 시) | `test_c04_quote` |
| C05 | 임베드 블록 | `C05.json` | 공백·변환본 파일 이름(해당 시) | `test_c05_embed` |
| D01 | 검색 대상·필드 | `D01.json` | — | `test_d01_search_scope` |
| D02 | 검색 결과 순서 | `D02.json` | — | `test_d02_result_order` |
| D03 | 검색 페이지 나누기 | `D03.json` | — | `test_d03_paging` |
| D04 | 검색 라벨·안내 | `D04.json` | — | `test_d04_labels_and_messages` |
| D05 | 검색어 횟수·기존 기록 | `D05.json` | — | `test_d05_query_hits` |
| D06 | 운영 Elasticsearch | 없음(범위 미정·건너뜀) | — | `test_d06_production_elasticsearch` |
| D07 | 추천 검색 결과 미표시(참고) | `D07.json` | — | `test_d07_promotions_not_shown` |
| E01 | 페이지 API | `E01.json` | — | `test_e01_pages_api` |
| E02 | 모델 고유 필드 미노출 | `E02.json` | — | `test_e02_no_model_fields` |
| E03 | 페이지 find API | `E03.json` | — | `test_e03_find` |
| E04 | 이미지·문서 API | `E04.json` | — | `test_e04_images_documents_api` |
| E05 | Site 기준 API 주소 | `E05.json` | — | `test_e05_urls_follow_site` |
| E06 | 사이트맵 | `E06.json` | — | `test_e06_sitemap` |
| E07 | 문서 내려받기 | `E07.json` | — | `test_e07_document_download` |
| E08 | 리다이렉트 | `E08.json` | — | `test_e08_redirects` |
| E09 | Google Maps JS | `E09.json` | — | `test_e09_google_maps_js` |
| E10 | 기존 문의·관리자·CSV | `E10.json` | 선택 상자·버튼 | `test_e10_form_submissions_admin` |
| E11 | 문의 메일 | `E11.json` | — | `test_e11_contact_mail` |
| E12 | 운영 메일 backend | 없음(범위 미정·건너뜀) | — | `test_e12_production_mail_backend` |
| E13 | 기존 검색어 기록 보존 | `D05.json` | — | `test_d05_query_hits` |

- 운영 3행(A14·D06·E12)은 범위·환경·원본 기대값이 준비되지 않아 건너뛴다. 이 행들은 검증 완료로 세지 않는다. 범위가 확정되면 원본 운영 출력으로 기대값과 테스트를 추가한다.
- 현재 기준선의 정상 결과는 `Ran 49 tests` · `OK (skipped=3)`이며 실행되는 테스트는 46개다.

## 완료 기준 — 아래가 모두 참이면 「됐다」

| 번호 | 조건 | 확인 명령 또는 방법 | 기대 출력 |
|---|---|---|---|
| D-1 | 목표 판으로 설치됐다 | 키트로 새 가상환경의 `pip list`와 `pip check` | Python 3.12.x, django 6.0.x 또는 6.1.x, wagtail 8.1.0, `All installed packages are compatible` |
| D-2 | Django 점검을 통과한다 | `manage.py check` | `System check identified no issues` |
| D-3 | 모델과 마이그레이션이 맞다 | `manage.py makemigrations --check --dry-run` | `No changes detected` |
| D-4 | 2022 DB의 **사본**에서 마이그레이션이 끝까지 돈다 | 사본을 가리키는 설정으로 `manage.py migrate` | 오류 없음. `showmigrations`가 모두 `[X]` |
| D-5 | 유지할 기능 테스트가 **모두 있고** 모두 통과한다 | `manage.py test` | `Ran N tests` · `OK`. **N은 「유지할 기능」 표에 연결된 서로 다른 테스트 수(현재 49) 이상**이고, `Ran 0 tests`는 「됐다」가 아니다. 운영 3행의 건너뜀은 해당 범위의 완료가 아니다 |
| D-6 | 유지할 기능의 출력이 기대값과 같다 | D-5의 테스트가 `tests/expected/`와 견준다 | 「비교에서 뺄 것」 말고는 같음 |
| D-7 | 기대값을 받은 뒤로 기대값이 그대로다 | `git diff --stat baseline-expected -- tests/expected/`(태그 `baseline-expected` = 커밋 `4e71abe`) | 빈 출력 |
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
| `bakerydemo/templates/includes/head.html` | `fontawesome_css` 대체, 기존 CSS·폰트 유지 | P-03 |
| `bakerydemo/templates/wagtailadmin/base.html` · `userbar/base.html`, `base/templatetags/bakery_admin.py` | 편집자 링크의 JS 없는 fallback과 문의 데이터 표를 먼저 배치 | A10, E10 |
| `bakerydemo/search/backends.py` · `search/sqlite.py`, `api.py` | 원본 검색의 ID 처리·순서, find 주소 보존 | D01~D07, E01, E03 |
| `bakerydemo/base/migration_fields.py` · `settings/upgrade.py` | 과거 TEXT 필드 상태 보존과 사본 전용 설정 | P-05, P-10, D-4 |
| `bakerydemo/static/wagtailfontawesome/` | 원본 패키지의 동일 CSS·폰트를 별도 의존성 없이 제공 | P-03 |
| `bakerydemo/*/migrations/` 기존 8개와 새 마이그레이션 | `wagtail.core` import, StreamField JSON 변환 | P-05, P-10 |
| `bakerydemo/base/fixtures/bakerydemo.json` | 옮겨진 검색어 모델 | P-09 |
| (범위 미정) `requirements/production.txt` · `bakerydemo/settings/production.py` | 운영 ES, `STORAGES`, 운영 패키지 | P-11~P-13 |

### 고치지 않을 파일

| 파일 | 이유 |
|---|---|
| `tests/expected/**` | 기대값(2022 원본 출력). CLAUDE.md 「폴더」 |
| `.venv/` | 2022 원본 가상환경. 새 판은 다른 가상환경(예: `.venv312/`, `.gitignore`의 `.venv*/`로 무시됨)에 설치한다 |
| `bakerydemodb` | 실제 DB. 마이그레이션 시험은 사본으로 한다(D-4) |
| 기존 공개 템플릿 중 `includes/head.html` 밖의 파일 | 화면 출력이 기대값이다(B1~B11). 새 관리자 호환 템플릿은 위 승인 범위에 포함 |
| 기존 `bakerydemo/static/` · `bakerydemo/media/` 파일 | 화면 자원과 업로드 원본. 새 `static/wagtailfontawesome/`만 승인된 예외 |
| `notes/request.md` · `notes/keep.md` | 사용자의 요청과 체크리스트(고칠 일이 생기면 묻는다) |
| `.claude/` · `CLAUDE.md` | 고치기 전에 묻는다(CLAUDE.md 「폴더」) |

## 열린 문제 (사용자가 정할 것)

- P-08·P-10의 직접 이전 경로는 현재 SQLite 사본에서 검증했다. 실제 DB에 적용하는 일은 이번 범위에 포함하지 않는다.
- 운영 3행(A14·D06·E12)을 범위에 넣을지 정해야 한다. 포함하면 운영 환경과 원본 운영 출력 기대값이 필요하다. 개발 환경의 DB·메일 결과는 D05·E10·E11의 원본 기대값으로 비교한다. 실제 DB 사본의 기록 이전 검증(D-4, P-08·P-18)은 별도로 남는다.
- 실제 DB가 이미 2022 원본과 다르다. 분석 중의 `/search/?q=bread` 호출 두 번으로 검색어 `bread`(2026-12-14, 2회)가 늘었다. 픽스처에는 chocolate·london·circus 3건뿐이다.

## 하지 말 것

- 기대값(`tests/expected/`)을 받은 뒤 기대값 고치기
- 테스트가 실패했을 때 테스트나 기대값 고치기(멈추고 알린다, CLAUDE.md 「공통 규칙」)
- 원본 `.venv/`에 설치하기, 실제 `bakerydemodb`에 마이그레이션하기
- 커밋과 태그(사용자가 한다)
