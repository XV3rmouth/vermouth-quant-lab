**한국어** | [English](README.en.md)

# 금융 데이터

> [!NOTE]
> **English version available.** [Read this page in English.](README.en.md)

금융 데이터 원천, 수집 방법, 커버리지 및 품질에 관한 연구를 데이터 유형과 시장별로 정리합니다.

## Arthur 수집 범위
ETF 제외 대상, 개별 채권의 국채 한정, Phase 4 장중 데이터의 요청 기반 범위는 [합의된 Arthur 수집 범위](ARTHUR_COLLECTION_SCOPE.md)를 참고하세요. 아래의 넓은 데이터 분류는 원천 연구 대상이며 자동 적재 승인이 아닙니다.

| 분류 | 시장/범위 | 데이터 유형 |
|---|---|---|
| [주식](Equities/) | [한국](Equities/Korea/), [미국](Equities/US/), [일본](Equities/Japan/) | 일별 OHLCV, 수정주가, 거래대금, 시가총액, 주식수, 상장·상장폐지, 기업행사 |
| [재무](Fundamentals/) | [한국](Fundamentals/Korea/), [미국](Fundamentals/US/), [일본](Fundamentals/Japan/) | 재무상태표, 손익계산서, 현금흐름표, 공시일·정정, PIT 가용성 |
| [시장지수](Market_Indices/) | [한국](Market_Indices/Korea/), [미국](Market_Indices/US/), [일본](Market_Indices/Japan/) | 지수 수준, 수익률, 구성종목, 산출 방법 |
| [환율](Exchange_Rates/) | KRW, USD, JPY 등 주요 통화 | 과거 환율, 통화쌍, 관측일 |
| [금리](Interest_Rates/) | 국내외 금리 | 기준금리, 국채 수익률, 수익률곡선 |
| [채권](Bonds/) | 국채 및 회사채 | 가격, 수익률, 쿠폰, 만기, 기본정보 |
| [ETF](ETFs/) | 국내외 ETF | OHLCV, 순자산가치(NAV), 분배금, 기본정보 |

검증 근거가 확보되는 대로 제공처, 과거 커버리지, 수집 방식, 검증 결과 및 한계를 기록합니다. 오프라인 검증한 로컬 워크플로는 [KIS 국내 주식 과거 적재 및 일별 갱신](Equities/Korea/KIS/), [OpenDART 접수 이력](Fundamentals/Korea/OpenDART/), [금융위원회(FSC) 과거 및 일별 스크리닝](Equities/Korea/FSC/)이 있습니다. [네이버 과거 및 일별 스크리닝](Equities/Korea/Naver_Finance/)은 자동 수집 권한이 확보되지 않은 **연구용 참고 구현**으로 별도 분류합니다. 원천 데이터 미공개 재현 방식은 [데이터 품질 및 PIT 지침](DATA_QUALITY.md)을 참고하세요.

**상태:** 개발 중. 표는 목표 범위이며 실제 데이터 가용성과 라이브 검증 완료를 의미하지 않습니다. KIS 가격, OpenDART 접수 메타데이터 및 FSC 수집기는 로컬용입니다. FSC 주식시세 API는 2020년 이후 비수정주가이며 라이브 검증 대기 중입니다. [KRX 직접 접근](Equities/Korea/KRX/)은 자동 수집 대상에서 제외하며 수동 다운로드만 참고합니다. 이 저장소에서는 네이버의 공식 이용 제한에 따라 별도 권한 확보 전 실제 자동 수집 및 데이터 이용을 하지 않으며, 기존 연구용 코드를 운영 수집 원천으로 간주하지 않습니다. 원천 데이터는 공개하지 않습니다.

한국·미국·일본 공통 [Yahoo Finance (yfinance)](Equities/Yahoo_Finance/) Historical 및 Daily Screen도 **연구용 참고 구현**입니다. Yahoo의 명시적 사전 허가 없는 자동 수집은 제한되며, 라이브 수집 권한·전체 시장·가격 및 거래 세션 정확성은 미검증입니다. 특히 미국·일본의 개별 종목 시세 조회와 전체 일별 시세 접근은 실제 거래소를 대표하거나 일치한다고 보장하지 않습니다.

[메인으로 돌아가기](../README.md)
