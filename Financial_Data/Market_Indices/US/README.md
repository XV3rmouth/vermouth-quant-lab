**한국어** | [English](README.en.md)

# 미국 — 시장지수

> [!NOTE]
> **English version available.** [Read this page in English.](README.en.md)

## 지수 범위
| 지수 | 제공처 | 기준일 | 기준값 | 발표 시작일 | 공식 최초값 일자 | 가중 방식 |
|---|---|---|---:|---|---|---|
| S&P 500 | S&P Dow Jones Indices | 1941–1943 | 10 | 1957-03-04 | 1928-01-03 | 유동주식 조정 시가총액 |
| DJIA | S&P Dow Jones Indices | 1896-05-26 | 40.94 | 1896-05-26 | 1896-05-26 | 주가 가중 |

S&P 500은 미국 대형주, DJIA는 미국 대표 30개 기업을 추적합니다. 표는 현재 방법론입니다. 제공처에 따르면 S&P 500 발표 전 이력은 소급 산출값입니다. 공식 최초값 일자는 실제 다운로드 커버리지를 보장하지 않습니다.

## 원천
| 원천 | 지수/계열 | 빈도 | 최초 가용·필드 | 검증 |
|---|---|---|---|---|
| [FRED](https://fred.stlouisfed.org/) | SP500 / DJIA | 일별 | 대기 | 미테스트 |
| [Yahoo Finance](https://finance.yahoo.com/) | ^GSPC / ^DJI | 대기 | 대기 | 미테스트 |
| 한국투자증권(KIS) | 대기 | 대기 | 대기 | 미테스트 |

후속 검토 대상이며 과거 커버리지, 접근 조건, 필드 및 재배포 권리는 미검증입니다.

## 외부 데이터셋 후보
| 데이터셋 | 지수 | 보고된 과거 범위 | 보고된 원천 |
|---|---|---|---|
| [dow-sp500-100-years](https://github.com/fja05680/dow-sp500-100-years) | S&P 500, Dow | S&P 500: 1927-12-30 이후, Dow: 1885-05-02 이후 | Yahoo Finance, MeasuringWorth |
| [historical-index-api](https://github.com/jingerzz/historical-index-api) | S&P 500, DJIA | S&P 500: 1928-01-03 이후, DJIA: 1896-05-27 이후 | Stooq, Yahoo Finance |

제3자 데이터셋 후보이며 보고된 커버리지·출처는 독립 검증하지 않았습니다. 1896년 이전 Dow는 선행 평균지수를 포함할 수 있습니다. 원천 정의, 연속성, 라이선스 및 재배포 권리를 확인해야 합니다.

## 검증
과거 데이터 수집 및 원천 간 검증을 수행하지 않았습니다.

## 참고
- [S&P 미국 지수 방법론](https://www.spglobal.com/spdji/en/documents/methodologies/methodology-sp-us-indices.pdf) — 기준일 및 이력 가용성.
- [Dow Jones 평균지수 방법론](https://www.spglobal.com/spdji/en/documents/methodologies/methodology-dj-averages.pdf) — 기준일 및 이력 가용성.
- [S&P DJI — S&P 500과 Dow](https://www.spglobal.com/spdji/en/research-insights/index-literacy/the-sp-500-and-the-dow/) — 구성 및 가중 방식.

[시장지수로 돌아가기](../README.md)
