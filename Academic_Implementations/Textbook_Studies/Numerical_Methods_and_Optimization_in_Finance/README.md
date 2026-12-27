**한국어** | [English](README.en.md)

# 금융 수치해석 및 최적화

Manfred Gilli, Dietmar Maringer, Enrico Schumann, *Numerical Methods and Optimization in Finance*, Academic Press, 2011. 제4장: 유한차분법.

교재의 수학적 방법을 바탕으로 별도 작성한 Python 실습입니다. 미분방정식과 옵션 가격 결정 문제에서 수치 근사값을 해석적 해와 비교하고 근사 오차를 확인합니다.

## 실습 구성

- **명시적 오일러법:** 미분방정식 y′ = −y/x를 수치적으로 풀고 정확해 y(x) = x₀y₀/x와 비교합니다.
- **후진 오일러 유한차분법:** 유럽형 풋옵션 가격을 근사하고 Black–Scholes 공식의 가격과 비교합니다.

옵션 실습은 기초자산 가격에 대해 균일 격자를 구성합니다. 만기 지급액에서 시작하여 현재 시점으로 역산하며, 기초자산 가격이 0일 때는 할인된 행사가를, 격자의 상한에서는 근삿값 0을 경계조건으로 사용합니다. 각 단계는 희소 선형 연립방정식으로 계산합니다. 정확도는 격자 크기, 시간 간격, 격자 상한 및 모형 가정에 따라 달라집니다.

## 실행

[실습 코드](finite_difference.py)와 [단위 테스트](test_finite_difference.py)를 포함합니다. 이 디렉터리에서 다음 명령을 실행하세요.

```sh
python -m pip install -r requirements.txt
python finite_difference.py
python -m unittest -v test_finite_difference
```

교재 원본 코드를 재배포하지 않으며, 모든 수치 모수는 계산 방법을 설명하기 위한 예시입니다. 실제 옵션의 적정가격이나 투자 성과를 평가하는 자료는 아닙니다.

[교재 학습으로 돌아가기](../README.md)
