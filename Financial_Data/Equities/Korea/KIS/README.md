**한국어** | [English](README.en.md)

# KIS — 한국 주식

> [!NOTE]
> **English version available.** [Read this page in English.](README.en.md)

**개발 상태: Arthur 개발 진행 중 / 독립 공개 예제 오프라인 테스트 완료·실제 API 검증 대기.**

공식 KIS API를 이용하는 두 가지 범위를 구분합니다.

| 범위 | 제공 내용 |
|---|---|
| 독립 공개 예제(VQL) | 특정 종목의 기간 적재 및 일별 갱신(가격·거래량·거래대금), 로컬 SQLite |
| Arthur Phase 1 | 전체 시장 일별 적재와 과거 시가총액 등 추가 항목을 포함하는 개발 명세 |

## Arthur Phase 1 — 주식 데이터 수집 명세

[Phase 1 주식 데이터 커버리지 및 수집 명세](PHASE_1_STOCK_DATA_COVERAGE.md)는 Arthur 연구 파이프라인의 Daily/Historical 11개 데이터군, KIS API/TR·필드 매핑, 현재 구현과 수집 목표, 우선 과거 복원 공백, KRX 보완, PIT·상장폐지 검증 및 배당 보류 항목을 기록합니다. 2026-12-23 개발 명세이며 라이브 수집이나 운영 인수 근거가 아닙니다. 아래 독립 공개 예제는 가격 중심이며 전체 시장 및 시가총액 적재 기능을 포함하지 않습니다.

## 데이터 제공 범위와 연구 경험

