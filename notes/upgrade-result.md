# Wagtail 8.1 · Django 6 · Python 3.12 업그레이드 결과

이 문서는 DB 사본 검증 단계의 결과다. 이후 실제 DB 적용 결과는 [db-upgrade-result.md](db-upgrade-result.md)에 기록했다.

목표 버전을 새 `.venv312`에 설치하고, 기존 SQLite DB의 사본을 직접 마이그레이션했다. 테스트와 기대값을 변경하지 않고 실행 대상 46개가 모두 통과했다. 운영 3개는 기존대로 건너뛴다.

- 작업일: 2026-12-14. 출발 커밋: `b1ab6a1` (`baseline-verified`). 이 문서는 커밋·태그 생성 전의 사본 검증을 기록한다.
- Python: `../.tools/python/cpython-3.12.16-macos-x86_64-none/bin/python3.12`로 `.venv312` 생성.
- 설치: 키트 `kituv.py`의 기준일 `2026-12-05T00:00:00Z`를 적용. 중간 Wagtail 버전을 설치하지 않았다.

## 실제 설치 버전

| 항목 | 버전 |
|---|---|
| Python | 3.12.16 |
| SQLite | 3.54.1 |
| Django | 6.0.11 |
| wagtail | 8.1 |
| django-debug-toolbar | 8.0.0 |
| Pillow | 13.0.0 |
| Willow | 1.12.0 |
| modelsearch | 1.3.2 |
| django-modelcluster | 6.5.1 |
| django-taggit | 6.1.0 |
| djangorestframework | 3.18.3 |

배포 메타데이터의 `wagtail 8.1`은 요구한 `8.1.0`과 같은 버전 표기다.

## 검증 결과

| 확인 | 결과 | 근거 |
|---|---|---|
| 기능 테스트 | `Ran 49 tests in 17.463s` · `OK (skipped=3)` | `data/upgrade/tests.log` |
| 의존성 | `All installed packages are compatible` | 키트 `pip check --python .venv312/bin/python` |
| Django 점검 | `System check identified no issues (0 silenced).` | 기능 테스트의 시스템 점검 |
| 모델·마이그레이션 일치 | `No changes detected` | `makemigrations --check --dry-run` |
| 기존 DB 사본 | 214개 마이그레이션 적용, 미적용 0개 | `migrate.log`, `migrations-plan.log` |
| 이전 데이터 | 24개 테이블·항목 비교 모두 동일, 검색어 4·일별 횟수 4·기존 문의 1 보존 | `data-check.json` |
| 빈 DB | migrate·load_initial_data 성공 | `empty-migrate.log`, `empty-load.log` |
| HTTP 확인 | 공개 페이지 30·관리자 편집 7·스니펫 목록 5, 총 42개 모두 200 | `http-check.json` |
| 정적 파일 수집 | 사본 경로로 339개 수집 | `collectstatic.log` |
| 원본 보존 | 12,407개 파일 해시 동일, 추가·누락 0개 | `protected-before.json`, `protected-after.json` |
| 테스트·기대값 보존 | `git diff --stat baseline-expected -- tests/` 빈 출력 | Git 비교 및 보호 파일 해시 |
| 원본 태그·커밋 | `legacy-start=e6ce35a`, HEAD=`b1ab6a1` 유지 | Git 참조 비교 |

상세 실행 로그와 데이터 사본은 Git이 무시하는 `data/upgrade/`에 있다. 실제 `bakerydemodb`, 원본 `.venv`, 업로드 원본과 `tests/`는 그대로다. 테스트는 캡처 모드가 아닌 `tests/expected/` 비교 모드로 실행했다.

## 직접 이전과 동작 보존

- 기존 마이그레이션의 StreamField를 현행 JSON 클래스로 바로 바꾸면 DB의 TEXT 상태가 사라진다. `LegacyStreamField`로 이전 상태를 유지하고, 빈 문자열은 빈 스트림으로 정규화한 뒤 새 마이그레이션에서 JSON 필드로 변경한다.
- Wagtail의 옛 Query 삭제 전에 새 검색어·일별 횟수 테이블로 복사한다. 기존 추천 FK가 새 테이블을 참조한 뒤 옛 테이블을 삭제하도록 마이그레이션 순서를 지정했다.
- 예제 데이터의 영어 locale과 권한 자연키를 명시하고, 문의의 JSON 문자열을 JSON 객체로 바꿨다. 내용·권한의 의미는 유지한다.
- 원본 SQLite 검색은 전체 FTS 인덱스의 ID를 페이지 ID로 사용한다. 이미지와 페이지 ID의 충돌로 bread 검색에 Bagel이 포함되는 원본 동작도 보존했다. 요청한 결과 순서도 유지한다.
- API find의 불필요한 마지막 물음표를 제거하고, APPEND_SLASH가 설정된 리다이렉트보다 먼저 적용되도록 했다.
- 현행 유저바는 유지하면서 JavaScript 없는 경우에도 기존 편집 링크를 제공한다. 문의 데이터 표가 보조 키보드 도움말보다 먼저 나오도록 관리자 템플릿을 조정했다.

