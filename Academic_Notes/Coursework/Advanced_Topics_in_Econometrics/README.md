**한국어** | [English](README.en.md)

# 계량경제학 특수주제

> [!NOTE]
> **English version available.** [Read this page in English.](README.en.md)

**과목:** Advanced Topics in Econometrics (한양대학교).

최소제곱법(OLS), 이항 반응 모형(선형확률·로짓·프로빗), 패널 추정량, 측정오차와 상한 코딩을 학습합니다.

## 이항 반응 모형
독립 작성한 합성 실습으로 LPM, 로짓, 프로빗의 예측을 비교합니다. 반응함수의 차이와 선형확률 예측이 0~1 범위를 벗어날 수 있음을 보여줍니다. 원래 고용확률 과제나 데이터셋을 사용하지 않으며 해당 결과에 대한 주장을 하지 않습니다.

```sh
python -m pip install -r requirements.txt
python binary_response.py
python -m unittest -v test_binary_response
```

실제 고용 분석 및 원본 강의 자료는 **공개 검토 대기**입니다. 회귀계수는 이 실습에서 인과효과가 아닌 연관성을 나타냅니다.

[대학 강의로 돌아가기](../README.md)
