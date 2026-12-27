**한국어** | [English](README.en.md)

# 금융 수치해석 및 최적화

> [!NOTE]
> **English version available.** [Read this page in English.](README.en.md)

**출처:** Manfred Gilli, Dietmar Maringer, Enrico Schumann, *Numerical Methods and Optimization in Finance*, Academic Press, 2011, 제4장 유한차분법.

비공개 학습 자료에는 장별 노트와 독립 재구성 MATLAB 예제가 있습니다. 이 공개 폴더는 교재 코드 복제가 아닌 수학적 방법을 바탕으로 별도 작성한 Python 교육용 구현입니다.

## 실습
- 미분방정식 y′ = −y/x의 명시적 오일러 근사와 정확해 y(x) = x₀y₀/x.
- 유럽형 풋옵션의 후진 오일러 유한차분 근사와 Black–Scholes 공식 비교.

두 번째 실습은 균일 격자, 만기 지급액, 기초자산 가격 0에서 할인된 행사가, 절단 상한에서 0을 사용합니다. 희소 선형계로 만기까지 남은 시간을 진행합니다. 정확도는 격자 크기, 시간 간격, 절단 및 모형 가정에 좌우됩니다.

```sh
python -m pip install -r requirements.txt
python finite_difference.py
python -m unittest -v test_finite_difference
```

모든 수치 모수는 예시이며 가치평가 권고가 아닌 수치해석 실습입니다.

[교재 학습으로 돌아가기](../README.md)
