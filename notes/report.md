# 완료 조건 전후 비교 보고

확인 시각: 2026-12-14T23:58:30+09:00. 확인 대상: `HEAD=da10bb282ce8bcac4d7208764c63f84b8fb62278` (`upgrade-verified`). 요청에 따라 앱·설정·테스트·기대값·실제 DB는 고치지 않았고, 저장소에는 이 `notes/report.md`만 작성했다.

**목표 판, 고정한 기능 테스트의 통과·개수, 확인한 데이터와 커밋은 확인했다. 전체가 원본과 같다고 확정하지는 않는다.** 새로 생성되는 JPEG 38개의 화소 차이, 편집자 유저바·스니펫 UI 변경, 옛 관리자 주소 5개의 404를 발견했다. 운영 3개 항목과 실제 브라우저 조작·배치·관리자 저장은 미확인이다. 차이를 수용한다는 판단은 하지 않았다.

| 확인할 것 | 원본 | 현재 | 판정과 실행 근거 |
| --- | --- | --- | --- |
| 판 | Python 3.10.22 / Django 4.0.10 / Wagtail 2.16.3 | Python 3.12.16 / Django 6.0.11 / Wagtail 8.1.0 | 목표 도달. V1·V2 실측, V3 의존성 점검 통과 |
| 기능 중심 테스트 | 49개 발견 / 46 통과 / 3 건너뜀 | 49개 발견 / 46 통과 / 3 건너뜀 | T1·T2 모두 OK. I1: 삭제 0, 새 건너뜀 0, 테스트·기대값 변경 0 |
| 화면·외부 결과 | keep.md §1의 50행, 원본 JSON 46개 | 50행 전부 아래에 대응. 공개 30·추가 10·API 6 응답 요약 동일 | S1·S2와 T1·T2. 이미지·관리자 변경 및 미확인 부분은 별도 표시 |
| 데이터 | 실제 이전 DB 백업: 페이지 31 / 이미지 37 | 실제 DB: 페이지 31 / 이미지 37 | D1: 주요 34항목 동일. 파일 86개·권한도 보존. 저장 형식은 변경 |
| 커밋 | legacy-start=e6ce35a, 기준선=b1ab6a1 | da10bb2, 주석 태그 upgrade-verified | G1: 태그가 HEAD를 가리킴. 이 보고서는 아직 커밋하지 않음 |

## 비교 기준과 판단 기록

- 요청: `notes/request.md`. 화면 행은 `notes/keep.md` **§1 A~E의 50행**을 순서대로 A01~E13으로 대응했다. §2의 기술 위험은 판·점검·데이터·관리자 보조 확인에 연결했다.
- 원본 출력: `tests/expected/*.json` 46개와 `CAPTURE.txt`. 채집 기록은 `2026-12-14T08:59:20Z`, 소스 `legacy-start=e6ce35a`, Python 3.10.22 / Django 4.0.10 / Wagtail 2.16.3, 예제 데이터·고정 시각 `2026-12-14 10:00 UTC`다. `cat tests/expected/CAPTURE.txt`로 재확인했다.
- 원본 재실행은 테스트가 들어 있는 `baseline-verified`를 임시 디렉터리에 `git archive`로 풀어 수행했다. `git diff --exit-code legacy-start baseline-verified -- bakerydemo requirements runtime.txt Dockerfile`은 **출력 없음, 종료 0**이므로 앱은 원본과 같다.
- **`notes/decisions.md`는 없다.** `test -f notes/decisions.md`에 해당하는 파일 존재 확인 결과 없음. 따라서 발견한 화면·품질 변경이나 운영 미검증을 사용자가 수용했다고 간주하지 않았다. 기존 대화의 실제 DB 적용·커밋 승인은 수행 범위의 승인으로만 구분했다.
- 데이터의 원본은 픽스처가 아니라 `data/backups/20261214-200446/bakerydemodb`다. 픽스처 검색어는 3개지만 실제 DB에는 업그레이드 전부터 `bread`가 더해진 4개가 있었다. 둘을 섞어 감소·증가를 판단하지 않았다.
- 실제 DB의 데이터 직접 비교는 `mode=ro`, `PRAGMA query_only=ON` 연결로 수행했다. Django의 `check`·마이그레이션 계획 확인은 일반 DB 연결을 사용했으며, 실제 DB 파일의 전후 SHA-256이 동일함을 별도로 확인했다. HTTP 요청·로그인·검색 횟수·이미지 생성은 **임시 DB·미디어 사본**에만 수행했다. 이번 확인에서는 실제 DB의 migrate·update_index·복원·서버 시작을 하지 않았다.

## 1. 판

| 항목 | 원본 .venv | 현재 .venv312 | 실행 명령·출력 | 유저 결과 영향 |
| --- | --- | --- | --- | --- |
| Python | 3.10.22 | 3.12.16 | V1 / V2 → 3.10.22 / 3.12.16 | 판 변경. 유저 결과는 기능·화면에서 따로 비교 |
| SQLite | 3.53.1 | 3.54.1 | V1 / V2 → 3.53.1 / 3.54.1 | 판 변경. 유저 결과는 기능·화면에서 따로 비교 |
| Django | 4.0.10 | 6.0.11 | V1 / V2 → 4.0.10 / 6.0.11 | 판 변경. 유저 결과는 기능·화면에서 따로 비교 |
| wagtail | 2.16.3 | 8.1 (=8.1.0) | V1 / V2 → 2.16.3 / 8.1 (=8.1.0) | 변경. 새 JPEG 및 관리자 UI 차이는 §3에서 확인 |
| django-debug-toolbar | 3.8.1 | 8.0.0 | V1 / V2 → 3.8.1 / 8.0.0 | 판 변경. 유저 결과는 기능·화면에서 따로 비교 |
| Pillow | 9.5.0 | 13.0.0 | V1 / V2 → 9.5.0 / 13.0.0 | 변경. 새 JPEG 차이는 §3에서 확인 |
| Willow | 1.4.1 | 1.12.0 | V1 / V2 → 1.4.1 / 1.12.0 | 변경. 새 JPEG 차이는 §3에서 확인 |
| django-modelcluster | 5.3 | 6.5.1 | V1 / V2 → 5.3 / 6.5.1 | 판 변경. 유저 결과는 기능·화면에서 따로 비교 |
| django-taggit | 2.1.0 | 6.1.0 | V1 / V2 → 2.1.0 / 6.1.0 | 판 변경. 유저 결과는 기능·화면에서 따로 비교 |
| djangorestframework | 3.15.1 | 3.18.3 | V1 / V2 → 3.15.1 / 3.18.3 | 판 변경. 유저 결과는 기능·화면에서 따로 비교 |
| modelsearch | 설치 없음 | 1.3.2 | V1 / V2 → 설치 없음 / 1.3.2 | 판 변경. 유저 결과는 기능·화면에서 따로 비교 |
| wagtailfontawesome | 1.1.4 | 설치 없음 | V1 / V2 → 1.1.4 / 설치 없음 | 패키지 제거, 원본 CSS·폰트 10개 바이트 동일(S3); 공개 URL·클래스 정의 유지 |

| 점검 | 원본 또는 기준 | 현재 출력 | 근거 |
| --- | --- | --- | --- |
| 런타임 표기 | runtime.txt=python-3.10.2; Dockerfile=python:3.9 | runtime.txt=python-3.12.16; Dockerfile=python:3.12-slim | `git show legacy-start:runtime.txt`, `git show legacy-start:Dockerfile`, `cat runtime.txt`, `cat Dockerfile`; 실제 Docker 빌드는 미실행(M7) |
| 의존성 일치 | 기존 환경은 변경하지 않음 | Checked 41 packages; All installed packages are compatible | V3: 키트 pip check --python .venv312/bin/python |
| Django check | T1: System check identified no issues (0 silenced). | System check identified no issues (0 silenced). | C1: manage.py check |
| 모델·마이그레이션 | 이전 DB 이력 185행 | No changes detected; 현재 그래프 214개 적용·미적용 0 | C2: makemigrations --check --dry-run; C3: showmigrations --plan |
| 운영 설정 import | ModuleNotFoundError: No module named dj_database_url | 같은 ModuleNotFoundError, 종료 1 | V4: 두 환경에서 from bakerydemo.settings import production. 운영 3행을 통과로 세지 않음 |

설치 메타데이터의 `wagtail 8.1`은 요구한 `8.1.0`과 같은 버전 표기다. `.env`가 없다는 django-dotenv 경고는 C1·C2에서 나왔으나 점검은 종료 0이었다. 운영 의존성 설치나 Docker 이미지 빌드까지 완료한 것으로 해석하지 않는다.

## 2. 기능 중심 테스트 — 개수·건너뜀·원본 고정 여부

| 항목 | 원본 재실행 T1 | 현재 재실행 T2 | 명령·출력 근거 |
| --- | --- | --- | --- |
| 발견된 테스트 | 49 | 49 | T1/T2 → Ran 49 tests |
| 실행·통과 | 46 | 46 | T1/T2 → OK (skipped=3); 실패·오류 0 |
| 건너뜀 | 3 | 3 | 아래 3개와 이유까지 동일 |
| 전체 테스트 ID 집합 | 49개 | 49개, 삭제 0 / 추가 0 | I1: AST 목록과 verbose 실행 목록 교집합·차집합 비교 |
| 건너뜀 정의·이유 | A14 / D06 / E12 | 동일, 새 건너뜀 0 | I1: skip 데코레이터·실제 skipped 출력 동일 |
| 기대값 JSON | 46개 | 46개, 바이트 변경 0 | I1: git diff --exit-code baseline-expected -- tests/expected/ → 빈 출력 / 0 |
| 테스트 코드·데이터 범위 | baseline-expected에 고정 | 코드·기대값·시나리오 변경 0 | I1: git diff --exit-code baseline-expected -- tests/ → 빈 출력 / 0 |
| 실행 시간 | 26.328초 | 24.709초 | 같은 확인에서 병행 실행한 시간. 성능 개선의 근거로 쓰지 않음 |

| 행 | 테스트 | 실제 출력의 건너뜀 이유 | 판정 | 직접 확인 |
| --- | --- | --- | --- | --- |
| A14 | test_a14_production_static_media | skipped '운영 정적 · 이미지 저장소: 운영 범위가 미정이고(notes/request.md) 운영 패키지가 설치돼 있지 않다' | 원본·현재 동일; 기대값 없음; 미검증 | M6 |
| D06 | test_d06_production_elasticsearch | skipped '운영 Elasticsearch 검색: ES 서버가 필요하고 운영 범위가 미정이다(notes/request.md)' | 원본·현재 동일; 기대값 없음; 미검증 | M6 |
| E12 | test_e12_production_mail_backend | skipped '운영 메일 backend(console): settings/production.py가 설치되지 않은 dj_database_url을 불러오고, 운영 범위가 미정이다(notes/request.md)' | 원본·현재 동일; 기대값 없음; 미검증 | M6 |

