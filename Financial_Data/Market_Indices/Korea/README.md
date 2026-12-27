**한국어** | [English](README.en.md)

# 한국 — 시장지수

> [!NOTE]
> **English version available.** [Read this page in English.](README.en.md)

## 지수 범위
| 지수 | 제공처 | 기준일 | 기준값 | 발표 시작일 | 최초 가용 데이터 | 가중 방식 |
|---|---|---|---:|---|---|---|
| KOSPI | 한국거래소(KRX) | 1980-01-04 | 100 | 1983-01-04 | 미검증 | 시가총액 가중 |
| KOSDAQ | 한국거래소(KRX) | 1996-07-01 | 1,000 | 1997-01 | 미검증 | 시가총액 가중 |
| KRX 300 | 한국거래소(KRX) | 2010-01-04 | 1,000 | 2018-02-05 | 미검증 | 방법론 검증 대기 |

KOSPI는 유가증권시장, KOSDAQ은 코스닥시장, KRX 300은 양 시장의 선별 종목을 포괄하는 벤치마크입니다. KOSDAQ 기준값은 원래 100이었으나 2004-01-26에 1,000으로 변경되었고 과거 수준도 조정됐습니다. 시장 개장일과 지수 공표일은 구분합니다. 기준일과 최초 다운로드 가능일은 같지 않을 수 있으며 발표 이전 소급값을 당시 공표 관측으로 취급하면 안 됩니다.

## 원천

[KRX 직접 자동 수집 제외 정책](../../Equities/Korea/KRX/README.md)을 적용합니다. 아래 KRX 웹 통계와 기존 Open API는 연구 참고 자료이며, 장기 무료 직접 이용은 수동 조회·공식 파일 다운로드로 한정합니다.

| 원천 | 범위 및 필드 | 검증 상태 |
|---|---|---|
| [KRX 정보데이터시스템](https://data.krx.co.kr/contents/MDC/STAT/standard/MDCSTAT001.jsp) | 지수 OHLC, 등락, 거래량, 거래대금, 시가총액 | 수동 다운로드 참고, 과거 커버리지 미테스트 |
| [KRX OPEN API](https://openapi.krx.co.kr/contents/OPP/INFO/service/OPPINFO004.cmd) | KRX·KOSPI·KOSDAQ 지수 일별 계열, 카탈로그 2010-01-04부터 | 종료 예정(2027년 1분기), 개별 지수 이력 및 라이브 미테스트 |

## 외부 데이터셋
[FinanceData KRX Data Cache](https://github.com/FinanceData/fdr_krx_data_cache)는 KOSPI·KOSDAQ 후보이며 보고된 원천은 KRX입니다. 독립 검증하지 않았습니다. 실제 지수 파일, 최초 관측, 연속성, 출처와 라이선스 검토가 필요하며 검증된 외부 KRX 300 데이터셋은 확인되지 않았습니다. 제3자 데이터 미배포.

## 검증
과거 커버리지, 거래일 누락, 원천 간 일치, 가격지수·총수익지수 정의 미검증. 이 페이지에서 과거 시계열을 다운로드하거나 배포하지 않았습니다.

## 참고
- [KRX OPEN API 서비스 카탈로그](https://openapi.krx.co.kr/contents/OPP/INFO/service/OPPINFO004.cmd) — 카탈로그 시작일은 개별 지수 최초 관측 또는 웹 커버리지와 다를 수 있음.
- [KRX KOSPI 시장](https://global.krx.co.kr/contents/GLB/02/0201/0201010100/GLB0201010100.jsp)
- [KRX 연혁](https://global.krx.co.kr/contents/GLB/01/0107/0107010000/20170630_eng_brochure.pdf#page=15)
- [KRX 투자자 교육 가이드](https://main.krxverse.co.kr/_contents/ACA/02/02010200/file/220104_beginner.pdf#page=68)
- [KDI KOSPI 및 KOSDAQ 시장](https://eiec.kdi.re.kr/material/clickView.do?cidx=2029&click_yymm=201512)
- 한국은행, *알기쉬운 경제지표해설*, 증권시장 통계 p. 181 — KOSDAQ 공표 및 기준값 변경 이력.
- [KRX 300 발표 자료](https://www.krx.co.kr/contents/OPN/01/01040211/KRX300Future.pdf#page=1)

[시장지수로 돌아가기](../README.md)