공식 증권사 API는 국내 일봉 및 장중 주가 조회를 지원합니다. [국내 기간별 시세 예제](https://github.com/koreainvestment/open-trading-api/blob/main/examples_llm/domestic_stock/inquire_daily_itemchartprice/inquire_daily_itemchartprice.py)는 실전·모의 환경에서 원주가/수정주가 및 요청당 최대 100개 관측을 안내합니다. 이 파라미터는 해당 엔드포인트에 한정합니다.

기존 연구에서 KIS는 국내 소형주 커버리지 및 과거 가격 수집에 유용했습니다. 과거 종목군은 KIS와 KRX 상장폐지 정보를 결합했으며, KIS 단독으로 생존편향 제거가 가능하다는 근거는 없습니다. 수정계수, 현금배당, 상장폐지 수익률, 거래 세션별 수집 범위 및 최초 가용일은 별도 검증이 필요합니다.

## 공개 예제의 구성

기존 연구 요청 파라미터, 가격 필드 매핑 및 수정주가 별도 처리를 적용한 독립 구현으로 운영 거래 시스템이나 DB에 의존하지 않습니다.
- [collection.py](collection.py): 읽기 전용 국내 차트 GET, 응답 검증, 정규화 및 기간 분할 수집.
- [backfill.py](backfill.py): 지정 기간 과거 조회.
- [daily_update.py](daily_update.py): 명시적 KST 적격 거래일 갱신.
- [schema.sql](schema.sql): 환경, 시장, 종목, 날짜, 가격 기준을 기본키로 하는 로컬 SQLite.
- [합성 테스트](tests/test_collection.py): 네트워크·인증정보 불필요.

KRX 시장코드 `J`와 6자리 종목코드만 구현했습니다. 공식 API의 다른 시장·증권은 범위 외입니다. 기간은 최대 90일(달력 기준)의 겹치지 않는 창으로 분할하며 차트 엔드포인트의 문서상 조회 한도보다 작습니다. 모든 거래일·역사적 종목군 가용성을 보장하지 않습니다.

## 준비 및 기간 적재 (Historical)

Python 3.10 이상을 사용하며 별도 Python 패키지가 필요하지 않습니다. 공식 인증 예제에 따라 승인된 KIS 환경의 유효한 접근 토큰을 확보하고 `KIS_APP_KEY`, `KIS_APP_SECRET`, `KIS_ACCESS_TOKEN`을 버전관리 외의 **로컬** 환경에 설정합니다. 토큰 발급·갱신은 가격 수집기와 분리합니다. 주문하지 않습니다.

먼저 오프라인 테스트를 실행합니다.

```bash
python -m unittest discover -s tests -v
```
제공처 데이터 이용약관과 계좌 접근 허용 범위를 확인한 후 저장소 외부의 새 로컬 DB를 사용합니다. 모의투자 환경 예시입니다.

```bash
python backfill.py --db local_prices.sqlite --symbol 005930 --environment demo --basis original --start 2020-01-01 --end 2020-12-31 --execute
```
허가된 사용자가 실행하는 예시이며 해당 날짜의 모의 데이터 가용성 검증 결과가 아닙니다. `--environment real`은 실전 서비스 인증정보와 명시적 **시장 데이터 읽기** 권한이 있는 경우만 사용하세요. 주문 엔드포인트는 호출하지 않습니다.

프로세스당 기본적으로 초당 최대 1회 요청합니다. 권한·다른 요청과의 조율에 맞춰 `--interval-seconds`를 늘릴 수 있습니다. 한도 우회, 키 공유, 리디렉션 추적, 오류·제한 후 자동 재시도는 하지 않습니다. 인증 실패 시 공식 절차로 토큰을 갱신한 후 수동 재시작합니다.

수정주가는 `--basis adjusted`로 별도 요청합니다. 선택 기준의 가격·거래량·거래대금은 제공처 반환 그대로 저장합니다. 수정주가는 검증된 총수익 시계열이 아니며 거래량·거래대금 정의가 원주가와 같다고 가정하면 안 됩니다.

## 일별 갱신 (Daily Update)

해당 거래 세션의 확정 데이터를 이용할 수 있게 된 후 실제 거래일을 지정합니다.

```bash
python daily_update.py --db local_prices.sqlite --symbol 005930 --environment demo --basis original --date 2020-01-02 --execute
```
해당 종목에 적격한 날짜가 필요합니다. 누락 행은 누락으로 보고하며 휴장 성공이나 수익률 0으로 처리하지 않습니다. 작업 예약, 토큰 발행, 거래소 달력 자동 결정은 하지 않습니다.

## 저장 및 데이터 검증

가격, 거래대금은 유한한 음이 아닌 십진수 문자열(가격은 양수), 거래량은 정수로 검증하여 SQLite의 정밀도를 보존합니다. 분석 시 적절한 수치 형태로 명시 변환하세요. 비정상 가격, 알 수 없는 날짜, OHLC 불일치는 거부하며 유효한 가격과 거래량 0이 반환된 날은 저장할 수 있습니다. 거래정지 및 OHLC 0은 별도 상태 처리가 필요합니다.

동일 관측값은 변경하지 않습니다. 충돌 관측은 현재 창을 롤백하고 이전 확정 창은 보존합니다. 오류 해결 후 동일 기간 재실행 가능합니다. 수정주가 이력 정정·변경 시 별도 버전 저장 및 대사가 필요하며 기존 값을 자동으로 덮어쓰지 않습니다.

`--expected-sessions path/to/sessions.txt`를 사용해 요청 기간 내 ISO 날짜 한 줄당 하나로 구성한 독립 검증 종목 적격 달력과 대사할 수 있습니다.
- `MATCHED_EXPECTED_SESSIONS`: 공급된 달력과 일치, 데이터 정확도 독립 인증 아님.
- `MISSING_EXPECTED_SESSIONS`: 유효 수신 행은 저장되나 지정 날짜 누락.
- `COVERAGE_UNKNOWN` / `EMPTY_UNVERIFIED`: 독립 달력 없음.
- 달력에 없는 날짜는 해당 창 실패.

창별 보고서는 삽입·변경 없음 건수와 커버리지 상태 JSON을 출력합니다. 종료 코드 0은 알려진 실패 없음이며 검증 달력 없이 커버리지 인증이 아닙니다. 코드 2는 예상 거래일 누락 또는 미검증 빈 응답, 코드 1은 오류입니다. 이전 확정 창은 남을 수 있습니다.

합성 입력 및 모의 HTTPS만 테스트했으며 신규 라이브 API 커버리지, 제공처 응답 정확성, 계좌 제한, 운영 SQL 호환성 또는 데스크톱 실제 작동을 검증하지 않았습니다. 원천 데이터, 실제 인증정보 및 운영 설정은 제공하지 않습니다.

## 참고 자료

- [KIS 개발자 포털](https://apiportal.koreainvestment.com/intro)
- [공식 Python 예제 및 인증](https://github.com/koreainvestment/open-trading-api)
- [공식 국내 일봉 예제](https://github.com/koreainvestment/open-trading-api/blob/main/examples_llm/domestic_stock/inquire_daily_itemchartprice/inquire_daily_itemchartprice.py)

[한국 주식으로 돌아가기](../README.md)