50행 중 E13은 D05와 같은 테스트를 공유하므로 서로 다른 테스트는 49개다. 3개 건너뜀을 제외한 **47행에 46개 실행 테스트가 연결**된다. 이것을 “50개 전부 검증”으로 세지 않는다. 기존 버그 삽입 기록 `notes/mutation-baseline.md`도 읽었으나, 이번에는 코드에 버그를 넣거나 해당 실행기를 재실행하지 않았다.

## 3. 화면과 결과 — keep.md의 50행 전부

아래의 “동일”은 원본 JSON 전체와 자동 비교한 **글·순서·링크·alt/크기 지정·상태·API·DB/메일 값**의 동일함이다. `tests/support.py`의 정규화는 공백·이미지 변환본 파일명/해시를 흡수하고, CSRF 토큰 값·관리자 선택 상자/버튼을 비교에서 뺀다. 이미지 화소, CSS 배치, JavaScript 실제 클릭, 외부 서비스 화면을 보장하지 않는다. M1~M7은 뒤의 직접 확인 절차다.

명령 T1/T2의 전체 호출은 부록에 있다. 각 행의 테스트 이름은 실제 verbose 출력에서 읽었으며 `ok / ok`는 원본 / 현재 결과다. E13만 D05 출력을 재사용한다. 원본 칸의 JSON 파일은 `tests/expected/` 기준이다.

### A. 공통 화면 요소

| 행·기능 | 원본에서 확인한 결과 | 현재 결과 | 유저 결과 차이·미확인 | 실행 명령·출력 |
| --- | --- | --- | --- | --- |
| A01 · keep.md:25 상단 메뉴 | 메뉴 Breads·Locations·Blog·Gallery·Contact Us·About, 현재 강조·Anpan 드롭다운·초안 숨김 (A01.json) | 동일 | 차이 발견 안 됨(HTML); 드롭다운 클릭·배치 M1 | T1/T2 → test_a01_top_menu: ok / ok |
| A02 · keep.md:26 브레드크럼 | /는 빈 목록; /breads/는 Home→Breads, 마지막 href=null; 상세는 조상 순서 (A02.json) | 동일 | 차이 발견 안 됨. “홈 바로 아래 숨김”이라는 문구는 원본 /breads/ 실측과 다름(아래 문서 차이) | T1/T2 → test_a02_breadcrumbs: ok / ok |
| A03 · keep.md:27 푸터 문구 | Copyright The Wagtail Bakery, 2019…; FooterText 없으면 빈 글 (A03.json) | 동일 | 공개 결과 차이 발견 안 됨; 관리자 경로는 Δ3 | T1/T2 → test_a03_footer_text: ok / ok |
| A04 · keep.md:28 푸터 외부 링크 | GitHub / Twitter / wagtail.org; GitHub target=null, 뒤 2개 _blank (A04.json) | 동일 | 차이 발견 안 됨. 외부 사이트 자체 동작은 미확인(M5) | T1/T2 → test_a04_footer_links: ok / ok |
| A05 · keep.md:29 Font Awesome | 아이콘 클래스 10개, CSS 정의 모두 true (A05.json) | 동일; CSS·폰트 10개도 바이트 동일 | 공개 아이콘 정의·파일 차이 없음; 육안 M1 | T1/T2 → test_a05_font_awesome: ok / ok |
| A06 · keep.md:30 탭 제목·description | SEO 값 우선; /about/ 제목 Wagtail demo bakery About; 검색 탭 제목은 원본대로 기본 제목 (A06.json) | 동일 | 차이 발견 안 됨 | T1/T2 → test_a06_title_meta: ok / ok |
| A07 · keep.md:31 로고·모바일 토글 | 로고 href=/; Mobile menu → #main-navigation; jQuery·Bootstrap HTTP 200 (A07.json) | 동일 | HTML 연결만 확인. 실제 열기·닫기 미확인(M1) | T1/T2 → test_a07_logo_toggle: ok / ok |
| A08 · keep.md:32 헤더 검색 폼 | GET /search?q=bread → 301 /search/?q=bread (A08.json) | 동일 | 차이 발견 안 됨 | T1/T2 → test_a08_header_search: ok / ok |
| A09 · keep.md:33 안내 메시지 | 없는 태그 → /blog/ 302; 안내 한 번, 다음 화면 null (A09.json) | 동일 | 차이 발견 안 됨 | T1/T2 → test_a09_messages: ok / ok |
| A10 · keep.md:34 편집자 유저바 | 익명 링크 0개; 관리자·Explorer·편집·하위 추가 링크 4개 (A10.json) | 네 링크 비교는 동일 | 예/부분 미확인: 새 component·Checks·noscript UI 추가(Δ2). 클릭·배치 M3 | T1/T2 → test_a10_userbar: ok / ok |
| A11 · keep.md:35 body class | 페이지별 template-*; 태그/검색은 template-, 404는 template-404 (A11.json) | 동일(13주소) | 차이 발견 안 됨 | T1/T2 → test_a11_body_class: ok / ok |
| A12 · keep.md:36 404·500 | 404 기본 탭 제목·본문·사이트 메뉴 있음; 500 Internal server error·메뉴 없음 (A12.json) | 동일 | Django 예외를 임시 사본에서 모사. 실제 운영 오류 화면은 M6 | T1/T2 → test_a12_error_pages: ok / ok |
| A13 · keep.md:37 개발 정적·미디어 | 홈의 CSS·JS·이미지 24개 전부 200 (A13.json) | 동일; 확장 확인 180개도 전부 200 | 예: 새 JPEG 38개 화소 차이(Δ1). 기존 파일 86개는 동일 | T1/T2 → test_a13_dev_static_media: ok / ok |
| A14 · keep.md:38 운영 정적·미디어 | 기대값 없음, 기존부터 skipped (없음) | skipped 유지 | 미확인(M6). 로컬 200을 운영 검증으로 대체하지 않음 | T1/T2 → test_a14_production_static_media: skipped / skipped |

### B. 페이지 종류별 화면

| 행·기능 | 원본에서 확인한 결과 | 현재 결과 | 유저 결과 차이·미확인 | 실행 명령·출력 |
| --- | --- | --- | --- | --- |
| B01 · keep.md:46 홈 | CTA 있음/없음, 홍보 있음/없음, 본문; 추천 상한 4/3/6·소개 15단어 (B01.json) | 동일(3시나리오) | 자동 비교 차이 없음; 배치·신규 이미지 품질 M1/M2 | T1/T2 → test_b01_home: ok / ok |
| B02 · keep.md:47 빵 목록 | 13개에서 12개씩·발행 역순, page=2/abc/99 보정, 1개일 때 UI (B02.json) | 동일(5시나리오) | 원본 ?page=&page=2·빵 개수 기준 UI도 유지. 배치 M1 | T1/T2 → test_b02_bread_index: ok / ok |
| B03 · keep.md:48 빵 상세 | 원산지·종류·재료 3개·본문·이미지, 모두 빈 경우 (B03.json) | 동일(3시나리오) | 예: 실제 상세에서 새 width-500 JPEG 차이(Δ1); 글·alt·크기 지정은 동일 | T1/T2 → test_b03_bread_page: ok / ok |
| B04 · keep.md:49 지점 목록 | 이름순·초안 숨김·주소·Map 좌표 URL·_blank (B04.json) | 동일(3시나리오) | 예: 새 카드 JPEG 6개 차이(Δ1). 외부 지도는 M5 | T1/T2 → test_b04_location_index: ok / ok |
| B05 · keep.md:50 지점 상세 | 월 10시/19시·토 10시·월 휴무 체크; 주소 줄·Closed·openingHours·지도 설정 (B05.json) | 동일(4시나리오) | 예: 일부 지점의 새 히어로 JPEG 차이(Δ1). 외부 지도·현재 시각 화면 M5 | T1/T2 → test_b05_location_page: ok / ok |
| B06 · keep.md:51 블로그 목록 | 최신순·이미지·소개·날짜 by 저자·태그, 빈 목록 (B06.json) | 동일(2시나리오) | 자동 비교 차이 없음; 실제 배치·품질 M1/M2 | T1/T2 → test_b06_blog_index: ok / ok |
| B07 · keep.md:52 블로그 태그 목록 | yeast/baking 결과·빈 h1·태그 모음 없음; 미지정/없는 태그 302 (B07.json) | 동일(4시나리오) | 원본 버그도 유지. 제목을 새로 채우는 변경 없음 | T1/T2 → test_b07_blog_tag_archive: ok / ok |
| B08 · keep.md:53 블로그 글 | 부제·날짜·저자 50x50·태그 주소·본문; 비어 있는 글 (B08.json) | 동일(2시나리오) | 예: 실제 본문·히어로의 새 JPEG 차이(Δ1). 글·링크·크기 지정 동일 | T1/T2 → test_b08_blog_page: ok / ok |
| B09 · keep.md:54 갤러리 | 컬렉션 이미지·캡션; 본문 추가해도 본문 미출력 (B09.json) | 동일(2시나리오) | 확인한 기존 그림 요약 동일. 배치·새 JPEG 품질 M1/M2 | T1/T2 → test_b09_gallery: ok / ok |
| B10 · keep.md:55 문의 폼 | 5개 필수·도움말·CSRF; 빈 제출 저장 0·Subject 오류만; 유효 제출 저장 1·감사 화면 (B10.json) | 동일(9관찰 항목) | 로컬 기능 차이 없음; 메일 테스트함(E11), 운영 발송은 E12/M6 | T1/T2 → test_b10_contact_form: ok / ok |
| B11 · keep.md:56 일반 페이지 | /about/ 제목·본문·width-500; introduction 미출력 (B11.json) | 동일(2관찰 항목) | 자동 비교 차이 없음; 배치·새 JPEG 품질 M1/M2 | T1/T2 → test_b11_standard_page: ok / ok |

### C. 본문 블록

| 행·기능 | 원본에서 확인한 결과 | 현재 결과 | 유저 결과 차이·미확인 | 실행 명령·출력 |
| --- | --- | --- | --- | --- |
| C01 · keep.md:62 제목 블록 | h2/h3/h4; 크기 없는 제목 미출력 (C01.json) | 동일 | 차이 발견 안 됨(HTML); 실제 배치 M1 | T1/T2 → test_c01_heading: ok / ok |
| C02 · keep.md:63 문단 블록 | bold·italic·두 문단, 내부 페이지 76·외부 example.com 링크 (C02.json) | 동일 | 글·링크 동일; 서체·간격 육안 M1 | T1/T2 → test_c02_paragraph: ok / ok |
| C03 · keep.md:64 이미지 블록 | fill-600x600; A loaf - Photographer, 빈 캡션·출처 (C03.json) | 동일(원본·filter·alt·크기 지정) | 예: 같은 fill-600x600에서도 새 JPEG 화소 차이(Δ1). 수용 판단 M2 | T1/T2 → test_c03_image: ok / ok |
| C04 · keep.md:65 인용 블록 | Bread is life. / A Baker, 익명 인용 (C04.json) | 동일 | 차이 발견 안 됨(HTML); 배치 M1 | T1/T2 → test_c04_quote: ok / ok |
| C05 · keep.md:66 임베드 블록 | FakeEmbedFinder가 주는 iframe src·title (C05.json) | 동일(가짜 finder) | 실제 oEmbed 제공자·영상 재생 미확인(M4) | T1/T2 → test_c05_embed: ok / ok |

