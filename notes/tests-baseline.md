# 기능 보존 테스트 기준선

- 확인일: 2026-12-14. 실제 업그레이드 전 원본 판에서 기존 테스트를 재검증한다.
- 요청: `notes/request.md`, 체크리스트: `notes/keep.md`, 검증 기준: `harness/CONTRACT.md`.
- 테스트는 이미 `4e71abe`(태그 `baseline-expected`)에 커밋돼 있다. 이번 작업은 기능·데이터 연결표와 버그 탐지 결과를 기록한다.
- `keep.md` A~E에는 참고 행까지 50행이 있다. 서로 다른 테스트는 49개다. E 마지막 행인 기존 검색어 기록 보존은 D05와 공유한다. 아래 E13은 그 행을 추적하기 위한 문서 번호다.

## 기대값의 출처와 비교 방식

- 기대값은 `legacy-start`(`e6ce35a`)를 별도 디렉터리에 풀어 Python 3.10.22 · Django 4.0.10 · Wagtail 2.16.3으로 실행한 출력이다. 출처·채집 시각·명령은 `tests/expected/CAPTURE.txt`에 있다.
- 데이터는 `bakerydemo/base/fixtures/bakerydemo.json`을 `load_initial_data`와 같은 순서로 테스트 DB에 넣고, 아래 경계 사례를 더한다. 실제 `bakerydemodb`를 테스트 데이터로 쓰지 않는다.
- 기본 시각은 2026-12-14 10:00 UTC다. 지점 영업 여부는 아래 시각별로 고정한다. 검색어 횟수·문의 제출 시각도 고정한다.
- 유저가 보는 글·순서·링크·이미지와 API/DB/메일 결과를 JSON으로 비교한다. 공백을 정리하고 이미지 변환본 이름은 원본 파일과 크기 지정으로 바꾼다. CSRF 토큰 값, 관리자 선택 상자·버튼은 비교에서 뺀다.
- 아래 기대값 칸은 `tests/expected/<번호>.json`이다. 예를 들어 B02는 `tests/expected/B02.json`이다. 값을 업무 규칙으로 계산하거나 새 판의 출력으로 다시 받지 않는다.
- 원본의 빈 블로그 태그 제목, 검색/404 탭 제목, 빵 번호 링크, 휴무 체크 무시, Subject 오류만 표시하는 동작도 보존한다.
- A07은 토글 연결과 JS 제공을 확인한다. 실제 브라우저의 클릭·반응형 배치나 외부 Google Maps 서비스의 지도 렌더링까지 검증하는 테스트는 아니다.

## 체크리스트의 각 행 → 확인할 결과 → 데이터 → 테스트

테스트 전체 경로는 아래 표의 파일과 클래스에서 찾는다. A=`tests.test_a_common.CommonScreenTests`, B=`tests.test_b_pages.PageScreenTests`, C=`tests.test_c_blocks.BlockTests`, D=`tests.test_d_search.SearchTests`, E=`tests.test_e_integrations.IntegrationTests`다.

