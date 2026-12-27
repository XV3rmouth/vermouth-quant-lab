**한국어** | [English](README.en.md)

# FSC — 금융위원회 주식시세정보

> [!NOTE]
> **English version available.** [Read this page in English.](README.en.md)

금융위원회(FSC)의 공식 공공데이터포털 API를 이용해 KRX 주식 시세를 CSV로 수집하는 독립 Python 코드입니다. **오프라인 테스트는 완료했으며 실제 API 응답과 상장폐지 종목의 수집 범위는 확인 중입니다.**

| 코드 | 수집 범위 |
|---|---|
| [daily_screen.py](daily_screen.py) | 일별 적재 — 최근 가용일 또는 지정일의 API 반환 종목군 |
| [historical.py](historical.py) | 기간 적재 — 특정 종목의 지정 기간 일별 관측 |

데이터 원천은 KRX이지만 접근 경로는 FSC이며, [직접 KRX 수집](../KRX/README.md)과 구분합니다. KRX 웹 자동 수집이나 pykrx를 사용하지 않으며 운영 DB, 예약 작업, 계좌 정보 및 원천 데이터는 포함하지 않습니다.

## 데이터 제공 범위

2026-12-27 확인 기준: KRX 통계 화면은 12월 25일부터 로그인 없이 조회 가능하지만 자동 수집과 무단 복제·배포는 금지됩니다. 기존 KRX Open API는 공공데이터포털로 일원화되며, 공식 안내상 2027년 1분기 종료 예정(세부 일정은 최신 공지 확인)입니다. 기존 KRX API의 2010년 이후 범위와 아래 금융위원회 API 범위는 다릅니다.

