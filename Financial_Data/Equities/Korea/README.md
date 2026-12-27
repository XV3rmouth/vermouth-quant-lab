**한국어** | [English](README.en.md)

# 한국 — 주식

> [!NOTE]
> **English version available.** [Read this page in English.](README.en.md)

한국 주가, 과거 종목군, 거래활동 및 기업행사 연구입니다.

## 현재 구현 범위 (2026-12-27)

국내 주식 시세 수집 코드의 원천은 당분간 **KIS, 금융위원회(FSC), 네이버 금융, Yahoo Finance(yfinance)** 네 가지로 고정합니다. KIS·FSC는 해당 이용조건 내 공식 API 경로이며, 네이버·Yahoo는 자동 수집 권한 미확보 상태의 연구용 참고 구현일 뿐 운영 승인 대상이 아닙니다. 다른 증권사 API는 기능 중복과 별도 계정·권한 및 검증 필요성을 고려해 신규 구현 범위에 넣지 않습니다.

## 주요 데이터 원천
### [금융위원회 (FSC)](FSC/)
공식 공공데이터포털 API 기반 일별 스크리닝 및 과거 종목별 수집기입니다. 2020년 이후 원주가·거래량·거래대금 및 기준일 보고 시총·상장주식수 수집을 구현했으며 오프라인 테스트를 실시했습니다. 수정주가 미제공, 다음 영업일 갱신, 라이브·상장폐지 커버리지 검증 대기 상태입니다. 데이터 원천은 KRX이지만 직접 KRX 접근이 아닙니다.

### [KIS](KIS/)
지원 엔드포인트에서 원주가·수정주가 선택이 가능한 인증 기반 일봉 및 장중 주가 API. 로컬 SQLite [과거 적재 및 일별 갱신 구현](KIS/)은 오프라인 테스트를 실시했으며 라이브 검증은 대기 중입니다. 과거 종목군 구성에는 보완 상장·상장폐지 기록이 필요합니다.

