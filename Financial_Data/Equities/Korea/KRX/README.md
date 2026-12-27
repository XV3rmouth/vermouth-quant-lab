**한국어** | [English](README.en.md)

# KRX — 한국 주식

> [!NOTE]
> **English version available.** [Read this page in English.](README.en.md)

## 데이터 커버리지 및 연구 경험
거래소 공식 통계는 과거 종목군 재구성과 가격·거래활동 교차 검증에 유용합니다. 기존 Open API 카탈로그의 국내 주식 일별 매매 데이터는 2010-01-04부터로 안내되었으며, 별도 웹이나 라이선스 상품의 커버리지와 같다고 볼 수 없습니다.

기존 연구에서 날짜별 종목 스냅샷 및 상장폐지 정보를 사용했습니다. 현재 종목 마스터만으로 생존편향 없는 과거 종목군을 구성할 수 없습니다. 과거 수정주가 커버리지 및 시장 상태 플래그는 중요 미해결 사항입니다. 정규장 가격과 시간외 거래 포함 활동은 구분해야 합니다.

2026-12-15 검토한 제공처 공지에는 2026-12-25 웹 로그인 요구 변경 및 2027-01-29 기존 Open API 종료 계획이 있었습니다. 당시 예정 사항이며 실제 이행 검증 결과는 아닙니다. 이용 전 최신 공지를 확인하세요.

## Python 활용
공식 통계 인터페이스에서 승인된 다운로드·API 옵션을 확인하고 시장, 관측일, 필드를 선택합니다. 종목 식별자와 세션 정의를 보존하세요. 현재 허용 접근 방법과 권리 확인이 필요하여 직접 자동 수집을 구현하지 않았습니다. 기존 조사에서 [금융위원회 주식시세정보 API](https://www.data.go.kr/data/15094808/openapi.do)를 후보로 확인했으며, 이용 전 상품별 커버리지·갱신 시점·라이선스를 확인합니다. 로그인 요구 변경은 대량 수집 또는 재배포 허가가 아닙니다.

독립 예제를 공개하거나 테스트하지 않았습니다.

## 참고
- [KRX 정보데이터시스템](https://data.krx.co.kr/)
- [KRX Open API 카탈로그](https://openapi.krx.co.kr/contents/OPP/INFO/service/OPPINFO004.cmd)
- [KRX 공지](https://openapi.krx.co.kr/contents/OPP/MAIN/main/index.cmd)
- [KRX 웹 약관](https://data.krx.co.kr/contents/MDC/INFO/informationController/MDCINFO003.cmd)

[한국 주식으로 돌아가기](../README.md)