### D. 검색

| 행·기능 | 원본에서 확인한 결과 | 현재 결과 | 유저 결과 차이·미확인 | 실행 명령·출력 |
| --- | --- | --- | --- | --- |
| D01 · keep.md:72 검색 대상·필드 | bread/zebra/stripes; 공개 블로그·빵·지점; 초안·일반 페이지 제외 (D01.json) | 동일(3검색어) | 원본 SQLite ID 충돌도 유지. 범위 밖 검색어 전부를 증명하지 않음 | T1/T2 → test_d01_search_scope: ok / ok |
| D02 · keep.md:73 검색 순서 | zebra: Striped Loaf→Striped Bakery→Zebra Blog; bread에 Bagel 포함 (D02.json) | 동일(2검색어) | 차이 발견 안 됨. 원본의 전역 인덱스 ID 처리 보존 | T1/T2 → test_d02_result_order: ok / ok |
| D03 · keep.md:74 검색 나누기 | 결과 12개를 10개씩; page=2/abc/99 보정; 이동 UI 없음 (D03.json) | 동일(4시나리오) | 차이 발견 안 됨 | T1/T2 → test_d03_paging: ok / ok |
| D04 · keep.md:75 검색 라벨·안내 | Bread(콜론 없음), Location:, Blog post:; 빈 검색·없음 안내; 기본 탭 제목 (D04.json) | 동일(3시나리오) | 원본 라벨·탭 제목 동작 유지 | T1/T2 → test_d04_labels_and_messages: ok / ok |
| D05 · keep.md:76 검색어 횟수 | 기존 3검색어 유지; Bread/bread 합산 2, zebra 1; 빈 검색 미기록 (D05.json) | 동일(전/후) | 실제 DB 4검색어·합계 6회 보존도 D1 확인. 실제 DB에 검색 요청하지 않음 | T1/T2 → test_d05_query_hits: ok / ok |
| D06 · keep.md:77 운영 Elasticsearch | 기대값 없음, 기존부터 skipped (없음) | skipped 유지 | 미확인(M6). DB 검색 통과를 ES 통과로 세지 않음 | T1/T2 → test_d06_production_elasticsearch: skipped / skipped |
| D07 · keep.md:78 추천 결과 미표시(참고) | /about/ 추천을 넣어도 공개 검색에 표시 안 됨 (D07.json) | 동일 | 참고 행이며 기능 추가를 요구하는 행으로 세지 않음 | T1/T2 → test_d07_promotions_not_shown: ok / ok |

### E. 외부 연동·화면 밖의 결과

| 행·기능 | 원본에서 확인한 결과 | 현재 결과 | 유저 결과 차이·미확인 | 실행 명령·출력 |
| --- | --- | --- | --- | --- |
| E01 · keep.md:84 페이지 API | 목록·상세·type/fields/search/limit/offset/child_of/locale와 잘못된 요청 (E01.json) | 동일(10URL) | 선택한 JSON·상태·오류 결과 차이 없음 | T1/T2 → test_e01_pages_api: ok / ok |
| E02 · keep.md:85 모델 고유 필드 미노출 | fields=*에서도 id/meta/title만 (E02.json) | 동일(3요청) | 노출 필드 차이 없음 | T1/T2 → test_e02_no_model_fields: ok / ok |
| E03 · keep.md:86 페이지 find | /blog/·/breads/anpan/ → 302, /nope/ → 404; 마지막 ? 없음 (E03.json) | 동일(3경로) | 유저가 받는 Location·상태 동일 | T1/T2 → test_e03_find: ok / ok |
| E04 · keep.md:87 이미지·문서 API | 이미지 목록/상세, 문서 0개와 가짜 price-list 추가/상세 (E04.json) | 동일(5관찰 항목) | JSON 결과 차이 없음. 실제 DB 문서는 0개 | T1/T2 → test_e04_images_documents_api: ok / ok |
| E05 · keep.md:88 Site 기준 API 주소 | 127.0.0.1:8000은 http, bakery.example.com:443은 https (E05.json) | 동일(2Site 설정) | 실제 Site 행도 동일(D1) | T1/T2 → test_e05_urls_follow_site: ok / ok |
| E06 · keep.md:89 사이트맵 | 상태·Content-Type·공개 URL/lastmod·순서 (E06.json) | 동일 | 현재 실제 언어는 en 1개. 없는 다른 언어 데이터까지 검증한 것은 아님 | T1/T2 → test_e06_sitemap: ok / ok |
| E07 · keep.md:90 문서 내려받기 | 가짜 price-list 본문·Content-Type·헤더, 잘못된 이름 404 (E07.json) | 동일(5관찰 항목) | 실제 DB 문서 0개; 기존 실제 문서 파일의 이전 검증은 대상 없음 | T1/T2 → test_e07_document_download: ok / ok |
| E08 · keep.md:91 리다이렉트 | 내부 영구 301·외부 임시 302, 슬래시 보정, 미등록 404 (E08.json) | 동일(5주소) | 실제 DB 등록 리다이렉트는 0개. 테스트가 경계 사례를 생성 | T1/T2 → test_e08_redirects: ok / ok |
| E09 · keep.md:92 Google Maps JS | TEST-MAP-KEY·callback·async·defer가 있는 src (E09.json) | 동일 | 실제 키·네트워크·지도 렌더링·마커 클릭 미확인(M5) | T1/T2 → test_e09_google_maps_js: ok / ok |
| E10 · keep.md:93 기존 문의·관리자·CSV | 기존 1건+새 1건의 표 글·열·순서와 CSV (E10.json) | 동일(2관찰 항목) | 문의 데이터 동일. 관리자 주변 UI·선택 상자/버튼은 비교 제외, 저장 M3 | T1/T2 → test_e10_form_submissions_admin: ok / ok |
| E11 · keep.md:94 문의 메일 설정·내용 | 1통; us@example.com / you@example.com / 고정 제목·본문·Auto-Submitted (E11.json) | 동일 | 테스트 메일함만 확인. 실제 운영 console/SMTP는 E12/M6 | T1/T2 → test_e11_contact_mail: ok / ok |
| E12 · keep.md:95 운영 메일 backend | 기대값 없음, 기존부터 skipped (없음) | skipped 유지 | 미확인(M6). 운영 설정 import도 양쪽 실패 | T1/T2 → test_e12_production_mail_backend: skipped / skipped |
| E13 · keep.md:96 기존 검색어 보존 | D05와 같은 원본 기록 비교 (D05.json) | 동일(D05 재사용), 실제 DB 4/4도 동일 | 별도 테스트 수에 더하지 않음. 새 위치로 이전은 구현 변경 | T1/T2 → test_d05_query_hits: ok / ok |

### 실제 데이터 사본의 응답을 추가 비교한 결과

S1은 이전 DB 백업+원본 앱, S2는 현재 DB 사본+현재 앱을 사용했다. 시각은 원본 기대값과 같은 UTC 월요일 10시로 고정했다. 아래 동일함은 `screen()`의 상태·제목·본문 글·링크·원본/크기 지정에 더해 메뉴·브레드크럼·푸터·meta·body class를 비교한 결과다. 실제 브라우저 픽셀 화면은 아니다.

| 확인 | 원본 S1 | 현재 S2 | 출력·차이 |
| --- | --- | --- | --- |
| 공개 페이지 | 30개, 모두 200 | 같은 30개, 모두 200 | public: before=30 after=30 differences=[] |
| 태그·검색·오류/이동 | 10개 | 같은 10개 | extra: differences=[] (500은 임시 요청의 mock) |
| API 대표 요청 | 6개 | 같은 6개 | api: differences=[] |
| 로컬 자원 + 원본 이미지 | 180 URL, 모두 200 | 같은 180 URL, 모두 200 | resources: same_urls=true. 그중 새 JPEG 38개 바이트 차이 |
| 관리자 페이지 편집 | 7개 GET 200 | 같은 7개 GET 200 | 저장 POST는 미실행(M3) |
| 스니펫 목록 | 5개 GET 200 | 새 주소 5개 GET 200 | 기존 주소는 5개 모두 404(Δ3) |

<details><summary>공개 페이지 30개별 응답·이미지 차이</summary>

