# 실제 DB 업그레이드 결과

사용자 승인에 따라 실제 `bakerydemodb`를 Wagtail 8.1 · Django 6 환경으로 마이그레이션했다. 기존 기능 테스트와 기대값은 수정하지 않았다.

- 작업 완료: 2026-12-14T20:10:05.456372+09:00
- 실제 환경: `.venv312` — Python 3.12.16, Django 6.0.11, Wagtail 8.1.0(설치 메타데이터 표기 `8.1`).
- 설정: `bakerydemo.settings.dev`. `DATABASES['default']['NAME']`이 실제 DB의 절대 경로인지 확인했다.
- 이 저장소의 서버는 실행 중이지 않았다. 다른 저장소의 서버는 그대로 두었고, 이 저장소 서버는 시작하지 않았다.
- 원본 `.venv`, `legacy-start`, `tests/**`를 보존했다. 검증의 출발 커밋은 `b1ab6a1`이며, 사용자 요청에 따라 최종 업그레이드 기준을 `upgrade-verified` 태그로 표시한다.

## 백업

백업과 상세 기록: `data/backups/20261214-200446/` (Git 무시 경로).

| 파일 | 내용 |
|---|---|
| `bakerydemodb` | SQLite backup API로 만든 이전 DB. 무결성·외래키 검사 통과 |
| `media/` | 업로드 파일 86개. 원본과 SHA-256 대조 통과 |
| `legacy-search.json` | 삭제 전 검색어·일별 횟수·추천 결과 내보내기 |
| `records-before.json` | 이전 테이블 데이터 비교용 기록. 비공개 데이터가 있어 Git에 넣지 않음 |
| `counts-before.json`, `counts-after.json` | 전후 수치 |
| `manifest.json` | 버전·단계·검증 요약·DB 해시 |

이전 실제 DB SHA-256: `7cc46605ae74896175678792aeff5cb6cb5961f1e0da8a9eac3bd420e222de8c`.
백업 DB SHA-256: `7906868437863a30ae50ceeb5031c0436dfa9a72a3922e0fd4ebd10925890fb5`. 백업 파일은 작업 완료 후에도 동일하다.

## 데이터 보존

`notes/gap.md`의 검색 기록 삭제 위험에 대비해 먼저 JSON으로 내보냈다. `base.0007`이 옛 검색 테이블 삭제 전에 검색어와 일별 횟수를 새 `wagtailsearchpromotions` 테이블로 복사했다. 마이그레이션 뒤 JSON을 기준으로 누락분 복원 절차를 실행했으며, 이미 모두 이전되어 추가 삽입은 0건이었다. 기존 ID·검색어·날짜·횟수를 대조했다.

StreamField 본문과 문의 JSON은 형식 변환 후 내용이 같은지 비교했다. 주요 앱·페이지·이미지·문의·검색 기록 등 34개 항목이 모두 같다. 업로드 파일 86개의 해시도 같다.

| 항목 | 이전 | 이후 |
|---|---:|---:|
| 전체 페이지 — 루트 포함 | 31 | 31 |
| 공개 페이지 — 루트 제외 | 30 | 30 |
| 원본 이미지 | 37 | 37 |
| 이미지 변환본 | 46 | 46 |
| 검색어 | 4 | 4 |
| 일별 검색 횟수 기록 | 4 | 4 |
| 문의 기록 | 1 | 1 |

## 명령과 검증

모든 명령은 `.venv312/bin/python -B manage.py <명령> --settings=bakerydemo.settings.dev`로 실행했다.

| 명령·검증 | 결과 | 근거 |
|---|---|---|
| `migrate --noinput` | 이번에 66개 적용, 전체 214개 적용 | `migrate.log` |
| `migrate --check`, `showmigrations --plan` | 미적용 0개 | `migrate-check.log`, `migrations-plan.log` |
| `update_index` | 72개 색인 재생성 | `update-index.log` |
| 실제 검색 | 읽기 전용 연결로 bread 검색 6개 결과 확인 | `search-check.json` |
| `check` | 오류 0개 | `check.log` |
| `makemigrations --check --dry-run` | No changes detected | `makemigrations-check.log` |
| `test --noinput` | Ran 49 tests in 18.336s · OK (skipped=3) | `tests.log` |
| 테스트의 실제 DB 접근 | 테스트 전후 실제 DB 해시 동일 | `manifest.json` |
| DB 무결성·외래키 | integrity_check=ok, 위반 0개 | 완료 전 읽기 전용 SQL 검사 |
| 원본 보호 파일 | 12,406개 동일, 추가·누락·변경 0개 | `protected-verification.json` |
| 데이터 대조 | 34개 모두 동일 | `data-verification.json` |

실행된 기능 테스트는 **46개 모두 통과**했다. A14(운영 정적·이미지), D06(운영 Elasticsearch), E12(운영 메일) 3개는 기존대로 건너뛰며 검증 완료로 세지 않는다. 테스트는 별도 테스트 DB와 임시 미디어를 사용했고 원본 `tests/expected/`와 비교했다.

이 결과는 로컬 SQLite 실제 DB 적용 결과다. 서버는 꺼 둔 상태이며, 운영 외부 서비스 배포는 포함하지 않는다.

## 이후 서버 실행

```sh
.venv312/bin/python manage.py runserver 8040 --settings=bakerydemo.settings.dev
```

위 명령은 이제 마이그레이션된 실제 DB와 기존 업로드를 사용한다. `bakerydemo.settings.upgrade`는 이전 단계의 검증 사본을 사용한다.
