**한국어** | [English](README.en.md)

# Hands-On Machine Learning, 2판

Aurélien Géron, *Hands-On Machine Learning with Scikit-Learn, Keras, and TensorFlow*, 2판 (2019).

저자의 2판 공식 노트북을 참고하여 회귀와 분류 실습의 일부를 검증된 Python 환경에 맞게 수정·재구성했습니다. 원저자의 학습 흐름을 따르되, 외부 데이터를 다운로드하지 않고 실행할 수 있는 간결한 예제로 정리했습니다.

## 원본과 학습용 수정본

[원서 (O'Reilly)](https://www.oreilly.com/library/view/hands-on-machine-learning/9781492032632/) · [저자 공식 예제 저장소](https://github.com/ageron/handson-ml2)

| 장 | 학습 내용 | 저자 원본 노트북 | 학습용 수정본 |
| --- | --- | --- | --- |
| 2 | 회귀 프로젝트: 데이터 분할, 전처리 파이프라인, 모형 비교와 평가 | [02_end_to_end_machine_learning_project.ipynb](https://github.com/ageron/handson-ml2/blob/master/02_end_to_end_machine_learning_project.ipynb) | [Regression.ipynb](Chapter_02/Regression.ipynb) |
| 3 | 분류: 층화 분할, 교차검증, 정밀도·재현율, 분류 임계값 | [03_classification.ipynb](https://github.com/ageron/handson-ml2/blob/master/03_classification.ipynb) | [Classification.ipynb](Chapter_03/Classification.ipynb) |

## 수정 범위

- **2장:** 원본 주택 데이터 대신 합성 주택 데이터를 사용하고, 전처리 파이프라인과 학습·평가 흐름을 재구성했습니다. 모형은 훈련 데이터의 교차검증으로 비교하며, 전처리는 각 훈련 분할에서만 학습합니다.
- **3장:** 원본 MNIST 대신 scikit-learn의 내장 8×8 손글씨 숫자 자료를 사용합니다. 숫자 5와 나머지를 분류하고, 훈련 데이터의 교차검증 예측 점수로 분류 임계값을 선택합니다.
- **공통:** 지정된 라이브러리 버전에 맞추어 실행 환경과 평가 API를 정리했습니다. 두 실습 모두 최종 평가용 데이터는 모형 또는 임계값 선택에 사용하지 않습니다.

원본 노트북의 전체 내용을 업데이트한 것이 아니며, 원서의 데이터 및 수치 결과를 그대로 재현하지 않습니다.

## 실행 및 검증

Python 환경 설정과 전체 노트북 실행 방법은 [교재 학습 안내](../README.md)를 참고하세요. 두 노트북 모두 전체 실행을 통과했으며, 검증 환경과 결과는 [검증 기록](../VERIFICATION.md)에 정리되어 있습니다.

## 출처 및 라이선스

원본 예제의 저자는 Aurélien Géron이며, 공식 코드의 [Apache License 2.0](https://github.com/ageron/handson-ml2/blob/master/LICENSE)에 따라 [라이선스 사본](LICENSE)을 포함합니다. 이 저장소의 기여 범위는 위에 명시한 학습용 수정 및 재구성입니다. 공식 코드의 라이선스가 교재 본문이나 외부 데이터의 재배포 권한까지 부여하는 것은 아닙니다.

### 3장 사용 데이터

손글씨 숫자 자료는 scikit-learn의 [`load_digits`](https://scikit-learn.org/stable/modules/generated/sklearn.datasets.load_digits.html)를 통해 읽습니다. 원출처는 E. Alpaydin과 C. Kaynak (1998), *Optical Recognition of Handwritten Digits*, UCI Machine Learning Repository ([DOI: 10.24432/C50P49](https://doi.org/10.24432/C50P49))이며, [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/) 라이선스가 표시되어 있습니다. 해당 자료의 원본 파일이나 이미지 및 실행 출력은 이 저장소에서 재배포하지 않습니다.

[교재 학습으로 돌아가기](../README.md)