| 주소 | 원본 | 현재 | 정규화한 화면 요약 | 유저 이미지 차이 | 명령·출력 근거 |
| --- | --- | --- | --- | --- | --- |
| / | 200 | 200 | 같음 | 확인한 자원 바이트 차이 없음 | S1/S2: public[/] |
| /breads/ | 200 | 200 | 같음 | 확인한 자원 바이트 차이 없음 | S1/S2: public[/breads/] |
| /breads/anadama-bread/ | 200 | 200 | 같음 | 새 JPEG 1개 화소 변경(Δ1) | S1/S2: public[/breads/anadama-bread/] |
| /breads/anpan/ | 200 | 200 | 같음 | 새 JPEG 1개 화소 변경(Δ1) | S1/S2: public[/breads/anpan/] |
| /breads/appam-hoppers/ | 200 | 200 | 같음 | 새 JPEG 1개 화소 변경(Δ1) | S1/S2: public[/breads/appam-hoppers/] |
| /breads/arepa/ | 200 | 200 | 같음 | 새 JPEG 1개 화소 변경(Δ1) | S1/S2: public[/breads/arepa/] |
| /breads/bagel/ | 200 | 200 | 같음 | 새 JPEG 1개 화소 변경(Δ1) | S1/S2: public[/breads/bagel/] |
| /breads/baguette-french-stick-french-bread/ | 200 | 200 | 같음 | 새 JPEG 1개 화소 변경(Δ1) | S1/S2: public[/breads/baguette-french-stick-french-bread/] |
| /breads/bammy/ | 200 | 200 | 같음 | 새 JPEG 1개 화소 변경(Δ1) | S1/S2: public[/breads/bammy/] |
| /breads/bazin/ | 200 | 200 | 같음 | 새 JPEG 1개 화소 변경(Δ1) | S1/S2: public[/breads/bazin/] |
| /breads/bhakri/ | 200 | 200 | 같음 | 새 JPEG 1개 화소 변경(Δ1) | S1/S2: public[/breads/bhakri/] |
| /breads/black-bread/ | 200 | 200 | 같음 | 새 JPEG 1개 화소 변경(Δ1) | S1/S2: public[/breads/black-bread/] |
| /breads/bolani/ | 200 | 200 | 같음 | 새 JPEG 1개 화소 변경(Δ1) | S1/S2: public[/breads/bolani/] |
| /locations/ | 200 | 200 | 같음 | 새 JPEG 6개 화소 변경(Δ1) | S1/S2: public[/locations/] |
| /locations/new-york/ | 200 | 200 | 같음 | 확인한 자원 바이트 차이 없음 | S1/S2: public[/locations/new-york/] |
| /locations/reykjavik/ | 200 | 200 | 같음 | 새 JPEG 1개 화소 변경(Δ1) | S1/S2: public[/locations/reykjavik/] |
| /locations/london/ | 200 | 200 | 같음 | 새 JPEG 1개 화소 변경(Δ1) | S1/S2: public[/locations/london/] |
| /locations/wellington/ | 200 | 200 | 같음 | 새 JPEG 1개 화소 변경(Δ1) | S1/S2: public[/locations/wellington/] |
| /locations/hofn/ | 200 | 200 | 같음 | 새 JPEG 1개 화소 변경(Δ1) | S1/S2: public[/locations/hofn/] |
| /locations/akranes/ | 200 | 200 | 같음 | 새 JPEG 1개 화소 변경(Δ1) | S1/S2: public[/locations/akranes/] |
| /blog/ | 200 | 200 | 같음 | 확인한 자원 바이트 차이 없음 | S1/S2: public[/blog/] |
| /blog/wild-yeast/ | 200 | 200 | 같음 | 새 JPEG 3개 화소 변경(Δ1) | S1/S2: public[/blog/wild-yeast/] |
| /blog/bread-circuses/ | 200 | 200 | 같음 | 새 JPEG 4개 화소 변경(Δ1) | S1/S2: public[/blog/bread-circuses/] |
| /blog/icelandic-baking/ | 200 | 200 | 같음 | 새 JPEG 3개 화소 변경(Δ1) | S1/S2: public[/blog/icelandic-baking/] |
| /blog/joy-baking-soda/ | 200 | 200 | 같음 | 새 JPEG 5개 화소 변경(Δ1) | S1/S2: public[/blog/joy-baking-soda/] |
| /blog/sliced-bread/ | 200 | 200 | 같음 | 새 JPEG 4개 화소 변경(Δ1) | S1/S2: public[/blog/sliced-bread/] |
| /blog/desserts-benefits/ | 200 | 200 | 같음 | 새 JPEG 3개 화소 변경(Δ1) | S1/S2: public[/blog/desserts-benefits/] |
| /gallery/ | 200 | 200 | 같음 | 확인한 자원 바이트 차이 없음 | S1/S2: public[/gallery/] |
| /contact-us/ | 200 | 200 | 같음 | 확인한 자원 바이트 차이 없음 | S1/S2: public[/contact-us/] |
| /about/ | 200 | 200 | 같음 | 확인한 자원 바이트 차이 없음 | S1/S2: public[/about/] |

</details>

### 발견한 차이 — 수용 여부는 사용자 판단

#### Δ1. 새 JPEG의 압축 결과와 화소가 달라진다

원본과 현재의 **실제 데이터 사본**에서 같은 페이지들을 렌더링하면서 새로 생긴 JPEG 38개를 비교했다. 38개 모두 URL·치수는 같지만 바이트와 디코딩한 RGB 화소가 달랐다. 이 38개는 모두 이전 미디어 백업에 없던 새 변환본이다. 실제 원본 이미지·기존 변환본을 바꾼 결과가 아니다. 기존 파일 86개와 실제 DB의 변환본 46건은 그대로다.

관찰된 관련 변경은 `WAGTAILIMAGES_JPEG_QUALITY` 기본값 **85 → 76**이다. 설정에 이 값을 명시하지 않은 것도 확인했다. 실행한 `rg -n WAGTAILIMAGES_JPEG_QUALITY bakerydemo .venv/lib/python3.10/site-packages/wagtail/images/models.py .venv312/lib/python3.12/site-packages/wagtail/images/models.py` 출력은 원본 `models.py:518 … 85`, 현재 `models.py:1117 … 76` 두 줄이며 앱 설정에는 없다. Pillow·Willow도 바뀌었으므로 화소 차이의 원인을 이 값 하나로 분리해 확정하지는 않았다.

**유저 결과 변경: 예(새로 제공되는 그림의 화소).** 기존 자동 테스트는 이미지의 원본·filter·alt·치수를 비교하므로 이 차이를 잡지 못한다. 수용 여부는 M2에서 직접 판단해야 한다. 아래 RGB 평균 절대차는 0~255 채널값 기준의 수치이며, 그 자체가 화질 점수나 육안 불합격 판정은 아니다.

<details><summary>달라진 JPEG 38개: 크기·바이트·RGB 차이·해당 페이지</summary>

| 이미지 URL | 양쪽 치수 | 원본 bytes | 현재 bytes | RGB 평균 절대차 | 해당 공개 페이지 | 실행 출력 |
| --- | --- | --- | --- | --- | --- | --- |
| /media/images/Akranes.4487efaa.fill-1920x600.jpg | 1200×376 | 118947 | 90219 | 3.91488 | /locations/akranes/ | P1: same size, RGB changed |
| /media/images/Akranes.4487efaa.fill-660x270-c75.jpg | 660×270 | 51776 | 39194 | 4.55502 | /locations/ | P1: same size, RGB changed |
| /media/images/Anadama_bread_1.width-500.jpg | 500×333 | 33154 | 25413 | 2.65367 | /breads/anadama-bread/ | P1: same size, RGB changed |
| /media/images/Appam_served_with_Coconut_Milk_in_Tamil_Nadu.width-500.jpg | 500×225 | 22475 | 17247 | 2.41634 | /breads/appam-hoppers/ | P1: same size, RGB changed |
| /media/images/Arepa_asada.width-500.jpg | 500×375 | 22263 | 16256 | 1.58047 | /breads/arepa/ | P1: same size, RGB changed |
| /media/images/Bagel.width-500.jpg | 500×432 | 27652 | 20353 | 1.64895 | /breads/bagel/ | P1: same size, RGB changed |
| /media/images/Baguette_de_pain_WikiCheese_Lausanne.width-500.jpg | 500×242 | 12413 | 9361 | 1.42448 | /breads/baguette-french-stick-french-bread/ | P1: same size, RGB changed |
| /media/images/Bammies.width-500.jpg | 500×449 | 44493 | 33734 | 2.58965 | /breads/bammy/ | P1: same size, RGB changed |
| /media/images/Bazin.width-500.jpg | 500×375 | 44391 | 34100 | 3.21362 | /breads/bazin/ | P1: same size, RGB changed |
| /media/images/Bean-jam-bunanpankatori-cityjapan.width-500.jpg | 500×400 | 35588 | 27747 | 2.28599 | /breads/anpan/ | P1: same size, RGB changed |
| /media/images/Bedouins_making_bread.2e16d0ba.fill-1920x600.jpg | 1000×313 | 84037 | 64815 | 3.85736 | /blog/bread-circuses/ | P1: same size, RGB changed |
| /media/images/Belgische_waffeln.2e16d0ba.fill-600x600.jpg | 600×600 | 81480 | 62682 | 3.42998 | /blog/sliced-bread/ | P1: same size, RGB changed |
| /media/images/Bhakri_1.width-500.jpg | 500×375 | 45899 | 35082 | 3.18679 | /breads/bhakri/ | P1: same size, RGB changed |
| /media/images/Bolani_Afghan_bread_01.width-500.jpg | 500×375 | 39096 | 30315 | 2.71128 | /breads/bolani/ | P1: same size, RGB changed |
| /media/images/Breads_1.2e16d0ba.fill-600x600.jpg | 600×600 | 106800 | 83688 | 4.15042 | /blog/joy-baking-soda/ | P1: same size, RGB changed |
| /media/images/Hofn.2e16d0ba.fill-1920x600.jpg | 1200×376 | 134381 | 102823 | 4.88095 | /locations/hofn/ | P1: same size, RGB changed |
| /media/images/Hofn.2e16d0ba.fill-660x270-c75.jpg | 660×270 | 56298 | 43159 | 5.03704 | /locations/ | P1: same size, RGB changed |
| /media/images/Sourdough_rye_with_walnuts.2e16d0ba.fill-600x600.jpg | 600×600 | 88562 | 68450 | 3.38369 | /blog/wild-yeast/ | P1: same size, RGB changed |
| /media/images/Sourdough_rye_with_walnuts.width-500.jpg | 500×322 | 43124 | 33447 | 3.75127 | /breads/black-bread/ | P1: same size, RGB changed |
| /media/images/aevar-gudmundsson-selfoss.2e16d0ba.fill-1920x600.jpg | 1400×438 | 139138 | 109405 | 2.98242 | /locations/wellington/ | P1: same size, RGB changed |
| /media/images/aevar-gudmundsson-selfoss.2e16d0ba.fill-660x270-c75.jpg | 660×270 | 42377 | 33185 | 3.75997 | /locations/ | P1: same size, RGB changed |
| /media/images/bakingsoda.2e16d0ba.fill-1920x600.jpg | 1024×320 | 37522 | 28248 | 1.47865 | /blog/joy-baking-soda/ | P1: same size, RGB changed |
| /media/images/bakingsoda.2e16d0ba.fill-600x600.jpg | 600×600 | 50670 | 38680 | 1.86434 | /blog/icelandic-baking/ | P1: same size, RGB changed |
| /media/images/bostoncream.2e16d0ba.fill-1920x600.jpg | 1024×321 | 44301 | 37119 | 1.65065 | /blog/desserts-benefits/ | P1: same size, RGB changed |
| /media/images/bread5.2e16d0ba.fill-600x600.jpg | 600×600 | 65026 | 49475 | 2.28256 | /blog/icelandic-baking/ | P1: same size, RGB changed |
| /media/images/bread6.2e16d0ba.fill-600x600.jpg | 600×600 | 74203 | 57138 | 2.71501 | /blog/joy-baking-soda/ / /blog/desserts-benefits/ | P1: same size, RGB changed |
| /media/images/breads4.2e16d0ba.fill-600x600.jpg | 600×600 | 90778 | 71646 | 3.4048 | /blog/bread-circuses/ | P1: same size, RGB changed |
| /media/images/hof-cornell-university-filter.df5c97ba.fill-660x270-c75.jpg | 660×270 | 52931 | 40837 | 4.62446 | /locations/ | P1: same size, RGB changed |
| /media/images/lightnin_hopkins.2e16d0ba.fill-50x50-c100.jpg | 50×50 | 1181 | 2468 | 4.1252 | /blog/icelandic-baking/ / /blog/joy-baking-soda/ / /blog/sliced-bread/ | P1: same size, RGB changed |
| /media/images/olivia_ava.2e16d0ba.fill-50x50-c100.jpg | 50×50 | 2007 | 1709 | 7.31 | /blog/bread-circuses/ / /blog/desserts-benefits/ | P1: same size, RGB changed |
| /media/images/reykjavik-sverrir-thorolfsson.2e16d0ba.fill-1920x600.jpg | 992×311 | 65724 | 50457 | 2.99501 | /locations/reykjavik/ | P1: same size, RGB changed |
| /media/images/reykjavik-sverrir-thorolfsson.2e16d0ba.fill-660x270-c75.jpg | 660×270 | 41958 | 31962 | 3.32152 | /locations/ | P1: same size, RGB changed |
| /media/images/roberta_johnson.2e16d0ba.fill-50x50-c100.jpg | 50×50 | 2007 | 1703 | 7.7808 | /blog/wild-yeast/ / /blog/joy-baking-soda/ / /blog/sliced-bread/ | P1: same size, RGB changed |
| /media/images/sliced.2e16d0ba.fill-1920x600.jpg | 1024×321 | 85330 | 65298 | 3.91267 | /blog/sliced-bread/ | P1: same size, RGB changed |
| /media/images/soda_bread.2e16d0ba.fill-600x600.jpg | 481×481 | 49698 | 38047 | 2.83916 | /blog/bread-circuses/ | P1: same size, RGB changed |
| /media/images/vik.2e16d0ba.fill-1920x600.jpg | 1400×439 | 116023 | 94944 | 2.04867 | /locations/london/ | P1: same size, RGB changed |
| /media/images/vik.2e16d0ba.fill-660x270-c75.jpg | 660×270 | 41932 | 35855 | 3.53812 | /locations/ | P1: same size, RGB changed |
| /media/images/yeast.2e16d0ba.fill-1920x600.jpg | 1024×320 | 40459 | 31085 | 1.56905 | /blog/wild-yeast/ | P1: same size, RGB changed |

