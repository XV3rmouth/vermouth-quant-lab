**한국어** | [English](README.en.md)

# 평균–분산 포트폴리오 배분

> [!NOTE]
> **English version available.** [Read this page in English.](README.en.md)

**상태: 진행 중 — 수치해석 방법 구현, 새로운 실증 성과 주장 없음.**

## 설명
합성 비중 벡터 및 제약 조건이 있는 평균–분산 효율적 투자선으로 매수 전용 포트폴리오를 비교합니다. 과거 평균과 공분산을 연율화하고, 시드가 지정된 심플렉스 비중을 추출하며 SLSQP 및 사용자 비중 제약으로 목표 수익률의 분산을 최소화합니다.

## 결론
예산 제약과 비중 범위를 명시적으로 확인합니다. 제약과 과거 적률은 미래 성과를 확립하지 않습니다. 실제 투자 종목군에서 최적화 전략을 검증하지 않았습니다.

## 실행
[의존성](requirements.txt)을 설치한 후 이 폴더에서 실행합니다.
```bash
python -m unittest discover -s tests -v
```
합성 수익률 예시:
```python
import numpy as np
import pandas as pd
from allocation import efficient_frontier, sampled_portfolios

returns = pd.DataFrame(np.random.default_rng(42).normal(0.0002, 0.01, (500, 3)), columns=["A", "B", "C"])
print(efficient_frontier(returns, points=5, upper=0.7))
print(sampled_portfolios(returns, samples=5, seed=42))
```
날짜와 자산이 고유한 완전한 소수 단순수익률 패널을 사용합니다. 일별 연율화 기본값은 252입니다. 모의 포트폴리오 집합은 정확한 효율적 투자선이 아닙니다. 금융 실험은 평가 기간 이전 정보만으로 적률을 추정하고 추정오차, 회전율, 유동성, 비용을 별도 검증합니다. `rebalance_plan`은 현금 포함 명목가치 차이를 계산하며 주문 지시, API 및 계좌 연결은 없습니다.

## 출처
저자의 독립 포트폴리오 연구 도구에서 수치 모듈 및 회귀 테스트를 수정했습니다. 방법론 참고: [Stock Analysis in Python](https://github.com/INVESTAR/StockAnalysisInPython), [Quantitative Investment Portfolio](https://github.com/hyunyulhenry/quant_py). 교재 원문, 금융 데이터 또는 외부 최적화 구현은 포함하지 않습니다.

[포트폴리오 관리로 돌아가기](../README.md)
