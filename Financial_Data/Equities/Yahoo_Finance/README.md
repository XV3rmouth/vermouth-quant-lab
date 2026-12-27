**한국어** | [English](README.en.md)

# Yahoo Finance — yfinance (한국·미국·일본 주식)

> [!NOTE]
> **English version available.** [Read this page in English.](README.en.md)

> [!WARNING]
> **연구용 참고 구현 (Research Reference Implementation) — 자동 수집 권한 미확보 / 운영 수집 원천 아님.**
> yfinance는 Yahoo가 개발하거나 승인한 공식 프로그램이 아닌 독립 오픈소스 라이브러리입니다. Yahoo 이용약관은 명시적 사전 허가 없는 자동화 데이터 접근·수집을 제한합니다. 코드 공개 및 라이브러리 라이선스는 데이터 접근·저장·가공·재배포 권한을 부여하지 않습니다. 개인·비상업 연구 목적도 자동 허용되지 않습니다. 별도의 해당 권한을 확인하기 전 네트워크 수집 및 데이터 이용을 하지 마세요.

> [!IMPORTANT]
> **미국·일본 개별 종목의 과거 일봉 조회는 구현했지만, 일별 시세와 전체 종목 스크리닝은 공식 거래소 시세·종목군과 다를 수 있습니다.** 한국도 동일한 한계가 있습니다. 전 시장 커버리지, 최종 정규장 가격, 거래량, 수정주가, 거래일 및 신규·상장폐지 종목은 라이브 검증하지 않았습니다. 미국·일본의 공식 원천 연구와는 별도로 관리합니다.

## 이용 제한과 근거 (2026-12-27)