</details>

#### Δ2. 편집자 유저바 구조와 제공 UI가 바뀌었다

| 항목 | 원본 S1 | 현재 S2 | 유저 결과·판정 |
| --- | --- | --- | --- |
| 관리자 링크 4개 | 상대 주소 네 링크 | noscript의 상대 주소 네 링크 동일 | A10 자동 비교 통과 |
| 구조 | div 기반 userbar; template/noscript 없음 | wagtail-userbar + template + noscript 있음 | 구현 변경과 새 JS 의존 경로 확인 |
| 버튼·도움말 | View Wagtail quick actions | View Wagtail quick actions, Checks, Close dialog, Show issue; content checks guide·page metadata guide 링크 | 새 UI 요소가 HTML에 있음. 유저가 보는 변화는 예/배치·실제 조작은 미확인(M3) |

A10은 HTML의 `/admin/` 링크만 찾는다. 현재 `<template>` 안의 프로토콜 상대 주소 링크와 Checks UI는 그 비교 범위 밖이고, 같은 네 링크는 `<noscript>`에도 있다. 따라서 **A10 통과만으로 실제 JavaScript 유저바가 원본과 같다고 판단할 수 없다.** 이 차이는 고치지 않았다.

#### Δ3. 스니펫 관리자 주소 5개와 목록 UI가 바뀌었다

| 모델 | 원본 주소·출력 | 현재 주소·출력 | 목록 글·열 차이 | 유저 결과 변경 | 실행 근거 |
| --- | --- | --- | --- | --- | --- |
| breads.BreadIngredient | /admin/breads/breadingredient/ → 200 | /admin/breads/breadingredient/ → 404; /admin/snippets/breads/breadingredient/ → 200 | Bread ingredients 5 out of 5 → Bread ingredients; Updated 열 추가 | 예: 이전 북마크·직접 주소가 404; 새 목록으로 이동 필요 | S1/S2 + S4: 200 → 404, Location=null |
| breads.BreadType | /admin/breads/breadtype/ → 200 | /admin/breads/breadtype/ → 404; /admin/snippets/breads/breadtype/ → 200 | Bread types 18 out of 18 → Bread types; Updated 열 추가 | 예: 이전 북마크·직접 주소가 404; 새 목록으로 이동 필요 | S1/S2 + S4: 200 → 404, Location=null |
| breads.Country | /admin/breads/country/ → 200 | /admin/breads/country/ → 404; /admin/snippets/breads/country/ → 200 | Countries of Origin 25 out of 25 → Countries of Origin; Updated 열 추가 | 예: 이전 북마크·직접 주소가 404; 새 목록으로 이동 필요 | S1/S2 + S4: 200 → 404, Location=null |
| base.People | /admin/base/people/ → 200 | /admin/base/people/ → 404; /admin/snippets/base/people/ → 200 | People 4 out of 4 → People; 선택 열 추가 | 예: 이전 북마크·직접 주소가 404; 새 목록으로 이동 필요 | S1/S2 + S4: 200 → 404, Location=null |
| base.FooterText | /admin/base/footertext/ → 200 | /admin/base/footertext/ → 404; /admin/snippets/base/footertext/ → 200 | Footer Text 1 out of 1 → Footer Text; Updated 열 추가 | 예: 이전 북마크·직접 주소가 404; 새 목록으로 이동 필요 | S1/S2 + S4: 200 → 404, Location=null |

ModelAdmin → SnippetViewSet 전환이며 메뉴 이름 `Bread Categories`·`Bakery Misc`는 유지한다. 소스 비교에서 그룹 아이콘 `fa-suitcase`·`fa-cutlery` → `folder-open-inverse`, People `fa-users` → `group` 변경도 확인했다(`git show legacy-start:bakerydemo/base/wagtail_hooks.py` / 현재 파일 읽기). **관리자 화면은 keep.md에서 “업그레이드를 막는 경우만” 범위였지만, 발견한 유저 관찰 결과 변경이라 누락하지 않았다.** 옛 주소 호환과 새 UI 수용 여부는 판단 대기다.

#### 체크리스트 설명과 원본 실측이 다른 부분

| 행 | keep.md 설명 | 원본 기대값·현재 실제 출력 | 판정 |
| --- | --- | --- | --- |
| A02 | 홈과 그 바로 아래에서 브레드크럼 숨김 | A02.json: /는 빈 목록이지만 /breads/에는 Home·Breads가 있음. T1/T2 동일 | 업그레이드 차이가 아니라 기존 설명과 원본 기록의 차이. 문서 수정 안 함 |
| B02 | 페이지가 2개 이상일 때 번호 UI | 원본 테스트 설명·B02.json은 빵이 2개 이상이면 UI가 나옴. ?page=&page=2도 유지 | 원본 동작을 보존. 사용자 판단 없이 고치지 않음 |
| B07 | 태그별 목록 제목/글 | 원본은 h1이 비고 태그 모음 없음. T1/T2·S1/S2 동일 | 원본 버그 유지. 새 판에서 개선했다고 계산하지 않음 |

### 미확인 줄을 직접 확인하는 방법

공통 안전한 확인 대상: 현재는 기존 검증 사본을 사용하는 `.venv312/bin/python -B manage.py runserver 8040 --settings=bakerydemo.settings.upgrade`로 확인할 수 있다. 원본 서버는 실제 DB 대신 **임시 디렉터리에 원본 코드를 풀고 이전 DB 백업·미디어를 복사한 뒤** 원본 `.venv/bin/python -B <임시원본>/manage.py runserver 127.0.0.1:8041`로 실행한다. 앱의 상대 템플릿 경로 때문에 원본 명령의 작업 디렉터리는 그 임시 원본이어야 한다. 실제 DB로 문의 제출·검색·관리자 저장을 하며 비교하지 않는다. 이번 확인에서는 서버를 시작하지 않았다.

| 번호·미확인 행 | 사용자가 직접 할 일 | 비교할 결과 |
| --- | --- | --- |
| M1 · A01/A05/A07, A~C의 실제 배치 | 원본 :8041과 현재 :8040에서 /, /breads/, /locations/, /blog/, /blog/tags/yeast/, /gallery/, /contact-us/, /about/ 및 상세를 같은 창 크기로 연다. 데스크톱과 폭 375px에서 로고·모바일 메뉴를 두 번 클릭한다. | 메뉴 열림/닫힘·현재 강조·카드 순서·폰트/아이콘·줄바꿈·가림/넘침. HTML 응답 동등성과 별개로 배치 수용 판단 |
| M2 · Δ1, A13/B03/B04/B05/B08/C03 및 신규 JPEG | 같은 원본/현재 사본에서 /breads/anpan/, /locations/, /locations/akranes/, /blog/wild-yeast/를 연다. 표의 같은 JPEG URL을 양쪽 호스트에서 100% 배율로 나란히 본다. | 화소 차이는 이미 확인됨. 압축 흔적·디테일·글자 가장자리 등을 보고 수용할지 결정. 기존 캐시 그림만 보면 새 생성 차이가 가려질 수 있음 |
| M3 · A10/E10, 관리자 보조 확인 | 기존 관리자 계정으로 로그인해 /about/ 유저바 네 동작과 Checks를 확인한다. JS를 켠 경우와 끈 경우를 본다. 새 스니펫 주소 5개와 옛 주소를 연다. 사본에서 페이지 7종·스니펫을 저장하고 다시 열어 값이 남는지 본다. | 기존 링크의 실제 이동·새 UI·옛 URL 404 수용 여부. 이번 확인은 관리자 편집 GET과 문의 조회/CSV까지이며 저장·삭제·권한별 UI는 미검증 |
| M4 · C05 | 원본과 현재의 사본에서 실제로 사용하는 oEmbed URL을 블록에 넣어 미리보기·재생·링크를 확인한다. | 가짜 finder 통과가 아닌 실제 제공자 응답·iframe 표시/재생. 현재 실제 DB 임베드 데이터는 별도 확인 대상 |
| M5 · A04/B04/B05/E09 | 두 서버의 지점 상세에서 개발자 도구 네트워크를 보고 Google Maps 스크립트가 성공하는지 확인한다. 지도·마커·줌 15·스크롤 줌 끔·Map 새 탭을 확인한다. 외부 푸터 링크도 열어 본다. | URL·설정은 자동 확인됨. 실제 API 키·외부 서비스 정책·네트워크와 지도 화면은 미확인 |
| M6 · A14/D06/E12, 운영 오류 화면 | 운영 범위를 정한 별도 환경에 승인된 운영 의존성·ES·저장소를 준비한 다음 check --settings=bakerydemo.settings.production, 정적 수집·파일 요청, ES 색인/검색, 문의 제출 후 운영 backend의 출력/수신을 확인한다. | 현재 두 환경의 production import는 dj_database_url 없음으로 실패. 운영 원본 출력·기대값이 없으므로 새 결과만 보고 같다고 판단하지 말 것 |
| M7 · Docker·과거 리비전·실데이터가 없는 항목 | 운영 이미지가 범위라면 별도 환경에서 docker build 후 런타임/파일 제공을 확인한다. 비어 있지 않은 과거 리비전·문서 등의 이전이 필요하다면 원본 사본에 해당 데이터를 마련해 별도 마이그레이션 비교를 한다. | Dockerfile 표기와 설치 환경은 별개. 현재 DB 리비전·문서·리다이렉트 0건의 0→0은 실제 내용 이전의 증거가 아님 |

