**한국어** | [English](README.en.md)

# Proximal Policy Optimization (PPO)

**논문:** John Schulman, Filip Wolski, Prafulla Dhariwal, Alec Radford, Oleg Klimov (2017), [Proximal Policy Optimization Algorithms](https://arxiv.org/abs/1707.06347).

강화학습 정책을 개선할 때 PPO의 클리핑된 대리 목적함수가 확률비의 변화에 어떻게 반응하는지 살펴봅니다.

## 구현 내용

확률비 `r`은 주어진 상태에서 같은 행동을 선택할 새로운 정책의 조건부 확률(연속 행동에서는 확률밀도)을 이전 정책의 값으로 나눈 것입니다. 어드밴티지(advantage)는 정책의 기준 가치에 대비한 행동의 상대적 가치를 나타냅니다.

PPO-Clip의 대리 목적함수는 확률비와 어드밴티지의 곱, 그리고 클리핑된 확률비와 어드밴티지의 곱 중 작은 값을 사용합니다.

- 양의 어드밴티지에서는 확률비가 `1 + epsilon`을 초과해도 대리 목적함수의 추가 이득이 발생하지 않습니다.
- 음의 어드밴티지에서는 확률비가 `1 − epsilon`보다 작아져도 대리 목적함수의 추가 이득이 발생하지 않습니다.

클리핑은 목적함수의 이득을 제한하는 방식이며, 실제 확률비나 정책 사이의 KL 발산을 엄격히 제한하는 제약조건은 아닙니다.

## 저작권 및 라이선스

원문의 [arXiv 비독점 배포 허락](https://arxiv.org/licenses/nonexclusive-distrib/1.0/)은 arXiv에 배포 권리를 부여합니다. 논문의 본문·그림이나 공식 구현 파일을 포함하지 않고 원문 링크와 일반 수식의 학습용 계산 예제를 제공합니다.

## 실행 방법

[목적함수 구현](clip_objective.py)과 [단위 테스트](test_clip_objective.py)는 Python 표준 라이브러리만 사용합니다.

```sh
python clip_objective.py
python -m unittest -v test_clip_objective
```

합성 입력을 사용하여 개별 상태·행동에 대한 클리핑된 대리 목적함수 항을 계산하고, 어드밴티지가 양수인 경우와 음수인 경우를 비교합니다. 전체 에이전트 학습 또는 실증 논문 재현은 수행하지 않습니다.

[논문 학습으로 돌아가기](../README.md)
