**한국어** | [English](README.en.md)

# 교재 학습

교재의 수학적 개념과 방법론을 바탕으로 독립적으로 작성하거나, 재배포 조건이 확인된 예제를 현재 환경에 맞게 정리한 구현입니다. 교재의 모든 장을 채우기보다 실제로 구현한 내용과 변경 사항을 공개합니다.

| 교재 | 공개 범위 |
| --- | --- |
| [Machine Learning for Asset Managers](Machine_Learning_for_Asset_Managers/) | 금융 머신러닝: 공분산, 정보 기반 거리, 군집, 레이블, 특성 중요도, 포트폴리오 구성, 다중검정 (7개 노트북) |
| [Hands-On Machine Learning, 2판](Hands_On_Machine_Learning_2nd_Edition/) | 회귀분석과 분류의 전체 실습 흐름을 오프라인 환경용으로 구성 (2개 노트북) |
| [Numerical Methods and Optimization in Finance](Numerical_Methods_and_Optimization_in_Finance/) | 미분방정식 및 유한차분법을 활용한 독립 수치 실습 |

기존 교재 자료 중 공개 권한이나 독립성이 불명확한 원본 코드·설명은 재배포하지 않습니다.

## 노트북 실행

Python 3.12 환경에서 이 디렉터리의 의존성을 설치합니다.

```sh
python -m pip install -r requirements.txt
python verify_notebooks.py --syntax-only
python verify_numerical_core.py
python verify_notebooks.py
```

두 노트북 모음은 다운로드가 필요 없는 합성 데이터 또는 scikit-learn 내장 예제를 사용합니다. 깨끗한 Python 환경에서 9개 노트북의 전체 순차 실행과 실제 Jupyter 커널 실행을 모두 검증했습니다. 자세한 환경과 실행 기록은 [검증 범위](VERIFICATION.md)를 확인하세요. 노트북에서 저장된 출력은 초기화했습니다.

[학술 구현으로 돌아가기](../README.md)