실제 브라우저 자동 조작 도구가 이 세션에 제공되지 않아 클릭·픽셀 배치 검증은 수행하지 못했다. Browser 스킬을 읽고 도구 목록을 확인했지만 필요한 실행 도구가 없었다. 해당 [SKILL.md](/Users/gimjin-yeong/.codex/plugins/cache/openai-bundled/browser/26.803.41515/skills/control-in-app-browser/SKILL.md)는 “Only the Node REPL `js` tool … can be used to control the selected browser”라고 정한다. 다른 브라우저 자동화로 대체하지 않고 M1/M3/M5로 남겼다. 이 제한을 HTML 테스트 통과로 덮지 않았다.

## 4. 데이터 — 실제 이전 백업과 현재 DB

| 항목 | 이전 백업 | 현재 실제 DB | 유저 결과 차이·명령/출력 |
| --- | --- | --- | --- |
| 전체 페이지(루트 포함) | 31 | 31 | D1: SELECT COUNT(*) FROM wagtailcore_page → 31 / 31 |
| 원본 이미지 | 37 | 37 | D1: SELECT COUNT(*) FROM wagtailimages_image → 37 / 37 |
| 이미지 변환본 | 46 | 46 | D1: SELECT COUNT(*) FROM wagtailimages_rendition → 46 / 46 |
| 문의 기록 | 1 | 1 | D1: SELECT COUNT(*) FROM wagtailforms_formsubmission → 1 / 1 |
| 검색어 | 4 | 4 | D1: SELECT COUNT(*) FROM wagtailsearch_query / wagtailsearchpromotions_query → 4 / 4 |
| 일별 검색 횟수 기록 | 4 | 4 | D1: SELECT COUNT(*) FROM wagtailsearch_querydailyhits / wagtailsearchpromotions_querydailyhits → 4 / 4 |
| 추천 검색 결과 | 0 | 0 | D1: SELECT COUNT(*) FROM wagtailsearchpromotions_searchpromotion → 0 / 0 |
| 문서 | 0 | 0 | D1: SELECT COUNT(*) FROM wagtaildocs_document → 0 / 0 |
| 리다이렉트 | 0 | 0 | D1: SELECT COUNT(*) FROM wagtailredirects_redirect → 0 / 0 |
| 리비전 | 0 | 0 | D1: SELECT COUNT(*) FROM wagtailcore_pagerevision / wagtailcore_revision → 0 / 0 |

| 추가 확인 | 원본 | 현재 | 명령·출력 |
| --- | --- | --- | --- |
| 공개 페이지(루트 제외) | 30 | 30 | D1: COUNT WHERE depth>1 AND live=1 → 30/30 |
| 검색 합계 횟수 | 6 | 6 | D1: SUM(hits) → 6/6. 검색어·일별 ID/날짜/횟수도 전부 동일 |
| 검색 색인 행 | 72 | 72 | SELECT COUNT(*) FROM wagtailsearch_indexentry_fts → 72/72; 실제 bread 검색은 S1/S2에서도 동일 |
| 미디어 파일 | 86 | 86 | D2: 경로 집합·SHA-256 모두 동일. 이미지 DB 행과 디스크 파일 수를 구분 |
| 원본 이미지 디렉터리 파일 | 39 | 39 | 37개 DB 참조 이미지 외 미참조 2파일도 보존. 변환본 46파일과 .gitignore 1개를 더하면 86 |
| 그룹별 일반 권한 | 14 | 14 | D3: group/app/model/codename 집합 추가 0·삭제 0 |
| 그룹별 페이지 권한 | 7 | 7 | D3: add/edit 등 옛 문자열을 codename으로 대응한 결과 동일 |
| DB 무결성 | ok / FK 위반 0 | ok / FK 위반 0 | D1: PRAGMA integrity_check; PRAGMA foreign_key_check |
| 마이그레이션 이력 행 | 185 | 251 | D1: django_migrations COUNT. 66행 증가; 새 그래프는 C3의 214개, 역사적 squash 밖 37행을 포함하므로 수치가 다름 |

주요 데이터는 개수만 비교하지 않았다. 아래 각 행에서 기존 열 전체(검색 이전은 명시한 ID·검색어·날짜·횟수)를 비교했다. 34개 항목의 기존 열 값은 원문 그대로도 동일했다. 별도로 본문과 문의 JSON을 JSON 값으로 정규화해 비교했으며, SQL에서 읽은 실제 본문 27건과 문의 1건의 원문도 동일했다. 제거된 기존 열은 이 34개 비교 항목에서 0개다. 이 검사를 모든 프레임워크 내부 테이블의 바이트 동일성 검사로 확대 해석하지 않는다.

<details><summary>내용까지 대조한 34개 항목</summary>

| 원본 테이블 → 현재 | 원본 행 | 현재 행 | 열·내용 비교 | 실행 출력 |
| --- | --- | --- | --- | --- |
| auth_group | 2 | 2 | 2열, 동일 | D1 → equal=true |
| auth_user | 1 | 1 | 11열, 동일 | D1 → equal=true |
| base_footertext | 1 | 1 | 2열, 동일 | D1 → equal=true |
| base_formfield | 5 | 5 | 10열, 동일 | D1 → equal=true |
| base_formpage | 1 | 1 | 7열, 동일 | D1 → equal=true |
| base_gallerypage | 1 | 1 | 5열, 동일 | D1 → equal=true |
| base_homepage | 1 | 1 | 15열, 동일 | D1 → equal=true |
| base_people | 4 | 4 | 5열, 동일 | D1 → equal=true |
| base_standardpage | 1 | 1 | 4열, 동일 | D1 → equal=true |
| blog_blogindexpage | 1 | 1 | 3열, 동일 | D1 → equal=true |
| blog_blogpage | 6 | 6 | 6열, 동일 | D1 → equal=true |
| blog_blogpagetag | 12 | 12 | 3열, 동일 | D1 → equal=true |
| blog_blogpeoplerelationship | 8 | 8 | 4열, 동일 | D1 → equal=true |
| breads_breadingredient | 5 | 5 | 2열, 동일 | D1 → equal=true |
| breads_breadpage | 11 | 11 | 6열, 동일 | D1 → equal=true |
| breads_breadpage_ingredients | 0 | 0 | 3열, 동일 | D1 → equal=true |
| breads_breadsindexpage | 1 | 1 | 3열, 동일 | D1 → equal=true |
| breads_breadtype | 18 | 18 | 2열, 동일 | D1 → equal=true |
| breads_country | 25 | 25 | 2열, 동일 | D1 → equal=true |
| locations_locationoperatinghours | 42 | 42 | 7열, 동일 | D1 → equal=true |
| locations_locationpage | 6 | 6 | 6열, 동일 | D1 → equal=true |
| locations_locationsindexpage | 1 | 1 | 3열, 동일 | D1 → equal=true |
| wagtailcore_collection | 4 | 4 | 5열, 동일 | D1 → equal=true |
| wagtailcore_locale | 1 | 1 | 2열, 동일 | D1 → equal=true |
| wagtailcore_page | 31 | 31 | 28열, 동일 | D1 → equal=true |
| wagtailcore_site | 1 | 1 | 6열, 동일 | D1 → equal=true |
| wagtaildocs_document | 0 | 0 | 8열, 동일 | D1 → equal=true |
| wagtailforms_formsubmission | 1 | 1 | 4열, 동일 | D1 → equal=true |
| wagtailimages_image | 37 | 37 | 14열, 동일 | D1 → equal=true |
| wagtailimages_rendition | 46 | 46 | 7열, 동일 | D1 → equal=true |
| wagtailredirects_redirect | 0 | 0 | 9열, 동일 | D1 → equal=true |
| wagtailsearch_query → wagtailsearchpromotions_query | 4 | 4 | 2열, 동일 | D1 → equal=true |
| wagtailsearch_querydailyhits → wagtailsearchpromotions_querydailyhits | 4 | 4 | 3열, 동일 | D1 → equal=true |
| wagtailsearchpromotions_searchpromotion | 0 | 0 | 5열, 동일 | D1 → equal=true |

</details>

| 형식·저장 위치 변경 | 원본 | 현재 | 유저 결과 차이 |
| --- | --- | --- | --- |
| StreamField 본문 7테이블·27건 | TEXT, JSON_VALID 제약 없음 | JSONField의 JSON_VALID 제약 있음; 본문 원문 27건 동일 | 저장 제약 변경. 본문 글·링크 요약 차이 없음(T1/T2·S1/S2) |
| 문의 form_data 1건 | TEXT, JSON_VALID 제약 없음 | JSON 제약 있음; id/form_data/submit_time/page_id 원문 동일 | 저장 형식 변경. 조회·CSV도 동일(E10) |
| 검색어·일별 횟수 | wagtailsearch_query / querydailyhits | wagtailsearchpromotions_query / querydailyhits | 테이블 이동. 4개/4개 ID와 값 보존, 유저 기록 차이 없음 |
| 마이그레이션/검색 내부 자료 | 이전 이력·인덱스 구조 | 새 이력 66개·현행 검색 엔진 | 내부 자료 변경. 지정 검색어의 글·순서는 동일 |

삭제된 테이블도 원본 건수를 확인했다. `wagtailsearch_query` 4건과 `wagtailsearch_querydailyhits` 4건은 새 테이블과 내용까지 대응했다. 그 외 삭제된 `wagtailcore_pagerevision`, `wagtaildocs_uploadeddocument`, `wagtailimages_uploadedimage`는 이전 백업에서 모두 0건이었다. 이번 확인에서 새로 내보내거나 복원하지 않았다. 이전 작업의 내보내기·복원 결과는 백업의 `legacy-search.json`, `search-restore.json`(추가 삽입 0건), `manifest.json`을 읽어 현재 값과 대조했다.

## 5. 커밋·태그와 이번 확인의 변경 범위

