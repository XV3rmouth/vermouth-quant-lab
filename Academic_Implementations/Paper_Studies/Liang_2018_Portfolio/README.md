**한국어** | [English](README.en.md)

# Adversarial Deep Reinforcement Learning in Portfolio Management

**논문:** Zhipeng Liang, Hao Chen, Junhao Zhu, Kangkang Jiang, Yanran Li (2018). [원문](https://arxiv.org/abs/1808.09940).

[Original repository](https://github.com/deepcrypto/Reinforcement-learning-in-portfolio-management-) · [Referenced revision LICENSE](https://github.com/deepcrypto/Reinforcement-learning-in-portfolio-management-/blob/52969efdd83d473d2f1f2ef1471929431836406f/LICENSE)

## 학습 주제

논문은 포트폴리오 비중 결정에 여러 정책 학습법을 적용하고, 관측에 대한 교란 및 학습 방식이 배분에 미치는 영향을 살펴봅니다. 예측·학습 입력의 작은 변화가 의사결정에 전달되는 과정을 공부합니다.

## 기존 학습 및 공개 범위

기존 학습 자료에는 현대 PyTorch 방식의 방법론 재구현과 과거 TensorFlow 원본 동작 비교 기록이 있습니다. 원 논문의 전체 사례별 입력과 시드가 확보되지 않아 정확한 수치 재현은 확정되지 않았습니다. 당시 실험 코드, 복구 체크포인트, 원본 CSV 및 표는 게시하지 않습니다.

## 독립 실습

[exercise.py](exercise.py)는 두 가상 자산에 대해 같은 관측 교란을 두 가지 고정 softmax 배분 규칙에 적용합니다. 기준 배분과 달라진 정도를 측정하여 정책의 민감도를 비교합니다. 고정 점수 규칙의 실습이며 적대적 학습, PPO·DDPG·PG의 실제 학습이나 논문 실증의 재현이 아닙니다.

## 저작권 및 라이선스

- 원문: [arXiv 비독점 배포 허락](https://arxiv.org/licenses/nonexclusive-distrib/1.0/). 원문은 링크로 제공하며 재게시하지 않습니다.
- 공식 코드: 참조한 커밋의 MIT License 확인 (Copyright 2018 Louis Liang). 해당 코드의 재배포에는 저작권 및 허락 고지 유지 등 라이선스 조건을 적용해야 합니다. 현재 공식 코드는 복제하지 않습니다.
- 금융 데이터·원본 그래프·체크포인트·표: 코드 라이선스만으로 각각의 재배포 범위를 판단하지 않습니다. 별도 권한 및 자료 출처 확인 전 공개 보류입니다.

## 실행 방법

이 폴더에서 Python 3.12로 실행합니다. 아래 예제와 테스트는 표준 라이브러리만 사용하므로 별도 패키지나 실제 시장 데이터가 필요하지 않습니다.

```sh
python exercise.py
python -m unittest -v test_exercise
```

공개 코드는 이번 정리에서 학습 목적으로 별도 설계한 예제이며, 이전 재현 프로젝트를 옮긴 것이 아닙니다. 원논문이나 실제 투자 성과의 재현을 입증하지 않습니다.

[논문 학습으로 돌아가기](../README.md)
