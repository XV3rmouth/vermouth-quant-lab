**한국어** | [English](README.en.md)

# Machine Learning for Asset Managers

Marcos M. López de Prado, Cambridge University Press, 2020. [도서 페이지](https://www.cambridge.org/core/books/machine-learning-for-asset-managers/6D9211305EA2E425D33A9F38D0AE3545).

기존 개인 학습 노트에서 정리한 독립 교육용 구현을 선별했습니다. 원서의 공식 노트북이나 원본 문장을 재배포하지 않으며, 작은 합성 데이터 예제를 통해 방법론을 확인합니다.

| 장 | 학습 주제 | 구현 |
| --- | --- | --- |
| 2 | 공분산 잡음 제거 및 공통 성분 분리 | [노트북](Chapter_02/Examples.ipynb) |
| 3 | 정보 기반 거리 | [노트북](Chapter_03/Examples.ipynb) |
| 4 | 상관행렬 군집화 | [노트북](Chapter_04/Examples.ipynb) |
| 5 | 추세 탐색 레이블 | [노트북](Chapter_05/Examples.ipynb) |
| 6 | 특성 중요도 | [노트북](Chapter_06/Examples.ipynb) |
| 7 | 군집 기반 포트폴리오 배분 | [노트북](Chapter_07/Examples.ipynb) |
| 8 | 다중검정과 표본외 과적합 | [노트북](Chapter_08/Examples.ipynb) |

## 정비 내용

- 원서의 설명과 이전 실행 출력 대신 학습 목적, 검증 조건 및 한계를 명시했습니다.
- 정보 기반 거리의 정의되지 않는 경우, 군집 품질 계산, 추세 레이블의 시점 구분, 검증용 층화 분할, 독립 정규 최대값 시뮬레이션을 정비했습니다.
- 합성 입력에 대한 수치 조건 검사 셀을 추가했습니다. 시계열 자료의 미래정보 누출이나 실제 투자 성과를 검증하는 실험이 아닙니다.
- 환경 설정 및 실행 검증 상태는 [교재 학습 안내](../README.md)와 [검증 범위](../VERIFICATION.md)를 참고하세요.

[교재 학습으로 돌아가기](../README.md)
