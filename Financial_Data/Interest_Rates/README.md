**한국어** | [English](README.en.md)

# 금리

> [!NOTE]
> **English version available.** [Read this page in English.](README.en.md)

정책금리, 국채 수익률 및 수익률곡선 관련 지표.

## 원천 후보
- [FRED](https://fred.stlouisfed.org/docs/api/fred/): 공식 통계와 메타데이터. 국채 스프레드 [T10Y2Y](https://fred.stlouisfed.org/series/T10Y2Y), [T10Y3M](https://fred.stlouisfed.org/series/T10Y3M) 및 기대인플레이션 손익분기 계열 [T10YIE](https://fred.stlouisfed.org/series/T10YIE)를 조사했습니다. 손익분기 인플레이션은 명목 정책금리가 아닙니다. 계열별 정의, 빈도, 단위, 원천이 다릅니다.
- [한국은행 ECOS](https://ecos.bok.or.kr/): 한국 공식 경제통계. 적절한 계열, API 계약, 과거 커버리지 및 권한의 별도 검증 필요.

예측 연구에서 과거 관측값은 당시 가용한 값과 항상 같지 않습니다. 가능할 경우 [FRED 실시간 기간](https://fred.stlouisfed.org/docs/api/fred/realtime_period.html) 또는 적절한 공개·빈티지 기록을 사용합니다. 계열별 공개 지연과 권리 확인이 필요하며 재현 코드와 라이브 수집 테스트는 대기 중입니다. 데이터는 배포하지 않습니다.

[금융 데이터로 돌아가기](../README.md)
