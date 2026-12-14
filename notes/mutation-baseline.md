# 버그 삽입 검증 결과 — 업그레이드 전 기준선

실행 대상 46개 테스트가 정상 코드에서 모두 통과하고, 한 기능에 버그 하나씩 넣은 46건 모두 assertion 실패로 감지됐다. 운영 3행은 건너뛰므로 전체 운영 기능까지 검증됐다는 뜻은 아니다.

- 실행: 2026-12-14T09:53:52.202221+00:00 ~ 2026-12-14T10:03:33.229541+00:00 (UTC)
- 검증한 앱·테스트 커밋: `4e71abec1e5dedb313964a0d662d75ae62fea99b` (`baseline-expected`).
- 실행기: `harness/check_mutations.py`. 다시 실행할 명령: `.venv/bin/python harness/check_mutations.py`.
- 검증 환경: 원본 `.venv`의 Python 3.10.22 · Django 4.0.10 · Wagtail 2.16.3. 앱은 `git archive HEAD`로 만든 임시 사본이다.
- 기대값: 원본 출력 `tests/expected/*.json` 46개. 기능별 확인 결과·입력 데이터·테스트 연결은 `notes/tests-baseline.md`.
- 각 버그는 복원한 사본에 하나씩 적용했다. 연결된 테스트 하나를 돌려 exit code 1·assertion 실패 1건 이상·ERROR 0건·SKIP 0건과 원본 출력 불일치 메시지를 확인했다.
- 이전 세션의 E06은 라우트 제거로 XML 파싱 ERROR가 났다. 이번에는 유효한 빈 사이트맵 XML을 반환하게 해 출력 차이를 assertion 실패로 확인했다. 테스트와 기대값은 수정하지 않았다.

## 정상 코드와 복원 뒤 결과

| 확인 | 명령 | 실제 출력 |
|---|---|---|
| 원본 작업 트리 | `.venv/bin/python manage.py test` | `Ran 49 tests in 19.281s` · `OK (skipped=3)` |
| 임시 사본, 버그 삽입 전 | 앱 Python으로 `manage.py test tests` | `Ran 49 tests` · `OK (skipped=3)` |
| 임시 사본, 모든 버그 복원 뒤 | 앱 Python으로 `manage.py test tests` | `Ran 49 tests` · `OK (skipped=3)` |
| 원본 기대값 보존 | `git diff --stat baseline-expected -- tests/expected/` | 빈 출력 |
| 원본 앱·테스트·미디어·DB 보존 | 실행 전후 SHA-256 비교 | 324개 파일 모두 같음 |

## 기능마다 넣은 버그와 결과

정상 결과는 해당 번호의 원본 JSON과 일치(PASS)했다. 버그 결과의 FAIL은 의도한 출력 차이를 감지했다는 뜻이다. 전체 진단·테스트 경로·해시는 `notes/mutation-baseline.json`에 있다.

