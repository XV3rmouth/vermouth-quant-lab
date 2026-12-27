**한국어** | [English](README.en.md)

# 금융 수치해석 및 최적화

Manfred Gilli, Dietmar Maringer, Enrico Schumann, *Numerical Methods and Optimization in Finance*, 초판 (Academic Press, 2011). 4장: 유한차분법.

원서의 MATLAB 예제와 수학적 방법을 참고하여 선택한 계산을 Python으로 다시 작성한 학습 자료입니다. 미분방정식과 유럽형 풋옵션에서 수치 근사값을 해석적 해와 비교합니다.

## 원본과 Python 실습

[원서 (Elsevier)](https://www.sciencedirect.com/science/book/9780123756626) · [저자 교재 안내](https://enricoschumann.net/NMOF.htm) · [초판 공식 예제 저장소](https://gitlab.com/NMOF/NMOF1-Code) · [4장 원본 MATLAB 파일](https://gitlab.com/NMOF/NMOF1-Code/-/tree/f63934ead29ea58cf46b836474f6effa57739b81/C-FiniteDifferences/M)

| 학습 주제 | 저자의 관련 원본 파일 | Python 실습 |
| --- | --- | --- |
| 명시적 오일러법 | [ODE1a.m](https://gitlab.com/NMOF/NMOF1-Code/-/blob/f63934ead29ea58cf46b836474f6effa57739b81/C-FiniteDifferences/M/ODE1a.m) | [finite_difference.py](finite_difference.py) |
| 유럽형 풋옵션 유한차분법 및 해석적 가격 비교 | [FDM1DEuPut.m](https://gitlab.com/NMOF/NMOF1-Code/-/blob/f63934ead29ea58cf46b836474f6effa57739b81/C-FiniteDifferences/M/FDM1DEuPut.m), [GridU1D.m](https://gitlab.com/NMOF/NMOF1-Code/-/blob/f63934ead29ea58cf46b836474f6effa57739b81/C-FiniteDifferences/M/GridU1D.m), [BSput.m](https://gitlab.com/NMOF/NMOF1-Code/-/blob/f63934ead29ea58cf46b836474f6effa57739b81/C-FiniteDifferences/M/BSput.m) | [finite_difference.py](finite_difference.py) |

## 수정 범위

- **오일러법:** 미분방정식 y′ = −y/x의 명시적 오일러 계산을 NumPy로 구현하고 정확해 y(x) = x₀y₀/x와 비교합니다.
- **풋옵션:** 원본의 일반적인 유한차분법 예제 중 후진 오일러 방식에 해당하는 계산을 Python에서 다룹니다. 균일한 기초자산 가격 격자, 만기 지급액, 기초자산 가격 0에서의 할인 행사가 및 상한에서의 근삿값 0을 사용합니다. 만기에서 현재로 역산하면서 SciPy의 희소 선형계 풀이를 사용하고 Black–Scholes 해석적 가격과 비교합니다.
- [단위 테스트](test_finite_difference.py)를 통해 수치 근사 정확도 등을 확인할 수 있도록 구성했습니다.

원본 MATLAB 파일을 그대로 번역한 자료가 아니며, 원본의 모든 선택 가능한 수치 기법을 구현하지 않습니다. 정확도는 격자, 시간 간격, 상한 및 모형 가정에 따라 달라집니다.

## 실행

이 교재 디렉터리에서 다음 명령을 실행하세요.

```sh
python -m pip install -r requirements.txt
python finite_difference.py
python -m unittest -v test_finite_difference
```

## 출처 및 이용 범위

수학적 방법과 원본 MATLAB 예제의 출처는 Gilli, Maringer, Schumann의 교재와 위 공식 저장소입니다. 이 자료는 해당 방법을 학습하기 위한 Python 재작성본이며, 원본 파일은 재배포하지 않고 링크로 제공합니다. 모든 수치 모수는 계산 방법을 설명하기 위한 예시로, 실제 옵션의 적정가격이나 투자 성과를 평가하지 않습니다.

공식 초판 저장소의 [참조 버전](https://gitlab.com/NMOF/NMOF1-Code/-/tree/f63934ead29ea58cf46b836474f6effa57739b81), README 및 위 MATLAB 파일에서는 명시적인 수정·재배포 라이선스를 확인하지 못했습니다. 공개적으로 다운로드할 수 있다는 사실은 재배포 허락과 동일하지 않습니다. 이 Python 실습은 일반적인 수치해석·Black–Scholes 수학적 방법을 별도로 구현한 것이며, 공식 코드를 번역하거나 재배포한다는 주장 또는 원본에 대한 별도 이용 허락을 의미하지 않습니다.

[교재 학습으로 돌아가기](../README.md)
