**한국어** | [English](README.en.md)

# 한국 주식시장의 소형주 효과

**진행 상태 — 연구 설계 v3.1 확정(2026-12-27), 데이터 검증 대기.** 새 명세를 구현한 코드 및 검증된 실증 결과는 아직 없습니다.

한국 주식시장에 규모가 작은 기업의 상대적 초과수익이 존재하는지, 분석 조건을 바꾸어도 유지되는지, 거래비용과 유동성 제약을 고려한 뒤에도 경제적 가치가 있는지를 검증합니다. 이전 분석의 수정주가·과거 시가총액 관련 한계를 개선된 데이터로 재검증하는 연구이며, 소형주 효과의 존재를 전제로 하지 않습니다.

## 연구 설계

| 항목 | 예정 기본 조건 |
|---|---|
| 시장 | 당시 KOSPI·KOSDAQ 보통주, 금융주와 상장 기간 중인 폐지 종목 포함 |
| 표본 | 2011년 2월~2026년 11월(최대 190개월); 2025년 말 종료 민감도(최대 179개월) |
| 분류·가중 | 월별 시가총액 10분위, VW 기본·EW 보조 |
| 확증 | C1 통합 경계, C2 KOSPI 경계, C3 Fama–MacBeth 규모 계수; Holm 보정 |
| 위험·비용 | 위험조정, 강건성, 유동성 및 거래비용 검증 |

### 실험 구성

| 실험 | 질문 |
|---|---|
| Exp 1. Data Validation | 수정종가·시가총액·폐지 및 시점별 가용성에 문제가 없는가? |
| Exp 2. Decile Analysis | 규모 분위별 수익률 차이와 단조성이 존재하는가? |
| Exp 3. Holding Period Analysis | 보유기간과 재분류 주기에 따라 효과가 어떻게 달라지는가? |
| Exp 4. Distribution Analysis | 극단 수익률과 소수 종목이 평균 성과를 설명하는가? |
| Exp 5. Robustness Analysis | 극소형주·저유동성·측정 방식 등의 변경에도 유지되는가? |
| Exp 6. Temporal & Market Analysis | 시장·시기·계절·시장 상황별로 관계가 달라지는가? |
| Exp 7. Fama–MacBeth Regression | 기업 수준의 규모 관계가 다른 특성 통제 이후에도 유지되는가? |
| Exp 8. Strategy Backtest | 비용과 체결 제약 이후 경제적 가치가 남는가? |

**[상세 연구 방법론](METHODOLOGY.md)** · [English methodology](METHODOLOGY.en.md) · [데이터 요구사항](DATA.md)

클러스터링, 머신러닝, Quality 통제 및 복합 팩터 전략은 이 연구의 범위에서 제외합니다. 결과는 존재성, 강건성 및 실현 가능성을 구분해 해석합니다.

## 공개 코드의 범위

기존 SQL·로컬 CSV 구현은 이전 세대 분석을 보존한 것으로 유지됩니다. **새 v3.1 명세의 코드 또는 새 DB 검증 결과가 아닙니다.** 추가 구현과 검증이 완료되면 재현 절차를 갱신합니다.

<details>
<summary>기존(legacy) 분석 코드 및 실행 안내</summary>

### 기존 구현
[소스](src/)는 기존 연구 구현에서 비공개 DB 기본값만 제거했습니다. 전체 기존 워크플로에는 호환 로컬 MariaDB 스키마가 필요합니다. 이식형 10분위 기준 분석은 검증된 CSV도 지원하며 시장 데이터를 다운로드하지 않습니다.

```bash
pip install -r requirements.txt
cd src
python run_all.py
```
기존 코드만 실행할 때 [기존 데이터 명세](DATA.md#legacy-interface)의 DB 환경변수를 사용합니다. 새 DB에 그대로 연결하지 않습니다.

### 기존 로컬 CSV 기준 분석
[로컬 데이터 명세](DATA.md#portable-baseline)에 따라 구성 시점 소속 종목, 모든 종료 시점 가격 및 연속 월말 달력을 준비합니다. 독립 기준 코드는 원래 10분위 분류와 수익률 통계를 제공하며, 기존 SQL에는 추가 강건성 및 Fama–MacBeth 분석이 포함됩니다.
```bash
python -m unittest discover -s tests -v
python src/run_csv.py --formation /path/to/formation.csv --prices /path/to/prices.csv --calendar /path/to/calendar.csv --out /path/to/new-results
```

</details>

## 결과

[결과](results/)에는 새 설계의 검증된 결과가 아직 없습니다. 이전 연구에서 소형주 효과가 관찰되었다는 보고가 있었으나, 원자료·결과를 독립적으로 검증할 수 없으므로 현재 연구는 그 결론을 전제로 하지 않습니다. 데이터 검증, 확증 분석 및 코드 검토 이후에만 수치 결과를 공개합니다.

[팩터 투자로 돌아가기](../README.md)
