**한국어** | [English](README.en.md)

# 환율

> [!NOTE]
> **English version available.** [Read this page in English.](README.en.md)

환율 시계열입니다. 분자·분모 통화, 관측 방식, 세션 시각, 단위 및 공개일을 기록합니다.

## 원천 후보
- [FRED](https://fred.stlouisfed.org/docs/api/fred/): 공식 통계 시계열, [DEXKOUS](https://fred.stlouisfed.org/series/DEXKOUS)(미국 달러당 원화) 등. 계열별 날짜 범위, 제공처 및 이용 조건 확인 필요.
- [한국은행 ECOS](https://ecos.bok.or.kr/): 한국 공식 경제통계. 적절한 환율 계열 및 승인된 수집 인터페이스 검증 필요.

환율 호가, 고시환율, 현물 종가 및 수익률 환산용 시계열은 자동으로 동일하지 않습니다. 데이터 결합 전 환율 관측과 주식시장 세션을 정렬합니다. 이후 변경 가능성이 있다면 과거 빈티지 또는 공개시점이 중요합니다. 수집 코드 및 라이브 검증은 대기 중이며 데이터는 배포하지 않습니다.

[금융 데이터로 돌아가기](../README.md)