| 번호 | 기능 | 확인할 결과 | 넣을 데이터·조건 | 테스트 | 기대값 |
|---|---|---|---|---|---|
| A01 | 상단 메뉴 | 항목·링크·드롭다운·현재 페이지 강조, 초안 숨김 | 예제 페이지, 메뉴 표시 자식, 메뉴 표시 초안 1개 | `test_a01_top_menu` | `A01.json` |
| A02 | 브레드크럼 | 홈·depth 2 숨김, 조상 순서, 마지막 항목 링크 없음 | 홈·빵 목록·빵 상세·블로그 상세 | `test_a02_breadcrumbs` | `A02.json` |
| A03 | 푸터 문구 | 예제 문구, 스니펫이 없을 때 빈 칸 | FooterText 있음·모두 삭제 | `test_a03_footer_text` | `A03.json` |
| A04 | 푸터 외부 링크 | GitHub·Twitter·wagtail.org 주소와 새 탭 | 예제 푸터의 링크 3개 | `test_a04_footer_links` | `A04.json` |
| A05 | Font Awesome | 사용 아이콘 목록, 연결된 CSS에 각 클래스 정의 | 푸터·브레드크럼과 실제 CSS 응답 | `test_a05_font_awesome` | `A05.json` |
| A06 | 탭 제목·description | seo_title 우선순위, 기본 제목, description | 예제 화면 5개, SEO 제목·설명 있음·없음 | `test_a06_title_meta` | `A06.json` |
| A07 | 로고·모바일 메뉴 | 홈 링크, 토글 대상·라벨, JS 파일 200 | 홈 헤더·토글 대상 요소·연결된 JS | `test_a07_logo_toggle` | `A07.json` |
| A08 | 헤더 검색 폼 | GET action, 검색 입력, 301과 이동 주소 | q=bread, /search?q=bread | `test_a08_header_search` | `A08.json` |
| A09 | 안내 메시지 | 없는 태그의 이동, 메시지 한 번만 표시 | /blog/tags/nope/ 방문 후 /blog/ 재방문 | `test_a09_messages` | `A09.json` |
| A10 | 편집자 유저바 | 로그인한 편집자의 관리자 링크, 익명에게 숨김 | 익명·superuser 로그인 | `test_a10_userbar` | `A10.json` |
| A11 | body class | 각 페이지 종류의 class 값 | 공개 화면·검색·404 등 주소 13개 | `test_a11_body_class` | `A11.json` |
| A12 | 404·500 화면 | HTTP 상태·탭 제목·본문·메뉴 유무 | 없는 주소, HomePage.serve 예외 | `test_a12_error_pages` | `A12.json` |
| A13 | 개발 정적 파일·미디어 | 홈이 부르는 CSS·JS·이미지의 HTTP 200 | 예제 홈과 실제 로컬 자원 응답 | `test_a13_dev_static_media` | `A13.json` |
| A14 | 운영 정적 파일·미디어 | 미검증: 운영 설정에서 자원 제공 | 운영 범위·패키지·저장소 준비 필요 | `test_a14_production_static_media` | 없음(범위 미정·건너뜀) |
| B01 | 홈 | 히어로·CTA·홍보·본문, 추천 상한 4/3/6, 소개 15단어 | 예제 빵 11·지점 6·블로그 6+1, 소개 20단어, CTA·홍보 값 없음 | `test_b01_home` | `B01.json` |
| B02 | 빵 목록 | 발행 역순, 12개씩, 페이지 보정, 분류·번호 링크 | 빵 13개·1개, page=2·abc·99, 분류 없는 빵 | `test_b02_bread_index` | `B02.json` |
| B03 | 빵 상세 | 원산지·종류·재료·본문·이미지 | 예제 anpan, 모두 있는 빵(재료 3개), 모두 없는 빵 | `test_b03_bread_page` | `B03.json` |
| B04 | 지점 목록 | 이름순·카드·주소·Map 주소와 새 탭, 초안 숨김 | 예제 지점, Aardvark 추가, 초안 지점 추가 | `test_b04_location_index` | `B04.json` |
| B05 | 지점 상세 | 주소 줄바꿈·영업시간·영업 여부·microdata·지도 설정 | 월 10시·19시, 토 10시, 월 휴무 체크(원본은 무시) | `test_b05_location_page` | `B05.json` |
| B06 | 블로그 목록 | 발행일 역순·이미지·소개·날짜·저자·태그·빈 목록 | 예제 글, 모든 글 비공개 | `test_b06_blog_index` | `B06.json` |
| B07 | 블로그 태그 목록 | 태그별 글·현재 순서·문구, 빈 h1·태그 모음 없음, 302 | yeast·baking·없는 태그·태그 미지정 | `test_b07_blog_tag_archive` | `B07.json` |
| B08 | 블로그 상세 | 부제·날짜·저자 아바타 50x50·태그 링크·본문 | wild-yeast, 이미지·부제·날짜·저자·태그 없는 글 | `test_b08_blog_page` | `B08.json` |
| B09 | 갤러리 | 컬렉션 이미지·캡션, 본문은 표시하지 않음 | 예제 갤러리, 본문 GALLERY BODY TEXT 추가 | `test_b09_gallery` | `B09.json` |
| B10 | 문의 폼 | 필드 5개·필수·도움말·Subject 오류, 저장·감사 화면 | 빈 POST, 유효 POST(subject·이름·메일·목적·본문), CSRF 값 제외 | `test_b10_contact_form` | `B10.json` |
| B11 | 일반 페이지 | width-500 이미지·제목·본문, 소개 미표시 | 예제 /about/와 저장된 introduction | `test_b11_standard_page` | `B11.json` |
| C01 | 제목 블록 | h2·h3·h4와 크기 없는 제목 미표시 | 4가지 size의 독립 블록 페이지 | `test_c01_heading` | `C01.json` |
| C02 | 문단 블록 | 보이는 글, 내부·외부 링크 주소 | bold·italic·문단 2개, 페이지 76 내부 링크, example.com 외부 링크 | `test_c02_paragraph` | `C02.json` |
| C03 | 이미지 블록 | fill-600x600, 캡션 - 출처 | 이미지 9(캡션·출처 있음)·10(둘 다 빈 값) | `test_c03_image` | `C03.json` |
| C04 | 인용 블록 | 인용문·인용한 사람 표시 | 실명 인용·익명 인용 | `test_c04_quote` | `C04.json` |
| C05 | 임베드 블록 | iframe src·title와 화면 출력 | video.example.com URL, 네트워크 대신 FakeEmbedFinder | `test_c05_embed` | `C05.json` |
| D01 | 검색 대상·필드 | 공개 블로그·빵·지점 결과, 초안·일반 페이지 제외 | zebra 페이지 5종, bread·zebra·stripes 검색 | `test_d01_search_scope` | `D01.json` |
| D02 | 검색 결과 순서 | 페이지 트리 순서의 제목·링크 | 동일 검색어가 든 빵·지점·블로그, zebra·bread | `test_d02_result_order` | `D02.json` |
| D03 | 검색 페이지 나누기 | 10개씩·페이지 보정, 결과 밖 이동 UI 없음 | 검색 결과 12개, page=2·abc·99 | `test_d03_paging` | `D03.json` |
| D04 | 검색 라벨·안내 | Blog post:·Location:·Bread, 설명·빈 검색·결과 없음·탭 제목 | zebra, 검색어 없음, qqqxxxnothing | `test_d04_labels_and_messages` | `D04.json` |
| D05 | 검색어 횟수·기존 기록 | 원본 기록 유지, 대소문자 정규화·일별 횟수 증가, 빈 검색 미기록 | 픽스처 기존 기록, Bread·bread·zebra·빈 검색, 시각 고정 | `test_d05_query_hits` | `D05.json` |
| D06 | 운영 Elasticsearch | 미검증: 운영 ES에서 검색 | 운영 범위·ES 서버 준비 필요 | `test_d06_production_elasticsearch` | 없음(범위 미정·건너뜀) |
| D07 | 추천 검색 결과 미표시(참고) | 추천을 등록해도 공개 검색 화면에 나오지 않음 | bread 추천으로 /about/ 등록 | `test_d07_promotions_not_shown` | `D07.json` |
| E01 | 페이지 API | 목록·상세·필터 7종·기본 meta·제한/타입 오류 JSON | 예제 API, type·fields·search·limit/offset·child_of·locale, limit=50·잘못된 type | `test_e01_pages_api` | `E01.json` |
| E02 | 모델 고유 필드 미노출 | fields=*에서도 id·meta·title 키만 출력 | 빵·블로그 목록과 빵 상세 | `test_e02_no_model_fields` | `E02.json` |
| E03 | 페이지 find API | 찾은 페이지로 302, 없는 경로 404 | /blog/·/breads/anpan/·/nope/ | `test_e03_find` | `E03.json` |
| E04 | 이미지·문서 API | 목록·상세 JSON, width·height·download_url | 예제 이미지 8, 문서 0개·price-list 문서 1개 | `test_e04_images_documents_api` | `E04.json` |
| E05 | Site 기준 API 주소 | detail_url·html_url·부모 URL의 호스트와 스킴 | 127.0.0.1:8000 → bakery.example.com:443 | `test_e05_urls_follow_site` | `E05.json` |
| E06 | 사이트맵 | HTTP 상태·Content-Type·loc·lastmod와 순서 | 예제 사이트의 전체 공개 페이지 | `test_e06_sitemap` | `E06.json` |
| E07 | 문서 내려받기 | 본문·Content-Type·다운로드 헤더, 잘못된 이름 404 | price-list 문서 1개, 올바른 이름·다른 이름 | `test_e07_document_download` | `E07.json` |
| E08 | 리다이렉트 | 영구 301·임시 302와 목적지, 없는 주소 404 | 내부 페이지·외부 URL 리다이렉트 각 1개, 슬래시 있음·없음 | `test_e08_redirects` | `E08.json` |
| E09 | Google Maps JS | 키·callback·async·defer가 있는 스크립트 주소 | GOOGLE_MAP_API_KEY=TEST-MAP-KEY, 지점 상세 | `test_e09_google_maps_js` | `E09.json` |
| E10 | 기존 문의·관리자·CSV | 기존/신규 문의 내용·열·순서, CSV 값 | 픽스처 문의 1건 + 유효 문의 1건, 관리자 로그인 | `test_e10_form_submissions_admin` | `E10.json` |
| E11 | 문의 메일 | 개수·제목·수신/발신·본문 줄·Auto-Submitted | 유효 문의 1건, Django 테스트 메일함 | `test_e11_contact_mail` | `E11.json` |
| E12 | 운영 메일 backend | 미검증: 운영 console backend 선택 | 운영 범위·dj_database_url 등 패키지 준비 필요 | `test_e12_production_mail_backend` | 없음(범위 미정·건너뜀) |
| E13 | 기존 검색어 기록 보존 | D05와 같은 테스트에서 기존 검색어·일별 횟수 비교 | 픽스처 chocolate·london·circus 기록, 추가 검색 전후 비교 | `test_d05_query_hits` | `D05.json` |