| 항목 | 원본/기준 | 현재 | 명령·출력 |
| --- | --- | --- | --- |
| 앱 원본 태그 | legacy-start | e6ce35a651f0db50841713cae149db1809024bd4 유지 | G1: git rev-parse legacy-start^{} |
| 기대값 기준 | baseline-expected | 4e71abec1e5dedb313964a0d662d75ae62fea99b 유지 | G1: git rev-parse baseline-expected^{} |
| 버그 검출·재검증 기준 | baseline-verified | b1ab6a184fe52a27b100929703a13515f6a0b85e 유지 | G1: git rev-parse baseline-verified^{} |
| 업그레이드 커밋 | 기준선 이후 변경 | da10bb282ce8bcac4d7208764c63f84b8fb62278 | G1: git show --no-patch --format=%H%n%s%n%cI HEAD → Wagtail 8.1 · Django 6 · Python 3.12로 업그레이드 |
| 업그레이드 태그 | 해당 없음 | upgrade-verified → 같은 da10bb2, 주석 태그 | G1: git cat-file -t upgrade-verified → tag; rev-parse upgrade-verified^{} = HEAD |
| 업그레이드 파일 | 기준선 | 52개 변경 파일 | G1: git diff --name-only baseline-verified HEAD → 52행 |
| 공개 템플릿 | 원본 | 기존 공개 템플릿은 includes/head.html만 변경; 관리자 템플릿 2개 추가 | git diff --name-only legacy-start HEAD -- bakerydemo/templates/ → 해당 3개 |
| DB·백업·가상환경 추적 | Git 무시 대상 | 커밋에 없음 | git ls-files -- bakerydemodb data/ .venv/ .venv312/ → 출력 없음 |
| 검증 시작 작업 트리 | 깨끗함 | 보고서 작성 전까지 깨끗함 | G1: git status --porcelain=v1 → 출력 없음. 작성 후는 아래 최종 보호 검사 |

이번 요청은 확인·보고만이므로 새 커밋·태그를 만들지 않았다. 이 보고서를 커밋하거나 위의 차이를 수용하는 판단은 사용자 몫이다.

## 실행 명령과 출력의 식별표

표에서 쓴 명령 ID를 아래에 모았다. 여러 행이 하나의 전체 테스트 명령 출력을 공유한다. “개별 테스트를 50번 따로 실행했다”는 뜻이 아니다. 읽기 전용 보조 Python은 저장소 밖 임시 디렉터리에서 실행했고, 보고서 밖의 새 파일을 저장소에 남기지 않았다.

### V1·V2 / V3·V4

V1은 원본 임시 디렉터리에서 원본 `.venv/bin/python -B -c <아래 코드>`, V2는 저장소에서 `.venv312/bin/python -B -c <같은 코드>`를 실행했다. 실제 출력 값은 §1 표와 같다.

```python
import importlib.metadata as m,json,sys,sqlite3,re; names=['Django','wagtail','django-debug-toolbar','Pillow','Willow','django-modelcluster','django-taggit','djangorestframework','modelsearch','wagtailfontawesome']; norm=lambda s:re.sub('[-_.]+','-',s).lower(); packages={norm(d.metadata['Name']):d.version for d in m.distributions()}; print(json.dumps({'Python':sys.version.split()[0],'SQLite':sqlite3.sqlite_version,**{name:packages.get(norm(name)) for name in names}}))
```

```sh
../.tools/python/cpython-3.12.16-macos-x86_64-none/bin/python3.12 -B ../setup/kituv.py pip check --python .venv312/bin/python
# V3 출력: Checked 41 packages … All installed packages are compatible

# V4: 원본 임시 작업 디렉터리와 현재 저장소에서 각각 실행
<각 환경의 python> -B -c "from bakerydemo.settings import production"
# 둘 다: ModuleNotFoundError: No module named 'dj_database_url' (종료 1)
```

### T1·T2 / I1

실제 임시 원본 경로는 `/var/folders/7b/glvcz93s1c77h6v_wr4ygc780000gn/T/bakerydemo-report-jc6us3ct/legacy`였다. `git archive baseline-verified` 출력만 그 디렉터리에 풀었다. 캡처 모드는 켜지 않았고 `BAKERY_EXPECTED_DIR`도 지정하지 않았다.

```sh
# T1: 작업 디렉터리는 위 임시 원본
/Users/gimjin-yeong/git6/lab/modernize/bakerydemo/.venv/bin/python -B /var/folders/7b/glvcz93s1c77h6v_wr4ygc780000gn/T/bakerydemo-report-jc6us3ct/legacy/manage.py test tests --verbosity 2 --noinput --settings=bakerydemo.settings.dev
# Ran 49 tests in 26.328s
# OK (skipped=3)

# T2: 작업 디렉터리는 현재 저장소
/Users/gimjin-yeong/git6/lab/modernize/bakerydemo/.venv312/bin/python -B /Users/gimjin-yeong/git6/lab/modernize/bakerydemo/manage.py test tests --verbosity 2 --noinput --settings=bakerydemo.settings.dev
# Ran 49 tests in 24.709s
# OK (skipped=3)

# I1: 고정 뒤 바뀌지 않았는지
git diff --exit-code baseline-expected -- tests/
git diff --exit-code baseline-expected -- tests/expected/
# 둘 다 빈 출력, 종료 0
```

I1에서 원본 임시 사본과 현재의 `tests/test_*.py`를 `ast.parse`하여 클래스별 `test_` 메서드·`self.check()`의 JSON ID·skip 데코레이터를 수집했다. verbose 실행 출력의 테스트 ID/결과와도 대조했다. 출력: `tests_before=49 tests_after=49 removed_tests=0 changed_skip_definitions=0 expected_json=46`; 재대조 출력: `INVENTORY_EQUAL True; SKIPS_EQUAL True; REMOVED 0; NEW_SKIPS 0`. JSON 최상위 키/데이터 자체가 고정된 파일과 바이트 동일하므로 시나리오를 줄여 통과시킨 변화도 없다.

### C1·C2·C3

```sh
.venv312/bin/python -B manage.py check --settings=bakerydemo.settings.dev
# System check identified no issues (0 silenced).
.venv312/bin/python -B manage.py makemigrations --check --dry-run --settings=bakerydemo.settings.dev
# No changes detected
.venv312/bin/python -B manage.py showmigrations --plan --settings=bakerydemo.settings.dev
# 적용 [X] 214개, 미적용 [ ] 0개
```

`MigrationLoader(connection)`에서도 `graph_nodes=214 applied_in_graph=214 pending=0 history_rows=251 history_outside_graph=37`을 확인했다. squash 교체 마이그레이션은 `wagtailcore.0001_squashed_0016_change_page_url_path_to_text_field`, `wagtailimages.0001_squashed_0021`다.

### S1·S2·S3·S4 / P1

S1/S2는 아래 probe를 임시 디렉터리에 두고 각각 원본/현재 Python으로 실행했다. DB는 `sqlite3.Connection.backup()`으로 이전 백업/현재 DB에서 각각 새 사본을 만들고, 미디어는 이전 백업에서 별도 디렉터리에 복사했다. `AUDIT_DB`, `AUDIT_MEDIA`, `AUDIT_OUTPUT`은 그 임시 사본/출력 경로다. 두 명령 모두 종료 0이었다.

```sh
# 작업 디렉터리: 원본 임시 사본 / 현재 저장소
AUDIT_DB=<임시DB> AUDIT_MEDIA=<임시미디어> AUDIT_OUTPUT=<임시JSON> <각 환경 python> -B <임시 probe.py>
# 원본·현재 모두 PUBLIC 30 ALL_200 True
# 원본·현재 모두 RESOURCES 180 ALL_200 True
# 원본·현재 모두 ADMIN 12 ALL_200 True
# 비교 출력: public differences=[]; extra differences=[]; api differences=[]
```

<details><summary>S1/S2에서 실제 실행한 probe 코드</summary>

```python
import hashlib
import json
import os
from pathlib import Path
import re
import sys
from urllib.parse import urljoin, urlsplit
from unittest import mock
sys.path.insert(0, os.getcwd())
os.environ['DJANGO_SETTINGS_MODULE']='bakerydemo.settings.dev'
from django.conf import settings
settings.DATABASES={'default':{'ENGINE':'django.db.backends.sqlite3','NAME':os.environ['AUDIT_DB']}}
settings.MEDIA_ROOT=os.environ['AUDIT_MEDIA']
settings.ALLOWED_HOSTS=['testserver','127.0.0.1','localhost']
settings.DEBUG=True
import django
django.setup()
from django.contrib.auth import get_user_model
from django.db import connection
from django.test import Client, override_settings
from django.urls import reverse
from tests.support import Page, FROZEN, frozen_at, html, screen, text_of, links, nav_primary, nav_breadcrumb, main
from bakerydemo.base.models import HomePage
from bakerydemo.base import wagtail_hooks
from wagtail.snippets.models import get_snippet_models
from wagtail.images import get_image_model

assert Path(connection.settings_dict['NAME']).resolve()==Path(os.environ['AUDIT_DB']).resolve()
output={'public':{},'extra':{},'api':{},'resources':{},'admin':{},'userbar':{}}
client=Client()
resources=set()
urls=[]
for page in Page.objects.live().filter(depth__gt=1).order_by('path'):
    urls.append(page.url_path[len('/home'):])
assert len(urls)==30

def inspect_response(resp):
    doc=html(resp)
    resources.update(tag['src'] for tag in doc.find_all(['img','script'],src=True) if tag['src'].startswith('/'))
    resources.update(tag['href'] for tag in doc.find_all('link',href=True) if tag['href'].startswith('/'))
    for tag in doc.find_all(style=True):
        resources.update(url for url in re.findall(r"url\(['\"]?([^'\")]+)['\"]?\)",tag.get('style','')) if url.startswith('/'))
    result=screen(resp)
    meta=doc.find('meta',attrs={'name':'description'})
    result.update({'body_class':(doc.body.get('class') or []) if doc.body else [],'meta_description':meta.get('content') if meta else None,'menu':links(nav_primary(doc)),'breadcrumbs':links(nav_breadcrumb(doc)),'footer_text':text_of(doc.find('footer')),'footer_links':links(doc.find('footer'))})
    return result
with frozen_at(FROZEN):
    for url in urls:
        response=client.get(url)
        output['public'][url]=inspect_response(response)
    for url in ['/blog/tags/yeast/','/blog/tags/baking/','/blog/tags/','/blog/tags/nope/','/search/','/search/?q=bread','/search/?q=qqqxxxnothing','/search?q=bread']:
        response=client.get(url)
        output['extra'][url]={'screen':inspect_response(response),'location':response.get('Location')}
    for url in ['/api/v2/pages/','/api/v2/pages/62/','/api/v2/pages/?search=bread','/api/v2/pages/find/?html_path=/blog/','/api/v2/images/','/api/v2/documents/']:
        response=client.get(url)
        try: payload=json.loads(response.content)
        except ValueError: payload=None
        output['api'][url]={'status':response.status_code,'location':response.get('Location'),'json':payload}
    with override_settings(DEBUG=False):
        output['extra']['404']=inspect_response(client.get('/nonexistent/'))
        error_client=Client(raise_request_exception=False)
        with mock.patch.object(HomePage,'serve',side_effect=RuntimeError('audit-only failure on copied DB')):
            output['extra']['500']=inspect_response(error_client.get('/'))
    for image in get_image_model().objects.all(): resources.add(image.file.url)
    css_urls=[url for url in resources if urlsplit(url).path.endswith('.css')]
    for url in css_urls:
        response=client.get(url)
        body=b''.join(response.streaming_content) if response.streaming else response.content
        response.close()
        if response.status_code==200:
            for relative in re.findall(r'url\([\'\"]?([^\'\")]+)',body.decode('utf-8','replace')):
                absolute=urljoin(url,relative)
                if absolute.startswith('/'):
                    resources.add(urlsplit(absolute).path)
    for url in sorted(resources):
        response=client.get(url)
        body=b''.join(response.streaming_content) if response.streaming else response.content
        response.close()
        output['resources'][url]={'status':response.status_code,'bytes':len(body),'sha256':hashlib.sha256(body).hexdigest()}
    user=get_user_model().objects.filter(is_superuser=True).first()
    assert user is not None
    client.force_login(user)
    response=client.get('/about/')
    doc=html(response)
    template=doc.find('template',id='wagtail-userbar-template')
    fallback=doc.find('noscript')
    userbar=doc.find(attrs={'data-wagtail-userbar':True})
    output['userbar']={'component':doc.find('wagtail-userbar') is not None,'template':template is not None,'noscript':fallback is not None,'relative_admin_links':[{'text':' '.join(a.get_text(' ').split()),'href':a.get('href')} for a in doc.find_all('a',href=True) if a['href'].startswith('/admin/')],'buttons':[{'text':' '.join(str(s) for s in b.find_all(string=True)).strip(),'aria_label':b.get('aria-label')} for b in (userbar.find_all('button') if userbar else [])]}
    output['userbar']['template_links']=[{'text':' '.join(str(s) for s in a.find_all(string=True)).strip(),'href':a.get('href')} for a in template.find_all('a',href=True)] if template else []
    for slug in ['home','anpan','new-york','wild-yeast','gallery','contact-us','about']:
        page=Page.objects.get(slug=slug)
        url=reverse('wagtailadmin_pages:edit',args=[page.pk])
        response=client.get(url)
        output['admin']['edit '+slug]={'url':url,'status':response.status_code}
    for cls_name in ['BreadIngredientAdmin','BreadTypeAdmin','BreadCountryAdmin','PeopleModelAdmin','FooterTextAdmin']:
        cls=getattr(wagtail_hooks,cls_name)
        if hasattr(cls,'get_url_name'):
            viewset=cls.model.snippet_viewset
            url=reverse(viewset.get_url_name('list'))
        else:
            url=cls().url_helper.index_url
        response=client.get(url)
        doc=html(response)
        output['admin']['snippet '+cls.model._meta.label]={'url':url,'status':response.status_code,'h1':[text_of(tag) for tag in doc.find_all('h1')],'table_headers':[[text_of(cell) for cell in table.find_all('th')] for table in doc.find_all('table')]}
Path(os.environ['AUDIT_OUTPUT']).write_text(json.dumps(output,ensure_ascii=False,indent=2)+'\n')
print('PUBLIC',len(output['public']),'ALL_200',all(item['status']==200 for item in output['public'].values()))
print('RESOURCES',len(output['resources']),'ALL_200',all(item['status']==200 for item in output['resources'].values()))
print('ADMIN',len(output['admin']),'ALL_200',all(item['status']==200 for item in output['admin'].values()))
print('USERBAR',json.dumps(output['userbar'],ensure_ascii=False))
connection.close()
```

