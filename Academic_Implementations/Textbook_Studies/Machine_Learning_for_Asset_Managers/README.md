**한국어** | [English](README.en.md)

# Machine Learning for Asset Managers

Marcos M. López de Prado, Cambridge University Press, 2020.

금융 머신러닝 교재의 2–8장에 제시된 개념과 코드 예제를 학습하면서, 일부 계산 과정을 검증된 Python 환경에 맞게 다시 작성한 노트북입니다. 금융 데이터의 상관구조, 레이블 생성, 특성 평가와 포트폴리오 배분 등을 작은 합성 데이터로 살펴봅니다.

## 원본과 VQL 학습용 재작성본

- [원서 (Cambridge University Press)](https://www.cambridge.org/core/elements/abs/machine-learning-for-asset-managers/6D9211305EA2E425D33A9F38D0AE3545) — 각 장의 원본 방법론과 코드 예제에 대한 출처입니다.
- [저자 출판물 목록](https://www.quantresearch.org/Publications.htm) — 저자의 원서 및 관련 연구를 확인할 수 있습니다.

저자 또는 출판사가 별도로 공개한 공식 코드 파일은 확인하지 못했습니다. 따라서 원서의 장을 원본 출처로 안내하며, 제3자 구현을 공식 원본 코드라고 표시하지 않습니다.

| 원서의 장 | 학습 주제 | VQL 학습용 노트북 |
| --- | --- | --- |
| 2 | 상관행렬의 잡음 제거와 공통 성분 분리 | [Examples.ipynb](Chapter_02/Examples.ipynb) |
| 3 | 엔트로피, 상호정보량과 정보 기반 거리 | [Examples.ipynb](Chapter_03/Examples.ipynb) |
| 4 | 상관구조 군집화와 실루엣 점수 | [Examples.ipynb](Chapter_04/Examples.ipynb) |
| 5 | 추세 탐색을 이용한 레이블 생성 | [Examples.ipynb](Chapter_05/Examples.ipynb) |
| 6 | 특성 중요도와 특성 그룹별 중요도 | [Examples.ipynb](Chapter_06/Examples.ipynb) |
| 7 | 군집 구조를 활용한 포트폴리오 배분 | [Examples.ipynb](Chapter_07/Examples.ipynb) |
| 8 | 다중검정과 테스트 데이터 과적합 | [Examples.ipynb](Chapter_08/Examples.ipynb) |

## 수정 범위

- 원서의 방법을 바탕으로 선택한 예제의 계산을 다시 작성하고, 지정된 NumPy·pandas·SciPy·scikit-learn 버전에 맞추어 실행 가능한 형태로 정리했습니다.
- 작은 합성 데이터와 일부 수치 검사를 사용하여 계산 과정을 확인할 수 있도록 했습니다. 원서의 본문, 공식 코드 파일, 원래 실험 출력은 재배포하지 않습니다.

VQL의 기여 범위는 선택한 예제의 재작성과 실행·수치 검증이며, 원서의 모든 코드나 수치 결과를 재현하지는 않습니다.

## 해석 시 유의사항

- 5장의 추세 레이블은 미래 관측값을 사용합니다. 선택된 추세의 종료 시점과 실제로 레이블을 확정할 수 있는 시점을 구분해야 합니다.
- 6장의 층화 분할은 독립적인 합성 관측값을 대상으로 하며, 금융 시계열의 시간 순서를 고려한 검증을 대신하지 않습니다.
- 배분과 다중검정 실습은 합성 자료에서 방법의 성질을 확인하는 예제입니다. 실제 투자 성과나 특정 배분 방법의 우월성을 검증하지 않습니다.

## 실행 및 검증

7개 노트북은 전체 실행을 통과했습니다. Python 환경과 실행 방법은 [교재 학습 안내](../README.md), 구체적인 실행 및 수치 검사 결과는 [검증 기록](../VERIFICATION.md)을 참고하세요.

[교재 학습으로 돌아가기](../README.md)