- [Yahoo 이용약관](https://legal.yahoo.com/us/en/yahoo/terms/otos/index.html): 명시적 사전 허가 없이 자동화 수단으로 서비스 데이터에 접근·수집하는 것을 목적에 관계없이 제한합니다.
- [yfinance 프로젝트](https://github.com/ranaroussi/yfinance): Yahoo와 제휴하거나 승인받지 않은 독립 도구이며, 연구·교육 목적 및 데이터의 개인적 사용 범위에 주의를 요구합니다. 라이브러리의 이용조건과 Yahoo 및 콘텐츠 제공자의 권리는 별개입니다.
- [Yahoo Finance Screener](https://finance.yahoo.com/research-hub/screener/equity/), [yfinance EquityQuery](https://ranaroussi.github.io/yfinance/reference/api/yfinance.EquityQuery.html), [screen](https://ranaroussi.github.io/yfinance/reference/api/yfinance.screen.html), [PriceHistory](https://ranaroussi.github.io/yfinance/reference/yfinance.price_history.html): 기능의 문서화 근거이며 데이터 이용 허가 또는 정확성 보장이 아닙니다.

이 구현은 코드 연구·설계 검토와 합성 데이터 테스트를 위한 참고 자료입니다. 별도 이용 권한을 확보하지 않은 사용자를 위한 라이브 실행 명령은 제공하지 않습니다. `--authorized`는 이미 확보한 해당 권한(요청량 포함)에 대한 사용자의 확인일 뿐 권한을 검증·부여하지 않습니다. 원천 데이터, 개인 설정, 거래 계정, DB 및 운영 자동화는 포함하지 않습니다.

## 1. Historical — 단일 종목의 지정 기간

`historical.py`: 지역(`kr`, `us`, `jp`), Yahoo 종목 식별자, 시작일·종료일(모두 포함), CSV 경로를 입력받습니다. 예시 식별자: `005930.KS`, `000660.KQ`, `AAPL`, `7203.T`. 지역은 거래일 판단 기준이며 종목의 실제 거래소와 일치하는지는 사용자 확인이 필요합니다.

기존 Noah의 Yahoo 가격 정규화를 활용하며, `auto_adjust=False`, `prepost=False`, `repair=False`, `actions=False`로 원천 제공 OHLCV와 별도 Adj Close를 보존합니다. **비수정 옵션이라도 제공처 Close/OHLC에는 분할 조정이 반영될 수 있어 거래소 당시 원주가라고 단정하지 않습니다.** Adj Close는 제공처의 분할·배당 등 분배 조정 정의이며 거래소 원주가, PIT 수정 이력, 기업행사별 조정 정확성은 별도 검증 대상입니다.

과거 시가총액과 실제 거래대금은 제공하지 않습니다. 현재 주식수×과거 가격이나 종가×거래량으로 대체하지 않습니다. 날짜는 제공처 일봉의 현지 날짜 레이블을 유지합니다. 요청 기간 내 공급자가 돌려준 날짜만 출력하며 거래소 달력에 따른 누락일 검출은 하지 않습니다.

## 2. Daily Screen — 국가별 최근 거래일 후보

`daily_screen.py`: 지역과 CSV 경로를 입력받습니다. `EquityQuery` 지역별 개별주식 결과를 최대 250개씩 페이지 순회하고 제공처 총수, 중복 심볼, 누락/변동 페이지를 점검합니다. 지역 분류에 따라 거래소 범위·상품·심볼·등록 상태가 공식 시장 정의와 다를 수 있습니다. 특히 미국·일본 전체 거래소 종목군을 지원한다고 주장하지 않습니다.

시장별 지수의 최근 유효 종가 일자를 기준일 후보로 사용합니다(한국 KOSPI·KOSDAQ 일치 필요, 미국 S&P 500, 일본 Nikkei 225). 각 지역 현지 20시 이전의 당일 봉은 제외하며, 오래된 지수 일자(7일 초과) 또는 지수 일자 불일치를 거부하고 저장 전 기준일을 재확인합니다. 이는 공급자 기반 보수적 추정일이지 공식 거래일 달력·정규장 확정 인증이 아닙니다.

모든 가격 관측은 동일한 기준일만 허용합니다. 가격 없음 또는 수정종가 누락은 결측 및 상태로 남기며 오래된 가격이나 정규장 이후 호가로 대체하지 않습니다. 스크리너 시가총액은 **조회 당시 제공처 스냅샷**입니다. 일봉 기준일 시총 또는 마감 시총으로 간주할 수 없습니다. 조회 시각과 가능한 경우 원천 정규장 호가 시각을 구분합니다. `--sample-size`로 가격 조회 범위를 제한할 수 있으나 종목군 열거는 그대로 수행하며 결과는 샘플로 표시합니다.

### CSV 필드

| 필드 | 의미 |
|---|---|
| `date`, `ticker`, `region` | 일봉 날짜, Yahoo 심볼, 요청 지역 |
| `open`, `high`, `low`, `close`, `volume` | Yahoo 제공 일봉, 공식 실거래·정규장 인증값 아님 |
| `adjusted_close` | 원천 Adj Close, 부재 시 결측 |
| `price_basis`, `adjusted_close_basis` | 원천 및 수정 기준 |
| `exchange`, `name` | 스크리너 보고 거래소와 종목명(스크린 전용) |
| `market_cap`, `currency` | 스크리너 현재 시총 정수 및 보고 통화(스크린 전용, 확인 불가 시 결측) |
| `market_cap_basis`, `market_cap_snapshot_at`, `quote_time_utc` | 스냅샷 기준, 관측 시각, 보고 호가 시각(스크린 전용; 서로 다른 개념) |
| `status`, `universe_scope` | 예상 필드 수신 여부 및 스크린 종목군 범위. `ok`는 정확성 보장이 아님 |

종료 코드 0은 예상 필드 수신 후 저장, 1은 오류로 기존 CSV 교체 없음, 2는 결측 행 또는 명시적 샘플을 저장한 상태입니다(권한 옵션 누락 등 명령행 오류도 2이나 수집은 수행하지 않음). 순차 호출과 최소 1초 간격, 스크린 페이지/라이브러리 호출 한도, 실패 시 원자적 CSV 저장을 사용합니다. 제한·거부 오류를 우회하거나 어댑터에서 재시도하지 않습니다. `--timeout`은 가격 조회에 적용되며 스크리너에는 해당 옵션이 없습니다. yfinance 내부 HTTP 요청 수·동작은 라이브러리 자체에 의존하며 호출 한도와 동일하지 않습니다. 권한 있는 운영 환경에서도 전체 스크린 요청량이 상당할 수 있습니다.

## 커버리지 및 검증 상태

### 한국 시장 — 종목 수 비교 (2026-12-27)

| 조회 대상 | 종목 수 |
|---|---:|
| Yahoo Finance 한국 지역 스크리너 (공개 화면) | 2,668 |
| [KRX 직전 영업일 상장 현황](https://data.krx.co.kr/contents/MDC/EASY/visualController/MDCEASY201.cmd) — KOSPI | 934 |
| KRX — KOSDAQ | 1,841 |
| KRX — KOSPI·KOSDAQ 합계 | 2,775 |
| KRX — KONEX (별도) | 108 |

단순 수량 비율은 96.14%입니다. 시장 정의와 종목 식별자, 거래일을 대조하지 않았으며 Yahoo의 수치는 yfinance 실행 결과가 아니므로 **실제 수집 범위나 커버리지로 해석하지 않습니다.** 국내 원천별 기능은 [한국 주식 비교표](../Korea/README.md)에서 확인할 수 있습니다.

### 공통 검증 한계

- 미국·일본은 전체 종목 수나 가격 커버리지를 조사하지 않았습니다. 일별 접근 가능 종목과 반환 시세가 실제 거래소와 다를 수 있습니다.
- 현재 스크리너는 과거 PIT 종목군이 아닙니다. 상장폐지 역사와 완전한 데이터 커버리지는 검증되지 않아 생존편향을 제거할 수 없습니다.
- **오프라인에서 모의 라이브러리 및 합성 일봉으로만 검증**했습니다(19개 테스트 통과). 실제 설치된 yfinance와의 통합 실행, 실제 Yahoo 시세 요청 및 전 시장 스크리닝은 수행하지 않았습니다.

Python 3.10 이상 권장(3.12, pandas 2.2.3으로 오프라인 검증). 이 폴더에서 테스트:
```bash
python -m pip install -r requirements.txt
python -m unittest discover -s tests -v
```
테스트는 Yahoo에 접속하지 않습니다. 의존성 설치와 실제 데이터 수집 권한은 별개입니다.

[주식 목록](../README.md) · [한국](../Korea/) · [미국](../US/) · [일본](../Japan/)
