**한국어** | [English](README.en.md)

# Machine Learning for Asset Managers

Marcos M. López de Prado, Cambridge University Press, 2020.

금융 머신러닝 교재의 2–8장을 공부하며 다룬 개념을 별도로 설계한 Python 실습입니다. 원서의 장별 코드를 업데이트하거나 번역한 자료가 아니라, 공분산 추정, 정보 거리, 자산 군집, 레이블, 특성 중요도, 그룹 배분, 다중검정 등의 개념을 독립적인 합성 데이터 실험으로 탐색합니다.

## 원서 및 참고 자료

- [원서 (Cambridge University Press)](https://www.cambridge.org/core/elements/abs/machine-learning-for-asset-managers/6D9211305EA2E425D33A9F38D0AE3545)
- [저작권 안내 (출판사)](https://assets.cambridge.org/97811087/92899/copyright/9781108792899_copyright_info.pdf)
- [저자 출판물 목록](https://www.quantresearch.org/Publications.htm) · [저자의 알고리즘 및 공개 구현 안내](https://www.quantresearch.org/Software.htm)

원서의 방법론과 원저자의 학술적 기여를 참고합니다. 공식 코드 파일의 재배포 또는 수정 허락은 확인되지 않았으므로 원서의 코드 스니펫, 본문, 그림, 데이터와 결과를 포함하지 않았습니다. 아래 실습은 교재의 학습 주제와 연결되지만 기존 교재 코드나 개인 수정본을 바탕으로 작성한 것이 아닙니다.

## 학습 범위

| 원서의 장 | 독립 실습 내용 | 노트북 |
| --- | --- | --- |
| 2 | 공분산 추정의 안정성과 공통 방향 제거 | [Examples.ipynb](Chapter_02/Examples.ipynb) |
| 3 | 이산확률표를 이용한 상관계수와 정보 거리 비교 | [Examples.ipynb](Chapter_03/Examples.ipynb) |
| 4 | 상관 거리 기반 계층 군집과 독립 표본 안정성 | [Examples.ipynb](Chapter_04/Examples.ipynb) |
| 5 | 미래 추세 레이블과 정보 확정 시점 | [Examples.ipynb](Chapter_05/Examples.ipynb) |
| 6 | 상관된 특성의 개별·그룹 순열 중요도 | [Examples.ipynb](Chapter_06/Examples.ipynb) |
| 7 | 그룹 내부 동일비중과 그룹 간 역분산 배분 | [Examples.ipynb](Chapter_07/Examples.ipynb) |
| 8 | 다중검정과 독립 확인 표본의 오류율 | [Examples.ipynb](Chapter_08/Examples.ipynb) |

## 구현의 범위와 한계

- 2장의 예제는 고유값 하한 및 공통 방향 제거를 다룹니다. 원서의 잡음 제거·detoning 구현을 재현하지 않습니다.
- 4장은 계층적 군집화로 독립 표본 사이의 안정성을 비교합니다. 원서의 최적 군집 수(ONC) 알고리즘을 구현한 자료가 아닙니다.
- 5장의 미래 추세 레이블은 지도학습의 목표변수입니다. 선택한 종료 시점과 레이블에 필요한 정보가 모두 확보되는 시점을 구분합니다.
- 6장의 순열 중요도는 합성 자료에서 학습 모형의 특성 의존성을 살펴보는 예제이며 인과관계를 의미하지 않습니다.
- 7장은 단순한 2단계 그룹 배분을, 8장은 통계적 다중검정의 오류율을 다룹니다. 원서의 NCO 또는 Sharpe 비율 실험을 재현하지 않으며 실제 투자 성과를 검증하는 자료도 아닙니다.

## 실행 및 검증

[교재 공통 환경과 실행 방법](../README.md)을 참고하세요. 각 예제는 독립 실행할 수 있으며 고정 시드로 생성한 합성 자료 또는 직접 구성한 이산확률 자료와 수치 조건 검사를 포함합니다. 실제 실행 결과는 [검증 기록](../VERIFICATION.md)에 제시합니다.

[교재 학습으로 돌아가기](../README.md)