## 연구용 참고 구현 (자동 수집 권한 미확보)
### [네이버 금융](Naver_Finance/)
기존 Historical 및 Daily Screen 코드를 **연구용 참고 구현(Research Reference Implementation)**으로 보존합니다. [공식 고객센터 안내](https://help.pay.naver.com/faq/content.help?faqId=17106)는 직접 화면 열람 외 개인 프로그램·웹 페이지의 데이터 가공 이용을 금지하며 일반 크롤러 접근도 제한됩니다. 별도 권한 확보 전 실제 자동 수집 및 데이터 이용을 하지 마세요. 공식 공개 API 또는 운영 수집 원천으로 분류하지 않습니다. 과거 시가총액은 제외하고 완전한 과거 종목군·라이브 응답·거래 세션 커버리지는 미검증 상태입니다.

### [Yahoo Finance (yfinance)](../Yahoo_Finance/)
한국 개별 종목 Historical과 지역별 Daily Screen의 공통 연구용 참고 구현입니다. KOSPI·KOSDAQ 전체 종목군과의 정확한 일치, 거래소 일별 시세, 상장폐지 커버리지는 미검증입니다. [Yahoo 이용약관](https://legal.yahoo.com/us/en/yahoo/terms/otos/index.html)에 따라 별도의 해당 사전 허가 없이 자동 수집 및 결과 이용을 하지 마세요.

## 보완 원천 및 수동 다운로드
[KRX](KRX/)는 2026-12-27 기준 직접 자동 수집 대상에서 제외했습니다. 공식 웹 이용수칙상 자동 수집이 금지되고 기존 Open API 종료가 예정되어 있어, 무료 직접 접근은 수동 조회·CSV 등 공식 다운로드를 참고합니다.

[KIND](https://kind.krx.co.kr/)는 상장·상장폐지, 기업행사 공시 및 시장 공지를 제공합니다. 주가의 주요 원천보다는 보완 참고 자료입니다.

[FnGuide/CompanyGuide](https://comp.fnguide.com/)는 무료 웹 열람용 참고 자료로만 분류하며 VQL 수집 코드 공개·신규 구현 대상에서 제외합니다. [FnGuide 2026-12-08 약관 개정 안내](https://help-fnguide.fnguide.com/ko/articles/%EC%A0%95%EC%B1%85-%EC%9D%B4%EC%9A%A9%EC%95%BD%EA%B4%80-%EA%B0%9C%EC%A0%95-%EC%95%88%EB%82%B4-20261208-d8700b51)는 무단 데이터 추출, DB 구축과 AI 학습 등의 제한을 구체화합니다. 무료 CompanyGuide의 개별 이용조건과 실제 기술적 접근 차단 여부는 미검증이며, 별도 이용 권한이 확인되기 전 자동 수집을 하지 않습니다. FnSpace는 공식 유료 재무·컨센서스 API이나 현재 개별 주가는 제공하지 않는다고 안내합니다. 이 결정은 기존 Noah 코드의 삭제를 의미하지 않습니다.

## 별도 구현에서 제외한 수집 라이브러리 (2026-12-27)

[FinanceDataReader](https://github.com/FinanceData/FinanceDataReader)와 [pykrx](https://github.com/sharebook-kr/pykrx)는 독립적인 국내 주식 시세 원천이 아니라 기존 제공처에 접근하는 오픈소스 도구이므로 신규 수집 코드 또는 의존성으로 추가하지 않습니다.

| 라이브러리 | 확인한 수집 방식 및 제외 이유 |
|---|---|
| FinanceDataReader | [원천 선택 코드](https://github.com/FinanceData/FinanceDataReader/blob/master/src/FinanceDataReader/data.py)에서 국내 개별 종목의 기본 가격 원천은 네이버이며 Yahoo도 지원합니다. KRX 종목 목록·시가총액·일부 지수 등은 [GitHub CSV 캐시](https://github.com/FinanceData/fdr_krx_data_cache)를 사용하는 방식으로 변경되었습니다. 캐시에 없는 개별 KRX 가격 및 상장폐지 종목 가격은 지원이 제한됩니다. 원천이 기존 VQL과 중복되고 캐시 데이터에 대한 별도 KRX 이용·재배포 허락도 확인되지 않았습니다. |
| pykrx | [개별 종목 일봉 구현](https://github.com/sharebook-kr/pykrx/blob/master/pykrx/stock/stock_api.py)은 기본 수정주가 요청에 네이버, 비수정주가 요청 및 주요 시장 단위 조회에 KRX를 사용합니다. [로그인·세션 관리 대응](https://github.com/sharebook-kr/pykrx/releases)은 기술적 접근 방식의 변경이지 자동 수집 권한이 아닙니다. 기존 원천과 중복됩니다. |

[KRX의 2026-12-25 이용수칙](https://data.krx.co.kr/)은 로그인 없는 통계 열람을 허용하되 자동 수집 및 무단 복제·배포를 제한합니다. [네이버 공식 안내](https://help.pay.naver.com/faq/content.help?faqId=17106)와 [Yahoo 이용약관](https://legal.yahoo.com/us/en/yahoo/terms/otos/index.html)의 제한도 라이브러리를 사용한다고 해소되지 않습니다. 오픈소스 코드 라이선스, 데이터에 기술적으로 접근 가능하다는 사실, 데이터 이용·재배포 권한은 서로 구분합니다. 이는 VQL의 구현 범위 결정이며 모든 라이브러리 이용이 불법이라는 판단은 아닙니다. 2026-12-27 공개 문서·소스코드 및 저장소 메타데이터 검토 기준이며 라이브 수집 또는 캐시 데이터의 이용 권한·실제 가용성 검증은 수행하지 않았습니다.

## 데이터 검증
| 연구 쟁점 | 필요한 검증 |
|---|---|
| 생존편향 | 날짜별 종목군 재구성 및 상장폐지 대사 |
| 가격 수정 | 기업행사 전후 원주가·수정주가 비교 |
| 거래 세션 | 정규장과 시간외 가격·거래량·거래대금 구분 |
| 과거 커버리지 | 최초·최종 유효 관측, 누락 거래일, 종목별 공백 |
| 기업행사 | 이벤트 일자 및 수정 정의를 공시와 대사 |
| 데이터 권리 | 원천별 접근 조건 및 재배포 허락 |

2026년 12월 15일 검토한 기존 원천 연구 요약입니다. 문서화된 기능과 연구 경험, 미해결 질문을 구분합니다. 이번 공개에서 새로운 라이브 수집, 전체 커버리지 감사 또는 독립적인 원천 간 검증은 수행하지 않았습니다. 원천 데이터는 배포하지 않습니다.

[주식 목록으로 돌아가기](../README.md)