| 항목 | 금융위원회 주식시세정보 |
|---|---|
| 이용 API | [공공데이터포털 15094808](https://www.data.go.kr/data/15094808/openapi.do) |
| 호출 주소 | `https://apis.data.go.kr/1160100/GetStockSecuritiesInfoService_V3/getStockPriceInfo_V3` |
| 최초 제공 거래일 | 2020-01-02 (이전 기간 요청 거부) |
| 가격 | 원주가 OHLC(정규장), 원 단위 |
| 거래량·거래대금 | KRX 모든 거래 합계, 각각 주·원 단위(NXT 제외) |
| 시가총액·상장주식수 | 응답의 당시 보고값 사용, 누락값 대체 안 함 |
| 수정종가 | 제공하지 않음. CSV에서 공란과 `not_provided`로 표시 |
| 공개 시점 | 기준일 다음 영업일 13시 이후 갱신(당일 확정 수집 불가) |
| 종목군 | 해당 API 주식시세에서 반환한 종목. 상장폐지·거래정지·신규상장 전체 수집 범위 확인 중 |

과거 시가총액을 현재 주식수로 역산하지 않습니다. 거래량·거래대금과 OHLC의 세션 정의가 다르며, 원주가를 수정주가나 총수익률로 간주하면 안 됩니다. 기존 연구에서는 날짜별 종목 스냅샷과 상장폐지 정보를 활용했으나 이 API만으로 생존편향 없는 전체 과거 종목군을 재구성할 수 있는지는 확인하지 않았습니다.

## 준비 및 실행

Python 3.10 이상(3.12에서 오프라인 테스트), 표준 라이브러리만 사용합니다. 공공데이터포털에서 해당 API 이용을 신청하여 허가된 본인 인증키를 발급받고 로컬 환경변수 `DATA_GO_KR_API_KEY`에 설정합니다. 예를 들어 PowerShell에서:

```powershell
$env:DATA_GO_KR_API_KEY = "YOUR_KEY"
```

실제 키로 대체하되 커밋하거나 공유하지 마세요. 스크립트는 .env 파일을 자동으로 읽지 않습니다. `--authorized`는 이용 권한을 확인하는 사용자 표시이며 권한을 부여하지 않습니다. 대상 상품의 이용허락, 호출 한도 및 제3자 권리를 확인하고, 허가되지 않은 원천 데이터 재배포는 하지 않습니다. 결과 CSV는 저장소 외부의 로컬 경로에 보관하세요.

### 1. 일별 적재 (Daily Screen) — API 반환 종목군

먼저 공식 API 이용 권한이 있는 환경에서 소규모 샘플을 실행합니다.

```bash
python daily_screen.py sample.csv --sample-size 3 --authorized
```

전체 제공처 응답을 수집하려면:

```bash
python daily_screen.py daily_screen.csv --authorized
```

지정 거래일도 조회할 수 있습니다(예시 일자의 실제 데이터 가용성은 미검증).

```bash
python daily_screen.py daily_screen.csv --date 2026-12-24 --authorized
```

기본 동작은 KST 당일을 제외하고 최근 10일을 뒤에서부터 하루씩 조회하여 처음 비어 있지 않은 정상 응답의 날짜를 고릅니다. 기준일에 대한 전체 주식시세 페이지를 요청하고, 별도의 현재 종목 마스터를 사용하지 않습니다. `--date` 지정 시 다른 날짜로 자동 전환하지 않습니다. 이는 **API에서 발견한 가장 최근 가용일**이지 최근 거래소 개장일이나 전체 KRX 유니버스에 대한 독립 인증이 아닙니다. 휴장·지연·일부 누락 여부는 독립 거래일 달력과 종목군으로 검증해야 합니다. `--sample-size`는 첫 페이지 일부 종목만 받아 샘플로 표기합니다.

### 2. 기간 적재 (Historical) — 특정 종목

```bash
python historical.py 005930 2020-01-02 2025-12-31 samsung_history.csv --authorized
```

기간 양 끝을 포함하며 날짜·종목코드로 조회합니다. 과거 종목 생애주기나 코드 재사용은 별도 검증 대상이며, 여러 ISIN에 대응하는 코드라면 오류로 표시합니다. 특정 ISIN을 알고 있으면 `--isin`으로 추가 제한할 수 있습니다. 출력은 실제 수신한 날짜만 포함하며 거래일이나 상장폐지 수익률을 임의 복원하지 않습니다.

## CSV 출력 및 데이터 검증

| 필드 | 설명 |
|---|---|
| `date`, `code`, `isin`, `name`, `market` | 기준 거래일, 종목 식별자·명칭 및 시장 구분 |
| `open`, `high`, `low`, `close` | API 원주가(정규장) |
| `volume`, `trading_value` | KRX 모든 거래의 거래량 및 거래대금 |
| `market_cap`, `listed_shares` | 해당 거래일의 보고 시총 및 상장주식수 |
| `adjusted_close` | 공란(원주가를 대신 넣지 않음) |
| `source`, `price_basis`, `volume_value_basis`, `adjusted_close_basis` | 원천 및 데이터 정의 |
| `observed_at`, `universe_scope`, `status` | 실행 시작 KST 시각, 수집 범위, 행의 품질 플래그 |

정수 필드는 정밀도 손실 없이 원 단위 또는 주 단위로 저장합니다. 종목코드 앞의 0을 CSV 읽기 시 문자열로 보존하세요. 누락은 공란, OHLC 0 및 시총·주식수·종가 곱 불일치는 검토 플래그로 남깁니다. 값이 모순되는 OHLC, 잘못된 코드·날짜, 중복 키, 페이지 수·건수 불일치 및 첫 페이지 재조회 불일치는 실패 처리합니다. 시총·주식수 응답 필드 매핑(`mrktTotAmt`, `lstgStCnt`)을 포함한 실제 V3 응답 스키마와 정확성은 라이브 검증 전까지 확정하지 않습니다.

공통 옵션: `--page-size`(기본 100), `--max-pages`, `--max-requests`, `--delay`(최소 1초), `--timeout`. API의 실제 페이지 한도와 계정의 요청 허용량을 확인하세요. 진행 페이지 및 ETA를 출력하며, 요청 거부·제한·오류 후 자동 재시도하거나 다른 접근 경로로 우회하지 않습니다. 원자적 CSV 저장으로 실패 시 기존 파일을 보존합니다. 첫 페이지 재확인은 전체 페이지의 원천 정정 불가능성을 보장하지는 않습니다.

| 종료 코드 | 의미 |
|---|---|
| 0 | 보고된 페이지·행 수 대사 및 예상 필드 검증 성공. 시장 전체 커버리지·가격 정확성·수정주가 인증 아님 |
| 1 | 데이터·요청 오류 또는 빈 응답, 결과 CSV 교체하지 않음 |
| 2 | 플래그가 있는 결과 또는 명시적 샘플 저장. 검토 필요 |

## 오프라인 검증

```bash
python -m unittest discover -s tests -v
```

합성 응답 및 모의 요청 테스트 25개를 통과했습니다. 페이지 대사, 날짜·종목 검증, 식별자 충돌, 중복, 빈 응답, 시총 정수 정밀도, 키 인코딩·오류 비노출, 요청 예산 및 원자적 CSV 저장을 검증했습니다. **실제 인증키/API 호출, 상장폐지 데이터 가용성, 응답 스키마 및 전체 시장 일치 여부는 검증하지 않았습니다.** 적절한 이용 권한을 확보하여 소규모 샘플과 독립 원천의 날짜별 대사부터 수행하세요.

## 참고 자료

- [금융위원회 주식시세정보 명세](https://www.data.go.kr/data/15094808/openapi.do) · [영문 API 호출 주소](https://www.data.go.kr/en/data/15094808/openapi.do)
- [KRX 정보데이터시스템](https://data.krx.co.kr/) · [KRX 기존 Open API 공지](https://openapi.krx.co.kr/)
- [KRX 웹 이용약관](https://data.krx.co.kr/contents/MDC/INFO/informationController/MDCINFO003.cmd) · [기존 Open API 카탈로그](https://openapi.krx.co.kr/contents/OPP/INFO/service/OPPINFO004.cmd)

[한국 주식으로 돌아가기](../README.md)