## 사본으로 실행하기

모든 명령은 저장소 루트에서 새 Python과 사본 설정을 사용한다. 기본 dev 설정의 실제 DB를 마이그레이션하는 명령은 이번에 실행하지 않았다.

```sh
.venv312/bin/python manage.py migrate --settings=bakerydemo.settings.upgrade
.venv312/bin/python manage.py test --settings=bakerydemo.settings.upgrade
.venv312/bin/python manage.py runserver 8040 --settings=bakerydemo.settings.upgrade
```

- 검증 DB: `data/upgrade/bakerydemodb`. 빈 DB: `data/upgrade/empty.sqlite3`.
- 검증 미디어·수집 정적 파일: `data/upgrade/media`, `data/upgrade/static`.
- 실제 DB 적용, 운영 ES·S3/GCS·메일, 운영 Docker 이미지 빌드는 완료 범위에 포함하지 않는다. Dockerfile은 Python 표기만 갱신했다.
- A14(운영 정적·이미지), D06(운영 ES), E12(운영 메일)는 기존 미검증 항목이다.

## 변경 파일

총 51개 파일. 원본 코드 변경과 새 파일을 포함하며, 가상환경·DB·실행 로그는 제외한다.

| 파일 | 변경 |
|---|---|
| `Dockerfile` | Python 이미지를 3.12로 변경. 운영 이미지 빌드는 범위 밖 |
| `bakerydemo/api.py` | find 응답의 불필요한 마지막 ? 제거 |
| `bakerydemo/base/blocks.py` | 블록 import 경로 변경 |
| `bakerydemo/base/fixtures/bakerydemo.json` | 검색 모델 라벨·페이지 locale·페이지 권한·문의 JSON 형식 변환 |
| `bakerydemo/base/management/commands/load_initial_data.py` | Wagtail 모델 import 경로 변경 |
| `bakerydemo/base/migration_fields.py` | 과거 TEXT StreamField 상태와 JSON 변환 전 정규화 |
| `bakerydemo/base/migrations/0001_initial.py` | 기존 마이그레이션 import 갱신, 과거 TEXT 필드 상태 유지 |
| `bakerydemo/base/migrations/0002_auto_20170329_0055.py` | 기존 마이그레이션 import 갱신, 과거 TEXT 필드 상태 유지 |
| `bakerydemo/base/migrations/0007_preserve_legacy_search_queries.py` | 옛 검색 테이블 삭제 전 Query·일별 횟수 복사 |
| `bakerydemo/base/migrations/0008_finish_legacy_search_transition.py` | 추천 FK 전환 후 옛 검색 테이블 삭제를 보장 |
| `bakerydemo/base/migrations/0009_alter_formfield_choices_and_more.py` | 기본 페이지 본문 JSON 전환과 현행 폼 필드 정의 반영 |
| `bakerydemo/base/models.py` | 현행 Wagtail import·FieldPanel·스니펫 등록 호환 |
| `bakerydemo/base/templatetags/bakery_admin.py` | JS 없는 유저바의 동일 사이트 관리자 링크 |
| `bakerydemo/base/templatetags/navigation_tags.py` | Wagtail 모델 import 경로 변경 |
| `bakerydemo/base/wagtail_hooks.py` | ModelAdmin 그룹을 SnippetViewSet 그룹으로 전환 |
| `bakerydemo/blog/migrations/0001_initial.py` | 기존 마이그레이션 import 갱신, 과거 TEXT 필드 상태 유지 |
| `bakerydemo/blog/migrations/0003_auto_20170329_0055.py` | 기존 마이그레이션 import 갱신, 과거 TEXT 필드 상태 유지 |
| `bakerydemo/blog/migrations/0004_alter_blogpage_body_alter_blogpagetag_tag.py` | 블로그 본문 JSON 전환과 taggit 필드 정의 반영 |
| `bakerydemo/blog/models.py` | 현행 Wagtail import·FieldPanel·스니펫 등록 호환 |
| `bakerydemo/breads/migrations/0001_initial.py` | 기존 마이그레이션 import 갱신, 과거 TEXT 필드 상태 유지 |
| `bakerydemo/breads/migrations/0003_auto_20170329_0055.py` | 기존 마이그레이션 import 갱신, 과거 TEXT 필드 상태 유지 |
| `bakerydemo/breads/migrations/0004_alter_breadpage_body.py` | 빵 본문 JSON 전환 |
| `bakerydemo/breads/models.py` | 현행 Wagtail import·FieldPanel·스니펫 등록 호환 |
| `bakerydemo/locations/migrations/0001_initial.py` | 기존 마이그레이션 import 갱신, 과거 TEXT 필드 상태 유지 |
| `bakerydemo/locations/migrations/0003_auto_20170329_0055.py` | 기존 마이그레이션 import 갱신, 과거 TEXT 필드 상태 유지 |
| `bakerydemo/locations/migrations/0005_alter_locationpage_body.py` | 지점 본문 JSON 전환 |
| `bakerydemo/locations/models.py` | 현행 Wagtail import·FieldPanel·스니펫 등록 호환 |
| `bakerydemo/search/backends.py` | DB 종류에 따라 검색 백엔드 선택 |
| `bakerydemo/search/sqlite.py` | 원본 SQLite 검색의 ID 처리와 결과 순서 유지 |
| `bakerydemo/search/views.py` | Page·검색어 Query import 경로 변경 |
| `bakerydemo/settings/base.py` | 삭제된 앱·설정 정리, 검색·리다이렉트 호환 설정 |
| `bakerydemo/settings/dev.py` | WAGTAILADMIN_BASE_URL로 변경 |
| `bakerydemo/settings/upgrade.py` | DB·미디어·정적 파일 수집의 사본 전용 설정 |
| `bakerydemo/static/wagtailfontawesome/css/fontawesome.css` | 원본 패키지와 동일한 Font Awesome 4.7.0 정적 자원 |
| `bakerydemo/static/wagtailfontawesome/css/fontawesome.css.gz` | 원본 패키지와 동일한 Font Awesome 4.7.0 정적 자원 |
| `bakerydemo/static/wagtailfontawesome/css/wagtailfontawesome.css` | 원본 패키지와 동일한 Font Awesome 4.7.0 정적 자원 |
| `bakerydemo/static/wagtailfontawesome/css/wagtailfontawesome.css.gz` | 원본 패키지와 동일한 Font Awesome 4.7.0 정적 자원 |
| `bakerydemo/static/wagtailfontawesome/fonts/FontAwesome.otf` | 원본 패키지와 동일한 Font Awesome 4.7.0 정적 자원 |
| `bakerydemo/static/wagtailfontawesome/fonts/fontawesome-webfont.eot` | 원본 패키지와 동일한 Font Awesome 4.7.0 정적 자원 |
| `bakerydemo/static/wagtailfontawesome/fonts/fontawesome-webfont.svg` | 원본 패키지와 동일한 Font Awesome 4.7.0 정적 자원 |
| `bakerydemo/static/wagtailfontawesome/fonts/fontawesome-webfont.ttf` | 원본 패키지와 동일한 Font Awesome 4.7.0 정적 자원 |
| `bakerydemo/static/wagtailfontawesome/fonts/fontawesome-webfont.woff` | 원본 패키지와 동일한 Font Awesome 4.7.0 정적 자원 |
| `bakerydemo/static/wagtailfontawesome/fonts/fontawesome-webfont.woff2` | 원본 패키지와 동일한 Font Awesome 4.7.0 정적 자원 |
| `bakerydemo/templates/includes/head.html` | 패키지 태그 대신 동일한 로컬 Font Awesome CSS 연결 |
| `bakerydemo/templates/wagtailadmin/base.html` | 본문 데이터 표 다음에 키보드 도움말 배치 |
| `bakerydemo/templates/wagtailadmin/userbar/base.html` | 현행 유저바 유지, JavaScript 없는 편집 링크 fallback 추가 |
| `bakerydemo/urls.py` | Wagtail URL import 경로 변경 |
| `harness/CONTRACT.md` | 승인 범위와 직접 데이터 이전·호환 파일 목록 반영 |
| `notes/upgrade-result.md` | 실제 설치 버전·검증 결과·전체 변경 파일 기록 |
| `requirements/base.txt` | Django 6.0.x·Wagtail 8.1·toolbar 8.0.x·Pillow 설치 범위, wagtailfontawesome 제거 |
| `runtime.txt` | Python 3.12.16 표기 |
