**한국어** | [English](README.en.md)

# KRX — 한국 주식 (수동 다운로드 참고)

> [!NOTE]
> **English version available.** [Read this page in English.](README.en.md)

**상태: Vermouth Quant Lab의 직접 자동 수집 대상에서 제외 (2026-12-27).**

KRX 공식 통계는 과거 거래일별 전체 종목, 시세·시가총액·상장주식수, 상장폐지 이력을 확인하고 과거 종목군을 재구성하는 데 유용합니다. 다만 2026-12-25 회원제 운영 변경 이후 무료 통계 화면은 로그인 없이 조회할 수 있는 반면, KRX는 웹 화면 및 데이터의 자동 수집(크롤링 등)과 무단 복제·배포를 명시적으로 금지합니다. 로그인 폐지는 자동 수집 허가가 아닙니다.

## 이용 방법

- **무료 직접 접근:** KRX 웹 화면에서 조회하고 공식 다운로드 기능으로 CSV 등 제공 파일을 수동 확보합니다. 자동 크롤링 코드를 제공하지 않습니다.
- **기존 KRX Open API:** 인증키 신규 발급이 중단되었으며 공식 홈페이지는 2027년 1분기 종료 예정으로 안내합니다. 기존 인증키에 한해 종료 전 이용 조건을 확인할 수 있지만 장기 자동 수집 대상으로 채택하지 않습니다.
- **유료 데이터 상품:** 필요한 과거 기간 선택 구매 또는 구독은 별도 상품 및 계약에 따릅니다.
- **공공데이터포털:** 금융위원회의 별도 API를 이용한 자동 수집 코드는 [FSC](../FSC/README.md)에서 제공합니다. 데이터 원천이 KRX여도 접근 방식은 KRX 직접 수집이 아닙니다.

기존 KRX Open API 카탈로그의 국내 일별 매매정보 시작일은 2010-01-04이며, 금융위원회 주식시세 API는 2020-01-02부터 제공됩니다. 수동 다운로드의 정확한 최장 제공 기간은 별도 확인이 필요합니다. 상장폐지 종목 조회 기능은 과거 종목군 연구에 도움이 되지만 전체 커버리지·거래정지·상장폐지 정산 및 PIT 정확성에 대한 독립 검증을 대체하지 않습니다.

## 공식 참고 자료

- [KRX 정보데이터시스템](https://data.krx.co.kr/) — 이용수칙 및 수동 다운로드
- [전종목 시세](https://data.krx.co.kr/contents/MDC/STAT/standard/MDCSTAT015.jsp)
- [상장폐지종목 현황](https://data.krx.co.kr/contents/MDC/STAT/issue/MDCSTAT238.jsp)
- [상장폐지종목 시세 추이](https://data.krx.co.kr/contents/MDC/STAT/issue/MDCSTAT239.jsp)
- [KRX Open API 공지](https://openapi.krx.co.kr/) · [기존 서비스 목록](https://openapi.krx.co.kr/contents/OPP/INFO/service/OPPINFO004.cmd)
- [KRX 히스토리컬 데이터 상품](https://data.krx.co.kr/contents/RDC/DATAINFO/sub/historical.jsp)

원천 데이터는 배포하지 않습니다. 기존 확보 자료 및 신규 다운로드의 사용·가공·재배포는 해당 이용조건과 권한을 확인해야 합니다.

[한국 주식으로 돌아가기](../README.md)
