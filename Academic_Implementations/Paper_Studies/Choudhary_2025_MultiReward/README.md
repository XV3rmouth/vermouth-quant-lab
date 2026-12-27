**한국어** | [English](README.en.md)

# Risk-Adjusted Deep Reinforcement Learning for Portfolio Optimization: A Multi-reward Approach

**논문:** Himanshu Choudhary, Arishi Orra, Kartik Sahoo, Manoj Thakur (2025), International Journal of Computational Intelligence Systems 18, 126. [원문](https://doi.org/10.1007/s44196-025-00875-8).

## 학습 주제

논문은 로그 수익률, Differential Sharpe Ratio (DSR), 최대낙폭에 관련된 보상으로 학습한 정책을 비교하고 결합하는 방법을 제안합니다. 서로 다른 보상이 같은 성과 또는 위험 개념을 측정하는지 검토하는 것이 이 실습의 목적입니다.

## 기존 학습 및 공개 범위

기존 학습 기록은 공통 PPO 환경의 세 가지 보상을 비교한 방법론 재현에 해당합니다. 정확한 원본 종목 목록과 최적화 설정을 확보하지 못했고 최종 CNN 결합 모형을 재현하지 않았습니다. 실제 실험 코드, 공동 연구와 연결된 결과와 가격 입력은 포함하지 않습니다.

## 독립 실습

[exercise.py](exercise.py)는 최종 가치가 같아도 중간 낙폭이 달라질 수 있는 두 가상 수익률 경로를 비교합니다. 또한 주어진 과거 1·2차 모멘트에서 일반적인 DSR의 일차 변화 항을 계산합니다. 분산이 퇴화한 경우 계산을 거부합니다. 강화학습 보상의 전체 구현, 모멘트 갱신이나 CNN 결합·실제 학습은 수행하지 않습니다.

## 저작권 및 라이선스

- 원문: [CC BY-NC-ND 4.0](https://creativecommons.org/licenses/by-nc-nd/4.0/)이며 [원문 17쪽의 권리 안내](https://d-nb.info/1372490175/34#page=17)도 확인했습니다. 저작물을 번역하거나 변형한 형태로 공개하지 않습니다. 이 페이지 자체는 원문의 번역본이 아닌 관련 개념에 대한 새로운 학습 설명입니다.
- 공식 코드: 공개 라이선스가 확인된 저자 구현을 찾지 못했습니다. 원문 라이선스를 코드 이용 허락으로 해석하지 않으며 원본 코드는 포함하지 않습니다.
- 금융 데이터: [Yahoo Finance 제공자 안내](https://help.yahoo.com/kb/account/SLN2310.html)의 재배포 제한을 참고하며 실제 가격 파일을 제외합니다.

## 실행 방법

이 폴더에서 Python 3.12로 실행합니다. 아래 예제와 테스트는 표준 라이브러리만 사용하므로 별도 패키지나 실제 시장 데이터가 필요하지 않습니다.

```sh
python exercise.py
python -m unittest -v test_exercise
```

공개 코드는 이번 정리에서 학습 목적으로 별도 설계한 예제이며, 이전 재현 프로젝트를 옮긴 것이 아닙니다. 원논문이나 실제 투자 성과의 재현을 입증하지 않습니다.

[논문 학습으로 돌아가기](../README.md)
