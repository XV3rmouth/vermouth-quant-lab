**한국어** | [English](README.en.md)

# 교재 학습

금융·통계·머신러닝 교재의 수학적 개념과 방법론을 직접 계산할 수 있도록 구현합니다. 독립적으로 작성한 실습과 재배포 가능한 라이선스에 따라 최신 실행 환경에 맞게 개선한 예제를 제공합니다.

| 교재 | 학습 내용 | 자료 형식 |
| --- | --- | --- |
| [Machine Learning for Asset Managers](Machine_Learning_for_Asset_Managers/) | 상관·공분산 구조, 정보 거리, 군집화, 금융 레이블, 특성 중요도, 포트폴리오 배분, 다중검정 | 노트북 7개 |
| [Hands-On Machine Learning, 2판](Hands_On_Machine_Learning_2nd_Edition/) | 회귀와 분류의 데이터 준비, 모형 학습 및 평가 과정 | 노트북 2개 |
| [Numerical Methods and Optimization in Finance](Numerical_Methods_and_Optimization_in_Finance/) | 미분방정식과 유한차분법을 이용한 수치해석 | Python 스크립트 |

## 실행 방법

**Jupyter 노트북 (첫 번째와 두 번째 교재)**

Python 3.12 환경에서 이 디렉터리의 공통 의존성을 설치합니다.

```sh
python -m pip install -r requirements.txt
python verify_notebooks.py --syntax-only
python verify_numerical_core.py
python verify_notebooks.py
```

마지막 명령은 9개 노트북의 코드 셀을 각각 독립적인 Python 프로세스에서 순서대로 실행합니다. 노트북을 직접 열어 학습하려면 같은 Python 환경의 Jupyter 또는 호환 편집기에서 새 커널을 선택해 위에서부터 셀을 실행하면 됩니다. 의존성 설치 후 실습에 필요한 외부 데이터를 다운로드할 필요는 없습니다.

**Python 스크립트 (세 번째 교재)**

해당 교재 페이지에 안내된 디렉터리에서 필요한 패키지를 설치하고 실습 코드와 테스트를 실행합니다.

## 검증 범위

9개 노트북 모두 지정된 의존성을 사용한 Ubuntu 환경의 전체 순차 실행 및 실제 Jupyter 커널 실행을 통과했습니다. Windows 환경은 별도로 검증하지 않았습니다. [검증 기록](VERIFICATION.md)에서 실행 환경, 테스트 및 실행 증거를 확인할 수 있습니다.

노트북에는 이전 실행 출력이 저장되어 있지 않으며, 실습 결과는 원서의 수치나 실제 금융시장의 실증 결과를 재현하기 위한 것이 아닙니다.

[학술 구현으로 돌아가기](../README.md)
