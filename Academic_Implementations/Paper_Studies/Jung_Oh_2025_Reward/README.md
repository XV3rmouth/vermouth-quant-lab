**한국어** | [English](README.en.md)

# Factor-based Deep Reinforcement Learning for Asset Allocation: Comparative Analysis of Static and Dynamic Beta Reward Designs

**논문:** Nak Hyun Jung, Taeyeon Oh (2025), PLOS One. [원문](https://doi.org/10.1371/journal.pone.0332779).

[Official repository](https://github.com/nhjung-phd/FactorBasedDRL) · [Research archive (Zenodo)](https://doi.org/10.5281/zenodo.17639570)

## 학습 주제

논문은 정적·동적 팩터 베타를 반영한 강화학습 보상과 자산배분을 다룹니다. 여기서는 고정 노출 추정과 과거 이동창을 사용하는 노출 추정의 의미를 공부합니다.

## 기존 학습 및 공개 범위

기존 기록에는 원본 환경과 평가 방식의 감사 및 후속 행동 표현·거래 제약 분석이 있습니다. 초기 README와 후속 실험 기록의 범위가 다르며, 후속 실험이 원 논문의 수치 재현을 확립하지는 않습니다. 원저자의 코드, 수정 코드, 데이터와 기존 분석 결과를 공개하지 않습니다.

## 독립 실습

[exercise.py](exercise.py)는 두 개의 가상 시계열을 직접 구성하여 선형회귀의 기울기로 팩터 노출을 계산합니다. 초기 표본과 이후 이동창의 노출을 비교하고 의사결정 시점 이전 자료만 사용합니다. 원 논문의 팩터 정의·보상식·학습 환경 또는 결과와 동일한 구현이 아닙니다.

## 저작권 및 라이선스

- 원문: [PLOS One의 저작권 안내](https://journals.plos.org/plosone/article?id=10.1371/journal.pone.0332779)는 [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/)을 적용합니다. 출처 및 변경 표시 등 조건을 충족한 이용이 가능하나 현재 원문이나 원본 표·그림은 재게시하지 않습니다.
- 공식 코드: 공식 GitHub [확인한 커밋](https://github.com/nhjung-phd/FactorBasedDRL/tree/c4dbf2c5affc2bb006123d7eb553c754cc4a6151)의 루트 목록과 README에서 별도의 명시적 소프트웨어 라이선스를 확인하지 못했습니다. 논문 라이선스를 외부 소스 저장소에 자동 적용하지 않습니다.
- Zenodo: 원문에서 안내한 링크는 제공하지만 현재 접근 과정에서 아카이브의 별도 라이선스를 확인하지 못했습니다. 따라서 보관 파일을 복제하지 않습니다. 원래 가공된 금융 데이터의 권한도 별도 확인이 필요합니다.

## 실행 방법

이 폴더에서 Python 3.12로 실행합니다. 아래 예제와 테스트는 표준 라이브러리만 사용하므로 별도 패키지나 실제 시장 데이터가 필요하지 않습니다.

```sh
python exercise.py
python -m unittest -v test_exercise
```

공개 코드는 이번 정리에서 학습 목적으로 별도 설계한 예제이며, 이전 재현 프로젝트를 옮긴 것이 아닙니다. 원논문이나 실제 투자 성과의 재현을 입증하지 않습니다.

[논문 학습으로 돌아가기](../README.md)
