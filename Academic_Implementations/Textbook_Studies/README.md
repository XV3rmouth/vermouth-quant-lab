**한국어** | [English](README.en.md)

# 교재 학습 (Textbook Studies)

금융·통계·머신러닝 교재를 공부하면서 정리한 예제를 검증된 Python 실행 환경에 맞게 수정하거나 다시 작성한 자료입니다. 교재에서 제시한 방법론은 원저자에게 출처를 밝히며, 이 저장소에서는 예제의 실행 호환성 개선, 재작성 및 검증 범위를 기록합니다.

각 교재 페이지에서 원서와 공식 예제(확인 가능한 경우), 학습용 자료 및 수정·독립 작성 범위를 확인할 수 있습니다.

## 교재 및 실습 목록

| 교재 | 학습 내용 | 학습 자료 | 원본 자료 |
| --- | --- | --- | --- |
| [Machine Learning for Asset Managers](Machine_Learning_for_Asset_Managers/) | 금융 머신러닝: 상관구조, 군집화, 레이블, 특성 중요도, 포트폴리오 배분, 다중검정 | 독립 작성 Python 노트북 7개 (2–8장) | [원서](https://www.cambridge.org/core/elements/abs/machine-learning-for-asset-managers/6D9211305EA2E425D33A9F38D0AE3545) |
| [Hands-On Machine Learning, 2판](Hands_On_Machine_Learning_2nd_Edition/) | 회귀와 분류: 데이터 준비, 모형 학습, 평가 | Python 노트북 2개 (2–3장) | [저자 공식 노트북](https://github.com/ageron/handson-ml2) |
| [Numerical Methods and Optimization in Finance, 초판](Numerical_Methods_and_Optimization_in_Finance/) | 미분방정식과 옵션 가격의 수치 근사 | 독립 작성 Python 스크립트 (4장) | [저자 공식 MATLAB 예제](https://gitlab.com/NMOF/NMOF1-Code/-/tree/f63934ead29ea58cf46b836474f6effa57739b81/C-FiniteDifferences/M) |
| [선형대수와 통계학으로 배우는 머신러닝 with 파이썬](Machine_Learning_Through_Linear_Algebra_and_Statistics/) | 지도학습, 앙상블, 차원축소 | 독립 작성 Python 노트북 15개 (8–10장) | [출판사 공식 예제](https://github.com/bjpublic/MachineLearning) |

학습 자료는 원본과 동일한 파일이나 교재 전체의 복제본이 아닙니다. 공식 소스 코드를 수정한 경우 해당 라이선스를 따르며, 원본 파일을 재배포하지 않는 경우에는 원서 또는 저자가 공개한 자료를 링크로 안내합니다.

## 원본 자료와 라이선스

- **Hands-On Machine Learning (2판):** 공식 코드의 Apache 2.0 라이선스 사본 및 수정 범위를 포함합니다. 3장 사용 데이터의 원출처와 CC BY 4.0을 안내합니다.
- **Machine Learning for Asset Managers, Numerical Methods and Optimization in Finance, 선형대수와 통계학으로 배우는 머신러닝 with 파이썬:** 원서 및 공식 예제(확인 가능한 경우)는 참조 링크로 제공하며, 별도로 작성한 학습 실습만 포함합니다. 원본 코드의 수정·재배포 허락을 주장하지 않습니다.

교재별 출처와 이용 범위는 각 README에 기록합니다. 서로 다른 원본 자료의 라이선스가 전체 저장소 또는 다른 교재 자료에 일괄 적용되는 것은 아닙니다.

## 실행 방법

### Jupyter 노트북

세 교재의 노트북은 공통 Python 3.12 환경을 사용합니다. 이 디렉터리(`Academic_Implementations/Textbook_Studies`)에서 다음 명령으로 의존성을 설치하세요.

```sh
python -m pip install -r requirements.txt
```

Jupyter 또는 호환 편집기에서 같은 Python 환경의 새 커널을 선택하고, 원하는 노트북을 연 다음 위에서부터 셀을 실행합니다. 의존성 설치 후 실습용 데이터를 외부에서 다운로드할 필요는 없습니다.

전체 노트북의 일괄 실행 및 수치 검사를 수행하려면 다음 명령을 사용하세요.

```sh
python verify_notebooks.py --syntax-only
python verify_numerical_core.py
python verify_notebooks.py
```

마지막 명령은 24개 노트북을 각각 독립된 Python 프로세스에서 순서대로 실행합니다.

### 수치해석 Python 스크립트

수치해석 교재(Numerical Methods and Optimization in Finance)는 노트북이 아닌 Python 스크립트와 단위 테스트를 제공합니다. [교재별 실행 방법](Numerical_Methods_and_Optimization_in_Finance/)을 참고하세요.

## 검증 범위

총 24개 노트북은 지정된 의존성으로 Ubuntu에서 독립 Python 프로세스 실행 및 실제 Jupyter 커널 실행(74개 코드 셀)을 모두 통과했습니다. 금융 머신러닝 독립 실습의 수치 검사 7개, 수치해석 스크립트 및 단위 테스트 3개도 통과했습니다. Windows 환경은 별도로 검증하지 않았습니다. 정확한 버전과 실행 증거는 [검증 기록](VERIFICATION.md)을 참고하세요.

노트북에는 이전 실행 출력이 저장되어 있지 않습니다. 검증은 제공된 예제의 실행 가능성과 일부 수치 조건을 확인하기 위한 것이며, 원서의 수치 결과나 실제 시장에서의 투자 성과를 재현했다는 의미는 아닙니다.

[학술 구현으로 돌아가기](../README.md)
