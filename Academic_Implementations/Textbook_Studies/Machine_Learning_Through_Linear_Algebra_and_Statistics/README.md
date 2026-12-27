**한국어** | [English](README.en.md)

# 선형대수와 통계학으로 배우는 머신러닝 with 파이썬

장철원 저, 비제이퍼블릭, 2021.

이 교재를 공부한 15개 주제에 대해 별도로 작성한 Python 학습 예제입니다. 공식 예제의 수정본이나 원본의 재배포가 아닙니다. 교재의 방법론은 원저자와 해당 분야의 기존 연구에 기반하며, 새로운 알고리즘 또는 교재 개발을 주장하지 않습니다.

- [출판사 공식 예제 저장소](https://github.com/bjpublic/MachineLearning)
- [참조한 공식 예제 버전](https://github.com/bjpublic/MachineLearning/tree/f6e04995802b49c5841a917a178dbf43f58a9f44)

공식 저장소에서 명시적인 재배포 라이선스를 확인하지 못했으므로, 공식 코드와 기존 개인 수정본 대신 합성 데이터와 별도로 작성한 실습 코드를 제공합니다. 아래 원본 링크를 통해 교재 예제를 직접 확인할 수 있습니다.

## 학습 범위

### 8장 지도학습

| 학습 주제 | 실습 내용 | 독립 작성 예제 | 공식 원본 |
| --- | --- | --- | --- |
| K-nearest neighbors | k 선택과 표준화 | [노트북](Chapter_08/08_03_KNN.ipynb) | [원본](https://github.com/bjpublic/MachineLearning/blob/f6e04995802b49c5841a917a178dbf43f58a9f44/08%EC%9E%A5_%EC%A7%80%EB%8F%84%ED%95%99%EC%8A%B5_3%EC%A0%88_k%EC%B5%9C%EA%B7%BC%EC%A0%91%EC%9D%B4%EC%9B%83.ipynb) |
| Linear regression and regularization | 최소제곱·정규화 회귀 | [노트북](Chapter_08/08_04_Linear_Regression.ipynb) | [원본](https://github.com/bjpublic/MachineLearning/blob/f6e04995802b49c5841a917a178dbf43f58a9f44/08%EC%9E%A5_%EC%A7%80%EB%8F%84%ED%95%99%EC%8A%B5_4%EC%A0%88_%EC%84%A0%ED%98%95%ED%9A%8C%EA%B7%80%EB%B6%84%EC%84%9D.ipynb) |
| Logistic regression and threshold selection | 학습 데이터에서 분류 임계값 선택 | [노트북](Chapter_08/08_05_Logistic_Regression.ipynb) | [원본](https://github.com/bjpublic/MachineLearning/blob/f6e04995802b49c5841a917a178dbf43f58a9f44/08%EC%9E%A5_%EC%A7%80%EB%8F%84%ED%95%99%EC%8A%B5_5%EC%A0%88_%EB%A1%9C%EC%A7%80%EC%8A%A4%ED%8B%B1%ED%9A%8C%EA%B7%80%EB%B6%84%EC%84%9D.ipynb) |
| Gaussian naive Bayes | 사후 확률과 혼동행렬 | [노트북](Chapter_08/08_06_Naive_Bayes.ipynb) | [원본](https://github.com/bjpublic/MachineLearning/blob/f6e04995802b49c5841a917a178dbf43f58a9f44/08%EC%9E%A5_%EC%A7%80%EB%8F%84%ED%95%99%EC%8A%B5_6%EC%A0%88_%EB%82%98%EC%9D%B4%EB%B8%8C%EB%B2%A0%EC%9D%B4%EC%A6%88.ipynb) |
| Decision tree pruning | 비용 복잡도 가지치기 | [노트북](Chapter_08/08_07_Decision_Tree.ipynb) | [원본](https://github.com/bjpublic/MachineLearning/blob/f6e04995802b49c5841a917a178dbf43f58a9f44/08%EC%9E%A5_%EC%A7%80%EB%8F%84%ED%95%99%EC%8A%B5_7%EC%A0%88_%EC%9D%98%EC%82%AC%EA%B2%B0%EC%A0%95%EB%82%98%EB%AC%B4.ipynb) |
| Support vector machines | 선형·RBF 커널 비교 | [노트북](Chapter_08/08_08_SVM.ipynb) | [원본](https://github.com/bjpublic/MachineLearning/blob/f6e04995802b49c5841a917a178dbf43f58a9f44/08%EC%9E%A5_%EC%A7%80%EB%8F%84%ED%95%99%EC%8A%B5_8%EC%A0%88_%EC%84%9C%ED%8F%AC%ED%8A%B8%EB%B2%A1%ED%84%B0%EB%A8%B8%EC%8B%A0.ipynb) |
| Stratified cross-validation | 교차검증 분할과 점수 변동 | [노트북](Chapter_08/08_09_Cross_Validation.ipynb) | [원본](https://github.com/bjpublic/MachineLearning/blob/f6e04995802b49c5841a917a178dbf43f58a9f44/08%EC%9E%A5_%EC%A7%80%EB%8F%84%ED%95%99%EC%8A%B5_9%EC%A0%88_%ED%81%AC%EB%A1%9C%EC%8A%A4%EB%B0%B8%EB%A6%AC%EB%8D%B0%EC%9D%B4%EC%85%98.ipynb) |

### 9장 앙상블

| 학습 주제 | 실습 내용 | 독립 작성 예제 | 공식 원본 |
| --- | --- | --- | --- |
| Soft voting | 확률 평균으로 앙상블 예측 | [노트북](Chapter_09/09_02_Voting.ipynb) | [원본](https://github.com/bjpublic/MachineLearning/blob/f6e04995802b49c5841a917a178dbf43f58a9f44/09%EC%9E%A5_%EC%95%99%EC%83%81%EB%B8%94_2%EC%A0%88_%EB%B3%B4%ED%8C%85.ipynb) |
| Random forest | 특성 표본추출과 중요도 | [노트북](Chapter_09/09_03_1_Random_Forest.ipynb) | [원본](https://github.com/bjpublic/MachineLearning/blob/f6e04995802b49c5841a917a178dbf43f58a9f44/09%EC%9E%A5_%EC%95%99%EC%83%81%EB%B8%94_3%EC%A0%88_1_%EB%9E%9C%EB%8D%A4%ED%8F%AC%EB%A0%88%EC%8A%A4%ED%8A%B8.ipynb) |
| Bagging | 단일 트리와 배깅 비교 | [노트북](Chapter_09/09_03_2_Bagging.ipynb) | [원본](https://github.com/bjpublic/MachineLearning/blob/f6e04995802b49c5841a917a178dbf43f58a9f44/09%EC%9E%A5_%EC%95%99%EC%83%81%EB%B8%94_3%EC%A0%88_2_%EB%B0%B0%EA%B9%85.ipynb) |
| AdaBoost | 얕은 트리 부스팅과 학습률 | [노트북](Chapter_09/09_04_1_AdaBoost.ipynb) | [원본](https://github.com/bjpublic/MachineLearning/blob/f6e04995802b49c5841a917a178dbf43f58a9f44/09%EC%9E%A5_%EC%95%99%EC%83%81%EB%B8%94_4%EC%A0%88_1_adaboost.ipynb) |
| Gradient boosting | 검증 분할에서 부스팅 단계 선택 | [노트북](Chapter_09/09_04_2_Gradient_Boosting.ipynb) | [원본](https://github.com/bjpublic/MachineLearning/blob/f6e04995802b49c5841a917a178dbf43f58a9f44/09%EC%9E%A5_%EC%95%99%EC%83%81%EB%B8%94_4%EC%A0%88_2_gradient_boost.ipynb) |
| Stacking | 교차검증 예측을 이용한 메타 모형 | [노트북](Chapter_09/09_05_Stacking.ipynb) | [원본](https://github.com/bjpublic/MachineLearning/blob/f6e04995802b49c5841a917a178dbf43f58a9f44/09%EC%9E%A5_%EC%95%99%EC%83%81%EB%B8%94_5%EC%A0%88_%EC%8A%A4%ED%83%9C%ED%82%B9.ipynb) |

### 10장 차원축소

| 학습 주제 | 실습 내용 | 독립 작성 예제 | 공식 원본 |
| --- | --- | --- | --- |
| Principal component analysis | 설명분산 및 학습 데이터 기반 차원축소 | [노트북](Chapter_10/10_02_PCA.ipynb) | [원본](https://github.com/bjpublic/MachineLearning/blob/f6e04995802b49c5841a917a178dbf43f58a9f44/10%EC%9E%A5_%EC%B0%A8%EC%9B%90%EC%B6%95%EC%86%8C_2%EC%A0%88_%EC%A3%BC%EC%84%B1%EB%B6%84%EB%B6%84%EC%84%9D%28PCA%29.ipynb) |
| Kernel PCA | 비선형 데이터의 커널 차원축소 | [노트북](Chapter_10/10_03_Kernel_PCA.ipynb) | [원본](https://github.com/bjpublic/MachineLearning/blob/f6e04995802b49c5841a917a178dbf43f58a9f44/10%EC%9E%A5_%EC%B0%A8%EC%9B%90%EC%B6%95%EC%86%8C_3%EC%A0%88_%EC%BB%A4%EB%84%90_PCA.ipynb) |

8–10장의 위 15개 주제만 포함합니다. 나머지 장은 이 자료의 공개 범위에 포함하지 않습니다.

## 실행 및 검증

[교재 공통 Python 환경](../README.md#실행-방법)을 사용합니다. 합성 데이터 생성에 고정 시드를 적용하고, 모형·하이퍼파라미터 선택에는 학습 데이터만 사용합니다. 일부 예제는 성능 비교를 위해 사전에 정해진 모형을 최종 테스트 데이터에서 함께 평가하며, 해당 점수로 모형을 다시 선택하지 않습니다. 각 노트북에는 실행 가능성과 수치 조건을 확인하는 검사가 포함되어 있습니다.

실행 결과와 검증 환경은 [검증 기록](../VERIFICATION.md)을 참고하세요. 합성 데이터의 예시 점수는 실제 금융시장 성과 또는 원서의 수치 재현을 의미하지 않습니다.

[교재 학습으로 돌아가기](../README.md)