| 번호 | 넣은 버그 | 정상 코드 | 버그를 넣은 뒤 실제 출력 | 복원 |
|---|---|---|---|---|
| A01 | 메뉴에 초안 페이지도 나온다 | `A01.json`과 일치 | `FAILED (failures=1)` | 완료 |
| A02 | 브레드크럼을 depth 3에서도 숨긴다 | `A02.json`과 일치 | `FAILED (failures=1)` | 완료 |
| A03 | 푸터 문구를 20자에서 자른다 | `A03.json`과 일치 | `FAILED (failures=1)` | 완료 |
| A04 | Twitter 링크 주소가 바뀐다 | `A04.json`과 일치 | `FAILED (failures=1)` | 완료 |
| A05 | GitHub 아이콘 클래스가 CSS에 없는 이름이 된다 | `A05.json`과 일치 | `FAILED (failures=2)` | 완료 |
| A06 | seo_title을 무시한다 | `A06.json`과 일치 | `FAILED (failures=2)` | 완료 |
| A07 | 로고 링크가 /home/으로 간다 | `A07.json`과 일치 | `FAILED (failures=1)` | 완료 |
| A08 | 헤더 검색 폼이 POST로 보낸다 | `A08.json`과 일치 | `FAILED (failures=1)` | 완료 |
| A09 | 없는 태그 메시지를 남기지 않는다 | `A09.json`과 일치 | `FAILED (failures=1)` | 완료 |
| A10 | 유저바를 빼먹는다 | `A10.json`과 일치 | `FAILED (failures=1)` | 완료 |
| A11 | body class 접두어가 page-로 바뀐다 | `A11.json`과 일치 | `FAILED (failures=12)` | 완료 |
| A12 | 404 제목 글자가 바뀐다 | `A12.json`과 일치 | `FAILED (failures=1)` | 완료 |
| A13 | 개발 서버가 업로드 파일을 내주지 않는다 | `A13.json`과 일치 | `FAILED (failures=1)` | 완료 |
| B01 | 추천 섹션 2의 상한이 3 → 4 | `B01.json`과 일치 | `FAILED (failures=3)` | 완료 |
| B02 | 빵 목록이 13개씩 | `B02.json`과 일치 | `FAILED (failures=4)` | 완료 |
| B03 | 재료 제목 글자가 바뀐다 | `B03.json`과 일치 | `FAILED (failures=1)` | 완료 |
| B04 | 지점 목록이 이름 역순 | `B04.json`과 일치 | `FAILED (failures=3)` | 완료 |
| B05 | 영업 중 판단의 마감 비교가 뒤집힌다 | `B05.json`과 일치 | `FAILED (failures=3)` | 완료 |
| B06 | 블로그 목록이 오래된 순 | `B06.json`과 일치 | `FAILED (failures=1)` | 완료 |
| B07 | 태그 화면이 그 태그가 없는 글을 보인다 | `B07.json`과 일치 | `FAILED (failures=2)` | 완료 |
| B08 | 글의 태그 링크가 `tag/<slug>`로 간다 | `B08.json`과 일치 | `FAILED (failures=1)` | 완료 |
| B09 | 갤러리 캡션이 비어 있다 | `B09.json`과 일치 | `FAILED (failures=2)` | 완료 |
| B10 | Subject 오류 메시지를 보이지 않는다 | `B10.json`과 일치 | `FAILED (failures=1)` | 완료 |
| B11 | 일반 페이지 이미지가 width-400 | `B11.json`과 일치 | `FAILED (failures=1)` | 완료 |
| C01 | h3 제목이 h2로 나온다 | `C01.json`과 일치 | `FAILED (failures=1)` | 완료 |
| C02 | 문단의 태그(링크 포함)를 지운다 | `C02.json`과 일치 | `FAILED (failures=1)` | 완료 |
| C03 | 캡션과 출처 사이가 " / " | `C03.json`과 일치 | `FAILED (failures=1)` | 완료 |
| C04 | 인용한 사람 이름을 빼먹는다 | `C04.json`과 일치 | `FAILED (failures=1)` | 완료 |
| C05 | 임베드를 출력하지 않는다 | `C05.json`과 일치 | `FAILED (failures=1)` | 완료 |
| D01 | 지점이 검색 결과에서 빠진다 | `D01.json`과 일치 | `FAILED (failures=2)` | 완료 |
| D02 | 결과 순서가 트리 역순 | `D02.json`과 일치 | `FAILED (failures=2)` | 완료 |
| D03 | 검색이 11개씩 | `D03.json`과 일치 | `FAILED (failures=4)` | 완료 |
| D04 | 블로그 라벨이 "Blog:" | `D04.json`과 일치 | `FAILED (failures=1)` | 완료 |
| D05 | 검색어 횟수를 기록하지 않는다 | `D05.json`과 일치 | `FAILED (failures=1)` | 완료 |
| D07 | 추천 검색 결과가 화면에 나온다 | `D07.json`과 일치 | `FAILED (failures=1)` | 완료 |
| E01 | 페이지 API meta에서 slug가 빠진다 | `E01.json`과 일치 | `FAILED (failures=8)` | 완료 |
| E02 | 빵 API에 introduction 필드가 나온다 | `E02.json`과 일치 | `FAILED (failures=2)` | 완료 |
| E03 | find가 아무것도 찾지 못한다 | `E03.json`과 일치 | `FAILED (failures=2)` | 완료 |
| E04 | 문서 API를 등록하지 않는다 | `E04.json`과 일치 | `FAILED (failures=3)` | 완료 |
| E05 | API 주소가 Site가 아닌 고정 주소를 따른다 | `E05.json`과 일치 | `FAILED (failures=2)` | 완료 |
| E06 | 사이트맵이 정상 XML이지만 URL 목록이 비어 있다 | `E06.json`과 일치 | `FAILED (failures=1)` | 완료 |
| E07 | 문서 주소가 /docs/로 바뀐다 | `E07.json`과 일치 | `FAILED (failures=4)` | 완료 |
| E08 | 리다이렉트 미들웨어를 빼먹는다 | `E08.json`과 일치 | `FAILED (failures=2)` | 완료 |
| E09 | 지도 스크립트에 키를 넣지 않는다 | `E09.json`과 일치 | `FAILED (failures=1)` | 완료 |
| E10 | 문의 목록과 CSV에서 마지막 항목(Body)이 빠진다 | `E10.json`과 일치 | `FAILED (failures=2)` | 완료 |
| E11 | 문의 메일 본문이 바뀐다 | `E11.json`과 일치 | `FAILED (failures=1)` | 완료 |

E 마지막 행(기존 검색어 기록 보존)은 D05의 정상 출력 비교와 검색어 기록 누락 버그 검증을 공유한다. 통과해 버린 버그(PASS)는 0건이다. 이 결과는 넣어 본 46개 버그에 대한 탐지 확인이며, 모든 가능한 버그의 탐지를 보장하지 않는다.

## 남아 있는 범위

| 번호 | 미검증 기능 | 필요한 것 |
|---|---|---|
| A14 | 운영 정적 파일·이미지 저장소 | 운영 범위 확정, 운영 패키지·저장소, 원본 운영 출력 |
| D06 | 운영 Elasticsearch 검색 | 운영 범위 확정, ES 서버, 원본 운영 검색 결과 |
| E12 | 운영 메일 backend | 운영 범위 확정, 운영 패키지, 원본 운영 설정·메일 출력 |

테스트 DB에 넣은 원본 문의·검색어 기록의 보존을 확인했다. 실제 DB 사본을 새 판으로 마이그레이션한 뒤의 기록 보존은 CONTRACT D-4와 P-08·P-18에서 따로 확인한다.

## 돌아올 기준점

- `legacy-start` (`e6ce35a`): 2022 앱 원본.
- `baseline-expected` (`4e71abe`): 기존 테스트 49개와 원본 기대값. 기대값 비교 기준으로 계속 쓴다.
- `baseline-verified`: 위 테스트에 대한 기능·데이터 연결표, 재실행 가능한 버그 삽입 실행기, 이번 검증 결과를 묶은 커밋에 붙인다.
