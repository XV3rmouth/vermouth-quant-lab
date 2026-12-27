**한국어** | [English](PUBLICATION_REVIEW.en.md)

# 논문 자료의 출처와 공개 범위

확인일: 2026-12-27. 원문에 표시된 권리, 공식 코드 저장소의 라이선스 및 기존 학습 자료의 출처를 구분해 검토했습니다. 다음 표는 원본의 재배포를 승인하는 문서나 법적 판단이 아니라 현재 공개 범위를 정한 기록입니다.

| 논문 | 원문 권리 확인 | 공식 소프트웨어 | 데이터·기존 연구 자료 |
| --- | --- | --- | --- |
| [Schulman (2017)](PPO/) | [arXiv 비독점 배포 허락](https://arxiv.org/licenses/nonexclusive-distrib/1.0/) | 원본 구현 미포함 | 합성 입력만 사용 |
| [Jiang (2017)](Jiang_2017_PGPortfolio/) | arXiv 비독점 배포 허락 | [GPL-3.0, v1.0](https://github.com/ZhengyaoJiang/PGPortfolio/blob/v1.0/LICENSE) | 원본 데이터·모델 및 공식 코드 실행 작업공간 제외 |
| [Liang (2018)](Liang_2018_Portfolio/) | arXiv 비독점 배포 허락 | [MIT, 참조 커밋](https://github.com/deepcrypto/Reinforcement-learning-in-portfolio-management-/blob/52969efdd83d473d2f1f2ef1471929431836406f/LICENSE) | CSV·그래프·체크포인트·원본 실험표 및 기존 코드 제외 |
| [Yang (2020)](Yang_2020_FinRL/) | [ACM © 2020, 원문 권리 안내](https://openfin.engineering.columbia.edu/sites/openfin.engineering.columbia.edu/files/content/publications/ensemble.pdf) | [FinRL v0.3.8 MIT](https://github.com/AI4Finance-Foundation/FinRL/blob/v0.3.8/LICENSE) | 원본 가격·기존 실험 코드 및 결과 제외 |
| [Liu et al. (2022)](FinRL_Meta_2022/) | [NeurIPS 안내](https://neurips.cc/FAQ/Copyright), [arXiv 비독점 배포 허락](https://arxiv.org/licenses/nonexclusive-distrib/1.0/) | [FinRL-Meta MIT](https://github.com/AI4Finance-Foundation/FinRL-Meta/blob/fabd0077c1b6cb07d52d6de04315859705884696/LICENSE) | 고정 금융 데이터·공동 연구 자료 제외 |
| [Choudhary (2025)](Choudhary_2025_MultiReward/) | [CC BY-NC-ND 4.0, 원문 17쪽](https://d-nb.info/1372490175/34#page=17) | 이용 허락이 확인된 공식 구현 미확인 | 금융 데이터·기존 연구 결과 제외 |
| [Jung & Oh (2025)](Jung_Oh_2025_Reward/) | [CC BY 4.0, 출판사 권리 안내](https://journals.plos.org/plosone/article?id=10.1371/journal.pone.0332779) | [공식 GitHub](https://github.com/nhjung-phd/FactorBasedDRL)의 별도 명시적 라이선스 미확인 | [Zenodo](https://doi.org/10.5281/zenodo.17639570) 별도 권리 확인 불가, 원본 및 수정 코드·데이터·분석 기록 제외 |

## 적용 원칙

- 위 권리 표시는 각 원본 자료의 조건이며 이 저장소 전체에 일괄 적용되지 않습니다. arXiv에서 무료로 읽을 수 있다는 사실은 [자유로운 재사용 허락과 다릅니다](https://info.arxiv.org/help/license/index.html).
- MIT 및 GPL 등은 해당 소프트웨어의 조건입니다. 논문 본문, 별도 데이터, 제3자 자료와 상표에 같은 조건이 자동 적용된다고 가정하지 않습니다.
- [Yahoo Finance 데이터 제공자 안내](https://help.yahoo.com/kb/account/SLN2310.html)의 재배포 제한을 고려하여 원천 또는 가공 금융 데이터를 공개하지 않습니다. 데이터셋 공개 페이지와 소프트웨어 라이선스는 제공자의 별도 이용 조건을 대체하지 않습니다.
- 현재 공개분에는 원문, 원본 코드, 원본 그림·표, 원천 가격, 이전 사적 재현 작업공간, 모델·체크포인트, 공동연구 자료 및 미공개 실험 결과를 포함하지 않습니다. 각 논문을 연결한 새 학습 설명과 독립 실습만 제공하며 원저자의 새로운 알고리즘 또는 논문 성과를 본 저장소의 성과로 표시하지 않습니다.
- 이후 실제 재현 코드를 추가하려면 사용한 원본 버전, 코드 작성·수정 이력, 저작권 고지, 데이터 권한, 공동연구자 동의 및 실행 검증을 별도 확인합니다.

[논문 학습으로 돌아가기](README.md)