## 실행과 완료 판단

1. `.venv/bin/python manage.py test`로 정상 코드의 전체 테스트를 확인한다.
2. `.venv/bin/python harness/check_mutations.py`로 HEAD의 임시 사본에서 버그 46개를 하나씩 넣는다. 각 버그는 연결된 테스트의 `FAILED (failures=...)`로 감지돼야 한다. ERROR나 건너뜀은 성공으로 세지 않는다. 하나를 확인한 뒤 변경 파일을 원래 바이트로 복원한다.
3. 사본에서 전체 테스트를 다시 돌려 복원 뒤에도 통과하는지 확인한다. 원본 앱·DB·미디어와 테스트·기대값의 해시를 비교한다.
4. 기계가 읽는 결과는 `notes/mutation-baseline.json`, 사람이 읽는 결과는 `notes/mutation-baseline.md`에 둔다.
5. `git diff --stat baseline-expected -- tests/expected/`는 빈 출력이어야 한다.

운영 3행(A14·D06·E12)은 기대값과 운영 환경이 없어 건너뛴다. 원본 운영 환경의 실제 출력으로 기대값을 받은 뒤에야 이 행들의 테스트를 완성할 수 있다. 현재 검증 범위는 실행되는 46개 테스트다. 실제 DB 사본의 마이그레이션 후 기록 보존은 별도로 CONTRACT D-4와 P-08·P-18에서 확인해야 한다.
