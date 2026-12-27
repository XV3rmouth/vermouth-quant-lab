**한국어** | [English](README.en.md)

# Deep Reinforcement Learning for Automated Stock Trading: An Ensemble Strategy

**논문:** Hongyang Yang, Xiao-Yang Liu, Shan Zhong, Anwar Walid (2020), ICAIF. [원문](https://doi.org/10.1145/3383455.3422540).

[FinRL](https://github.com/AI4Finance-Foundation/FinRL) · [v0.3.8 LICENSE](https://github.com/AI4Finance-Foundation/FinRL/blob/v0.3.8/LICENSE)

## 학습 주제

논문은 여러 강화학습 정책을 학습하고 검증 구간의 평가를 바탕으로 이후 거래에 사용할 정책을 선택하는 접근을 제시합니다. 정책 선택과 미래 성과 평가를 시간 순서상 분리하는 것이 중요한 학습 주제입니다.

## 기존 학습 및 공개 범위

기존 작업은 FinRL v0.3.8을 사용하는 현대 실행 환경에서 PPO, TD3, SAC를 비교하는 기준 모형으로 설계되었습니다. 원 논문의 PPO, A2C, DDPG 구성 및 순차 앙상블 선택과는 다릅니다. 원 논문 표의 재현이나 해당 실험의 성과를 주장하지 않으며 기존 코드와 금융 데이터는 이곳에 포함하지 않습니다.

## 독립 실습

[exercise.py](exercise.py)는 두 가상의 후보 정책에 대한 검증 수익률만으로 위험 조정 점수를 계산해 하나를 선택합니다. 별도의 다음 구간에서는 이미 선택한 정책의 누적 수익률만 계산합니다. 다음 구간 결과가 선택에 사용되지 않습니다. 실제 에이전트나 순환 앙상블 학습은 구현하지 않습니다.

## 저작권 및 라이선스

- 원문: © 2020 ACM. [공개 원문에 표시된 권리 안내](https://openfin.engineering.columbia.edu/sites/openfin.engineering.columbia.edu/files/content/publications/ensemble.pdf)는 인용을 밝힌 요약을 허용하지만 일반적인 원문 재게시에는 별도 허락 조건을 둡니다. 원문과 도표를 재게시하지 않습니다.
- 공식 코드: FinRL v0.3.8의 MIT License를 확인했습니다. 원문 권리와 구분되며 코드 재배포 시 적용 저작권·허락 고지를 유지해야 합니다. 공식 코드 자체는 포함하지 않습니다.
- 금융 데이터: 별도 재배포 권한 미확인, 포함하지 않습니다.

## 실행 방법

이 폴더에서 Python 3.12로 실행합니다. 아래 예제와 테스트는 표준 라이브러리만 사용하므로 별도 패키지나 실제 시장 데이터가 필요하지 않습니다.

```sh
python exercise.py
python -m unittest -v test_exercise
```

공개 코드는 이번 정리에서 학습 목적으로 별도 설계한 예제이며, 이전 재현 프로젝트를 옮긴 것이 아닙니다. 원논문이나 실제 투자 성과의 재현을 입증하지 않습니다.

[논문 학습으로 돌아가기](../README.md)
