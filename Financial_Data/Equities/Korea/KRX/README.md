**한국어** | [English](README.en.md)

# KRX — 한국 주식 (수동 다운로드 참고)

> [!NOTE]
> **English version available.** [Read this page in English.](README.en.md)

> [!IMPORTANT]
> **구현 제외 — KRX 직접 자동 수집 대상 아님 (2026-12-27).** 수동 다운로드 및 공식 데이터 상품을 위한 참고 문서입니다.

KRX 공식 통계는 거래일별 종목군, 시세, 시가총액, 상장주식수 및 상장폐지 이력을 확인하는 데 유용합니다. 2026-12-25 회원제 운영 변경 이후 무료 통계 화면은 로그인 없이 조회할 수 있습니다. 다만 KRX는 웹 화면과 데이터의 자동 수집(크롤링 등) 및 무단 복제·배포를 명시적으로 금지합니다. 로그인 없이 열람 가능하다는 사실은 자동 수집 허가를 뜻하지 않습니다.

## 이용 방법

| 접근 경로 | 이 저장소의 분류 |
|---|---|
| 무료 웹 열람 | 공식 웹에서 조회하고 CSV 등 제공 파일을 수동 다운로드합니다. 크롤링 코드는 제공하지 않습니다. |
| 기존 KRX Open API | 신규 키 발급 중단 및 2027년 1분기 종료 예정. 기존 키 보유자는 최신 공지와 종료 전 이용조건을 확인해야 하며 장기 자동 수집 대상으로 채택하지 않습니다. |
| 유료 데이터 상품 | 기간별 구매 또는 구독. 해당 상품과 계약 조건에 따릅니다. |
| 공공데이터포털 | 별도 공식 API인 [FSC](../FSC/README.md)의 수집 코드를 제공합니다. KRX 직접 수집과는 구분합니다. |

## 과거 데이터 제공 범위

- 기존 KRX Open API 카탈로그: 국내 일별 매매정보 **2010-01-04 이후**.
- FSC 주식시세 API: **2020-01-02 이후**.
- KRX 수동 다운로드: 정확한 최장 제공 기간은 확인 중입니다.

상장폐지 종목 조회 기능은 과거 종목군 연구에 도움이 되지만 전체 커버리지·거래정지·상장폐지 정산 및 PIT 정확성에 대한 독립 검증을 대체하지 않습니다.

## 공식 참고 자료

- [KRX 정보데이터시스템](https://data.krx.co.kr/) — 이용수칙 및 수동 다운로드
- [전종목 시세](https://data.krx.co.kr/contents/MDC/STAT/standard/MDCSTAT015.jsp)
- [상장폐지종목 현황](https://data.krx.co.kr/contents/MDC/STAT/issue/MDCSTAT238.jsp)
- [상장폐지종목 시세 추이](https://data.krx.co.kr/contents/MDC/STAT/issue/MDCSTAT239.jsp)
- [KRX Open API 공지](https://openapi.krx.co.kr/) · [기존 서비스 목록](https://openapi.krx.co.kr/contents/OPP/INFO/service/OPPINFO004.cmd)
- [KRX 히스토리컬 데이터 상품](https://data.krx.co.kr/contents/RDC/DATAINFO/sub/historical.jsp)

원천 데이터는 배포하지 않습니다. 기존 확보 자료 및 신규 다운로드의 사용·가공·재배포는 해당 이용조건과 권한을 확인해야 합니다.

[한국 주식으로 돌아가기](../README.md)
