**한국어** | [English](README.en.md)

# Proximal Policy Optimization (PPO)

> [!NOTE]
> **English version available.** [Read this page in English.](README.en.md)

**논문:** John Schulman, Filip Wolski, Prafulla Dhariwal, Alec Radford, Oleg Klimov (2017), [Proximal Policy Optimization Algorithms](https://arxiv.org/abs/1707.06347).

PPO-Clip은 수집한 경험에서 정책을 개선할 때 이전 정책의 우도를 고정 기준으로 사용합니다. 확률비 r은 동일 상태·행동에 대한 새 정책과 이전 정책의 우도를 비교합니다. 클리핑된 대리 목적함수는 r과 advantage의 곱 및 클리핑된 비율과 advantage의 곱 중 작은 값을 취합니다.

양의 advantage에서는 비율이 1 + epsilon을 넘더라도 대리 목적함수의 추가 이득이 없고, 음의 advantage에서는 1 − epsilon 아래로 내려가도 추가 이득이 없습니다. 실제 우도비나 KL 발산에 대한 **엄격한 상한·하한은 아닙니다.**

## 독립 목적함수 실습
```sh
python clip_objective.py
python -m unittest -v test_clip_objective
```

합성 입력을 사용하여 스칼라 클리핑 목적함수와 양·음의 advantage를 확인합니다. 에이전트 학습, 실증 금융 논문 결과 재현, UROP 발표 자료 재현은 수행하지 않습니다.

[논문 학습으로 돌아가기](../README.md)
