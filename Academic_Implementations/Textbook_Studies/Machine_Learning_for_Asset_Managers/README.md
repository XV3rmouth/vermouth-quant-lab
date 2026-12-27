**한국어** | [English](README.en.md)

# Machine Learning for Asset Managers

Marcos M. López de Prado, Cambridge University Press, 2020. [도서 페이지](https://www.cambridge.org/core/books/machine-learning-for-asset-managers/6D9211305EA2E425D33A9F38D0AE3545)

금융 데이터의 상관·공분산 구조, 정보량, 레이블 생성, 특성 평가, 포트폴리오 배분 및 다중검정 방법을 Python으로 실습합니다. 교재의 방법론을 바탕으로 합성 데이터를 사용하는 독립적인 교육용 예제를 작성했습니다.

## 실습 구성

| 장 | 학습 주제 | 구현 |
| --- | --- | --- |
| 2 | 상관행렬의 잡음 제거와 공통 성분 분리 | [노트북](Chapter_02/Examples.ipynb) |
| 3 | 엔트로피, 상호정보량과 정보 기반 거리 | [노트북](Chapter_03/Examples.ipynb) |
| 4 | 상관구조의 군집화와 실루엣 점수 | [노트북](Chapter_04/Examples.ipynb) |
| 5 | 추세 탐색을 이용한 레이블 생성 | [노트북](Chapter_05/Examples.ipynb) |
| 6 | 특성 중요도와 특성 그룹별 중요도 평가 | [노트북](Chapter_06/Examples.ipynb) |
| 7 | 군집 구조를 활용한 포트폴리오 배분 | [노트북](Chapter_07/Examples.ipynb) |
| 8 | 다중검정과 테스트 데이터 과적합 | [노트북](Chapter_08/Examples.ipynb) |

## 해석 시 유의사항

- 추세 탐색 실습에서는 레이블에 선택된 구간의 종료 시점과 레이블을 확정할 수 있는 시점을 구분합니다. 레이블은 평가 대상 구간의 미래 관측값을 사용하므로 그 정보를 관측하기 전에는 알 수 없습니다.
- 특성 중요도 실습의 층화 분할은 독립적인 합성 관측값을 대상으로 하며, 시계열 검증 절차를 대신하지 않습니다.
- 배분 및 다중검정 실습은 합성 자료에서 방법의 성질을 확인하는 예제입니다. 실제 투자 성과나 특정 배분 방법의 우월성을 검증하지 않습니다.

## 실행 및 출처

7개 노트북의 실행 환경과 수치 검사 및 실행 검증 기록은 [교재 학습 안내](../README.md)와 [검증 범위](../VERIFICATION.md)를 참고하세요.

이 자료는 원서의 공식 코드나 본문을 재배포하지 않으며, 교재의 전체 내용이나 원래 실험 결과를 재현하는 자료가 아닙니다.

[교재 학습으로 돌아가기](../README.md)