</details>

S3은 `.venv/lib/python3.10/site-packages/wagtailfontawesome/static/wagtailfontawesome/` 아래 자원과 `bakerydemo/static/wagtailfontawesome/`의 상대 경로별 `read_bytes()`를 비교했다. 출력: `Font Awesome 10 files byte-identical`. S4는 S2와 같은 임시 DB에 관리자로 로그인하여 S1의 옛 스니펫 주소를 `client.get()`한 결과다. §3의 다섯 주소 모두 현재 `404`, `Location=null`이었다.

P1은 S1/S2의 자원 응답 SHA-256을 비교한 뒤, 달라진 미디어 38개를 아래와 같이 읽었다. `same size=true`, `pixel_difference_count>0`가 38개 모두 참이었다. 파일을 다시 저장하거나 편집하지 않았다.

```python
from PIL import Image, ImageChops, ImageStat
with Image.open(old_path) as image:
    before = image.convert("RGB")
with Image.open(new_path) as image:
    after = image.convert("RGB")
assert before.size == after.size
diff = ImageChops.difference(before, after)
changed = sum(pixel != (0, 0, 0) for pixel in diff.getdata())
mean_abs_rgb_difference = sum(ImageStat.Stat(diff).mean) / 3
# generated_image_changes=38; pixel_changed_images=38
```

### D1·D2·D3

D1에서 아래 코드를 실제 DB와 백업에 읽기 전용으로 실행해 다시 확인했다. 비교할 열은 백업 당시의 `data-verification.json`에서 가져왔으며 §4의 34개 표에 대응한다. 이 재확인은 JSON을 변환하지 않고 SQL에서 읽힌 기존 열 값을 그대로 비교한다.

```python
import json
import sqlite3
from pathlib import Path
backup = Path("data/backups/20261214-200446/bakerydemodb").resolve()
current = Path("bakerydemodb").resolve()
spec = json.loads((backup.parent / "data-verification.json").read_text())
connections = [sqlite3.connect(p.as_uri() + "?mode=ro", uri=True) for p in (backup, current)]
for connection in connections:
    connection.execute("PRAGMA query_only=ON")
    print("integrity_check=", connection.execute("PRAGMA integrity_check").fetchone()[0],
          "foreign_key_check=", len(connection.execute("PRAGMA foreign_key_check").fetchall()))
equal = []
for label, item in spec.items():
    old_table, new_table = (label.split(" -> ") if " -> " in label else (label, label))
    columns = ", ".join('"' + column + '"' for column in item["compared_columns"])
    old_rows = connections[0].execute(f'SELECT {columns} FROM "{old_table}"').fetchall()
    new_rows = connections[1].execute(f'SELECT {columns} FROM "{new_table}"').fetchall()
    equal.append(old_rows == new_rows and len(old_rows) == item["before"] == item["after"] == len(new_rows))
print("compared=", len(equal), "equal=", sum(equal), "different=", len(equal)-sum(equal))
old_hits = connections[0].execute(
    "SELECT id, query_id, date, hits FROM wagtailsearch_querydailyhits ORDER BY id").fetchall()
new_hits = connections[1].execute(
    "SELECT id, query_id, date, hits FROM wagtailsearchpromotions_querydailyhits ORDER BY id").fetchall()
print("daily_hit_ids_and_values_equal=", old_hits == new_hits, "rows=", len(old_hits))
assert all(equal) and old_hits == new_hits
for connection in connections:
    connection.close()
```

출력: 원본·현재 각각 `integrity_check= ok foreign_key_check= 0`; `compared= 34 equal= 34 different= 0`; `daily_hit_ids_and_values_equal= True rows= 4`.

D2는 백업의 `media-hashes.json`과 현재 미디어의 상대 경로 집합 및 각 파일 SHA-256을 다음 명령으로 비교했다.

```sh
python3 - <<'PY'
import hashlib, json
from pathlib import Path
base = Path('data/backups/20261214-200446')
before = json.loads((base / 'media-hashes.json').read_text())
after = {str(p.relative_to('bakerydemo/media')): hashlib.sha256(p.read_bytes()).hexdigest()
         for p in Path('bakerydemo/media').rglob('*') if p.is_file()}
print('before=', len(before), 'after=', len(after), 'same=', before == after)
assert before == after
PY
# before= 86 after= 86 same= True
```

D3는 이전 `permission_type`의 `edit→change_page` 등을 새 권한 코드에 대응시켜 비교했다. 아래 SQL은 그룹 이름·콘텐츠 유형·권한 코드를 연결해 권한 ID 변경에 영향을 받지 않는다.

```python
import sqlite3
from pathlib import Path
paths = (Path('data/backups/20261214-200446/bakerydemodb'), Path('bakerydemodb'))
old, new = [sqlite3.connect(p.resolve().as_uri() + '?mode=ro', uri=True) for p in paths]
for connection in (old, new):
    connection.execute('PRAGMA query_only=ON')
group_sql = '''SELECT g.name,c.app_label,c.model,p.codename
FROM auth_group_permissions gp JOIN auth_group g ON g.id=gp.group_id
JOIN auth_permission p ON p.id=gp.permission_id
JOIN django_content_type c ON c.id=p.content_type_id'''
a, b = set(old.execute(group_sql)), set(new.execute(group_sql))
print('group_permissions_before=', len(a), 'after=', len(b),
      'removed=', sorted(a-b), 'added=', sorted(b-a))
legacy_sql = '''SELECT g.name,gpp.page_id,gpp.permission_type
FROM wagtailcore_grouppagepermission gpp JOIN auth_group g ON g.id=gpp.group_id'''
current_sql = '''SELECT g.name,gpp.page_id,p.codename
FROM wagtailcore_grouppagepermission gpp JOIN auth_group g ON g.id=gpp.group_id
JOIN auth_permission p ON p.id=gpp.permission_id'''
names = {'add':'add_page','edit':'change_page','publish':'publish_page',
         'lock':'lock_page','unlock':'unlock_page'}
a = {(group,page,names[kind]) for group,page,kind in old.execute(legacy_sql)}
b = set(new.execute(current_sql))
print('page_permissions_before=', len(a), 'after=', len(b), 'equal=', a == b)
assert a == b
old.close(); new.close()
```

출력: `group_permissions_before= 14 after= 14 removed= [] added= []`; `page_permissions_before= 7 after= 7 equal= True`.

### G1 / 보호 검사

```sh
git show --no-patch --format='%H%n%s%n%cI' HEAD
git cat-file -t upgrade-verified
git rev-parse HEAD
git rev-parse 'upgrade-verified^{}'
git rev-parse 'legacy-start^{}'
git rev-parse 'baseline-expected^{}'
git rev-parse 'baseline-verified^{}'
git diff --name-only baseline-verified HEAD
git diff --name-only legacy-start HEAD -- bakerydemo/templates/
git ls-files -- bakerydemodb data/ .venv/ .venv312/
git status --porcelain=v1
```

| 이번 확인 전후 보호 대상 | 출력 | 판정 |
| --- | --- | --- |
| 기존 추적 파일 + 원본 .venv + 기존 미디어 + 실제 DB | 12,646개 파일 SHA-256 변경 0 | 보고서 외 기존 파일을 바꾸지 않음 |
| 실제 DB SHA-256 | d85276a66f061a7e8de3e77f38e19c12ebb28c0b3dd5220b466ec1e9c4a1029b (전후 동일) | 테스트·HTTP probe가 실제 DB를 쓰지 않음 |
| HEAD·기존 태그 | HEAD=da10bb2, 기존 refs 유지 | 새 커밋·태그 없음 |
| 최종 git status --porcelain=v1 | ?? notes/report.md | 보고서 한 파일만 새로 생김 |
