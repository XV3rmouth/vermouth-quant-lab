**한국어** | [English](README.en.md)

# OpenDART — 공시 이력 및 재무 가용성

> [!NOTE]
> **English version available.** [Read this page in English.](README.en.md)

OpenDART는 금융감독원 공식 공시 원천입니다. 기업 식별자, 공시 검색, 원본 문서, 재무제표 및 재무지표 서비스가 있습니다. 재무제표 API와 일괄 다운로드 상품의 커버리지는 다릅니다. 기존 조사에서 전체 재무제표 API의 사업연도 범위를 2015년 이후로 확인했으나 모든 공시 기업 및 과거 정정본 가용성이 확인된 것은 아닙니다.

## 접수 단위 공시 이력
회계기간 날짜만으로 정보 공개 시점을 알 수 없습니다. 공식 공시목록 엔드포인트를 사용하여 기존 접수 이력 수집 워크플로를 독립 예제로 구성했습니다.
- 회계기간이 아닌 기업코드·접수일 범위로 수집.
- 최종 보고서로 한정하지 않고 정기공시에 `last_reprt_at=N` 요청.
- 달력 연도별 요청 분할, 페이지 및 보고 건수 검증.
- 접수번호, 공시일, 기업·종목 식별자, 보고서명, 제공된 회계기간 월 및 비고 보존. 정정 비고·명칭은 제거하지 않으며 정정-원본의 완전한 연결은 아님.
- 독립 제공 거래일 달력을 사용해 접수일 **이후의 첫 거래일**을 보수적 적격일로 계산.
- 접수번호 단위 SQLite 로컬 저장. 동일 입력은 변경하지 않고 차이가 있으면 기존 접수를 덮어쓰지 않고 실패.

공시 가용성을 확인할 수 있지만 **과거 재무제표 수치의 재구성은 하지 않습니다.** 최신 재무값에 이전 공시일을 연결하더라도 최초 공개 당시의 수치라는 보장이 없습니다. 접수번호별 원본·정정 문서 및 값 이력의 명시적 연결, 계정 매핑, 단위, 통화, 연결·별도 구분 검증이 필요합니다. 중간기간 손익·현금흐름은 연초 이후 누적값을 보고할 수 있습니다.

## 사용 방법
Python 3.10+, 제3자 의존성 없음.
```bash
python -m unittest discover -s tests -v
```
테스트는 합성 응답과 모의 네트워크만 사용했으며 실제 API 및 데이터로 검증하지 않았습니다.

승인된 로컬 수집을 위해 본인 OpenDART 키를 `DART_API_KEY`에 보관합니다. 공식 기업코드 자료에서 **8자리 OpenDART 기업코드**를 확보합니다(6자리 주식코드 아님). ISO 날짜를 한 줄씩 담은 검증된 거래일 달력은 시작일 이전 또는 당일 거래일 하나 이상부터 종료일 이후 거래일 하나 이상까지 포함해야 합니다. 스크립트는 달력 경계만 확인하며 휴장일·달력 자체 정확성은 검증하지 않습니다.

합성 예시 기업코드:
```bash
python filing_history.py --corp-code 00000001 --start 2020-01-01 --end 2020-12-31 --calendar market_sessions.txt --db local_filings.sqlite --execute
```
예시 ID를 승인 대상과 교체하고 입력·DB는 저장소 밖에 둡니다. `--execute` 없이는 요청하지 않습니다. 공식 목록 엔드포인트만 기본 초당 1회 호출하고 오류·한도 초과 시 정지하며 계좌 조건에 따라 `--interval-seconds`를 늘립니다. 문서, XBRL, 재무제표 API 또는 운영 DB에 접근하지 않습니다. 목록 수집 성공은 모든 과거 기록 포함이나 PIT 연구용 재무 데이터 완성을 의미하지 않습니다.

제공처 원천 데이터와 인증정보는 배포하지 않습니다. 수집·재배포 전 최신 API 문서, 한도, 권리 및 약관 확인이 필요합니다.

- [filing_history.py](filing_history.py) · [SQLite 스키마](schema.sql) · [합성 테스트](tests/test_filing_history.py)
- [OpenDART](https://opendart.fss.or.kr/intro/main.do)
- [공시검색 API](https://opendart.fss.or.kr/guide/detail.do?apiGrpCd=DS001&apiId=2019001)
- [전체 재무제표 API](https://opendart.fss.or.kr/guide/detail.do?apiGrpCd=DS003&apiId=2019020)
- [재무제표 일괄 다운로드](https://opendart.fss.or.kr/disclosureinfo/fnltt/dwld/main.do)
- [이용약관](https://opendart.fss.or.kr/intro/terms.do)

[한국 재무로 돌아가기](../README.md)
