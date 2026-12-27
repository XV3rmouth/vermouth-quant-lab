**한국어** | [English](README.en.md)

# FinRL-Meta: Market Environments and Benchmarks for Data-Driven Financial Reinforcement Learning

**논문:** Xiao-Yang Liu, Ziyi Xia, Jingyang Rui, Jiechao Gao, Hongyang Yang, Ming Zhu, Christina Dan Wang, Zhaoran Wang, Jian Guo (2022), NeurIPS. [원문](https://proceedings.neurips.cc/paper_files/paper/2022/hash/0bf54b80686d2c4dc0808c2e98d430f7-Abstract-Datasets_and_Benchmarks.html).

[FinRL-Meta](https://github.com/AI4Finance-Foundation/FinRL-Meta) · [LICENSE](https://github.com/AI4Finance-Foundation/FinRL-Meta/blob/fabd0077c1b6cb07d52d6de04315859705884696/LICENSE)

## 학습 주제

논문은 다양한 금융 데이터와 강화학습 알고리즘을 공통 시장 환경에서 평가할 수 있는 연구 인프라를 다룹니다. 정책이 요청한 행동과 실제 실행 가능한 거래를 구분하는 것이 이 항목의 학습 목표입니다.

## 기존 학습 및 공개 범위

기존 재현 작업은 공통 데이터에서 PPO·SAC·TD3를 실행하고 수량 주문, 주문 제약과 실제 실행의 차이를 진단하는 방향으로 진행되었습니다. 원 논문 그림의 정확한 수치나 저자의 당시 실행 환경과의 완전한 일치는 확인되지 않았습니다. 공동 연구와 연결된 실험 코드·결과, 고정 가격 데이터 및 모델은 공개하지 않습니다.

## 독립 실습

[exercise.py](exercise.py)는 가상 단일 자산의 정수 수량 주문에 잔여 현금, 보유 수량, 주문 수량 상한, 가상 주당 비용을 적용합니다. 같은 요청이 다른 체결 수량으로 이어짐을 예시합니다. 실제 FinRL 환경·학습 에이전트·다중 자산 주문 로직을 구현한 자료가 아닙니다.

## 저작권 및 라이선스

- 원문: [NeurIPS 저작권 안내](https://neurips.cc/FAQ/Copyright) 및 [arXiv 버전](https://arxiv.org/abs/2211.03107)의 [비독점 배포 허락](https://arxiv.org/licenses/nonexclusive-distrib/1.0/)을 확인했습니다. 원문은 링크로 연결합니다.
- 공식 코드: FinRL-Meta 공식 저장소의 MIT License를 확인했습니다. 기존 실험의 정확한 의존 코드 버전과 재배포 권한을 이것만으로 확정하지 않으며 코드 사본은 포함하지 않습니다.
- 데이터: [Yahoo Finance의 데이터 제공자 안내](https://help.yahoo.com/kb/account/SLN2310.html)에는 정보 재배포에 대한 제한이 있습니다. 고정 학습·평가 CSV, 기타 제3자 자료, 성과와 학습 모델의 재배포 권한은 별도 확인이 필요합니다. 모두 공개본에서 제외합니다.

## 실행 방법

이 폴더에서 Python 3.12로 실행합니다. 아래 예제와 테스트는 표준 라이브러리만 사용하므로 별도 패키지나 실제 시장 데이터가 필요하지 않습니다.

```sh
python exercise.py
python -m unittest -v test_exercise
```

공개 코드는 이번 정리에서 학습 목적으로 별도 설계한 예제이며, 이전 재현 프로젝트를 옮긴 것이 아닙니다. 원논문이나 실제 투자 성과의 재현을 입증하지 않습니다.

[논문 학습으로 돌아가기](../README.md)
