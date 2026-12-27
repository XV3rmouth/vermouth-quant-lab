**한국어** | [English](README.en.md)

# A Deep Reinforcement Learning Framework for the Financial Portfolio Management Problem

**논문:** Zhengyao Jiang, Dixing Xu, Jinjun Liang (2017). [원문](https://arxiv.org/abs/1706.10059).

[PGPortfolio](https://github.com/ZhengyaoJiang/PGPortfolio) · [v1.0 LICENSE](https://github.com/ZhengyaoJiang/PGPortfolio/blob/v1.0/LICENSE)

## 학습 주제

논문은 매매 수량 대신 목표 포트폴리오 비중을 직접 결정하는 강화학습 방법을 다룹니다. 이전 보유 비중, 가격 변화에 따른 비중 변동, 거래비용이 새로운 배분에 어떻게 연결되는지 이해하는 것이 이 학습의 목적입니다.

## 기존 학습 및 공개 범위

공식 소스의 과거 버전과 실행 구조를 참조하는 작업이 진행되었습니다. 해당 버전이 원 논문의 모든 실험과 동일하다고 확인한 것은 아닙니다. 이 페이지는 공식 소스와 논문을 연결하며, 원본의 신경망 구조, 학습 코드 또는 실험 결과를 재배포하지 않습니다.

## 독립 실습

[exercise.py](exercise.py)는 현금과 두 가상 자산의 가격 변화에 따른 비중 변동, 이후 목표 비중으로 돌아가는 데 필요한 비중 이동량을 계산합니다. 이동량은 전체 비중 차이 절댓값 합의 절반으로 정의하고 일정 비용률을 곱합니다. 이는 학습용 근사 비용 모형이며 원 논문의 거래비용 방정식이나 PG 학습을 구현한 것이 아닙니다.

## 저작권 및 라이선스

- 원문: [arXiv 비독점 배포 허락](https://arxiv.org/licenses/nonexclusive-distrib/1.0/). 해당 허락은 arXiv의 배포를 위한 것이며 제3자의 자유로운 복제·번역 허락으로 해석하지 않습니다.
- 공식 코드: v1.0의 GNU GPL-3.0 확인. 원본 또는 수정본을 배포할 경우 적용되는 GPL 조건과 출처를 준수해야 합니다. 현재 원본 코드는 포함하지 않습니다.
- 원본 가격 자료와 모델: 별도 이용 권한을 확인하지 않았으며 포함하지 않습니다.

## 실행 방법

이 폴더에서 Python 3.12로 실행합니다. 아래 예제와 테스트는 표준 라이브러리만 사용하므로 별도 패키지나 실제 시장 데이터가 필요하지 않습니다.

```sh
python exercise.py
python -m unittest -v test_exercise
```

공개 코드는 이번 정리에서 학습 목적으로 별도 설계한 예제이며, 이전 재현 프로젝트를 옮긴 것이 아닙니다. 원논문이나 실제 투자 성과의 재현을 입증하지 않습니다.

[논문 학습으로 돌아가기](../README.md)
