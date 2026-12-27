**한국어** | [English](README.en.md)

# Hands-On Machine Learning, 2판

Aurélien Géron, *Hands-On Machine Learning with Scikit-Learn, Keras, and TensorFlow*, 2판. [공식 예제 저장소](https://github.com/ageron/handson-ml2).

기존 학습 노트의 2장과 3장에서 핵심 실습을 선별해 오프라인에서 실행 가능하도록 재구성했습니다. 원서의 전체 장을 재현하거나 공식 노트북을 대체하는 자료가 아닙니다.

| 장 | 주제 | 구현 |
| --- | --- | --- |
| 2 | 회귀분석: 데이터 분할, 전처리 파이프라인, 모형 비교와 최종 평가 | [노트북](Chapter_02/Regression.ipynb) |
| 3 | 분류: 층화 분할, 교차검증, 정밀도·재현율과 분류 임계값 | [노트북](Chapter_03/Classification.ipynb) |

## 변경 사항

- 외부 주택 데이터, MNIST 다운로드, 원본 이미지와 과거 출력을 제외했습니다.
- 2장은 합성 주택형 데이터를, 3장은 scikit-learn 내장 8×8 숫자 자료를 사용합니다. 기존 데이터와 결과 수치는 재현하지 않습니다.
- 최신 전처리 파이프라인 및 평가 API를 사용하고 검증용 분할 안에서 전처리를 학습합니다. 최종 평가 자료는 모형 또는 임계값 선택에 사용하지 않습니다.
- 실행 환경과 검증 상태는 [교재 학습 안내](../README.md), [검증 범위](../VERIFICATION.md)를 참고하세요.

## 출처 및 라이선스

공식 예제 코드는 Apache License 2.0으로 제공됩니다. 이 디렉터리의 노트북은 해당 예제의 흐름과 기존 개인 학습 구현을 변경한 자료입니다. 원저자 Aurélien Géron의 공식 예제에 출처를 밝히며, [원본 라이선스](LICENSE)를 첨부합니다. 교재 본문과 외부 데이터에 대한 재배포 권한까지 부여하는 것은 아닙니다.

[교재 학습으로 돌아가기](../README.md)
