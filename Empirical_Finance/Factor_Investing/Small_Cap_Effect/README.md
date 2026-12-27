**한국어** | [English](README.en.md)

# 한국 주식시장의 소형주 효과

> [!NOTE]
> **English version available.** [Read this page in English.](README.en.md)

**상태: 진행 중 — 분석 코드 공개, 실증 결과 대기.**

기업 규모가 이후 한국 주식 수익률을 예측하는지, 대안적 가중방식·이상치 처리·특성 통제 후에도 관계가 유지되는지 검증합니다.

## 연구 설계
- 월별 시가총액 10분위 분류, 동일가중·시가가중·중앙값 수익률.
- 극단 수익률, 다음 달 가격 누락 및 종목군 이탈 진단.
- 윈저라이징, 초소형주, 저가주 및 우선주 명칭 기준을 포함한 10개 강건성 명세.
- 월별 Fama–MacBeth 회귀 및 일반·Newey–West 통계량.
- 가치, 모멘텀, 거래대금, 반전, 변동성 통제 회귀.

[방법론](METHODOLOGY.md) 및 [데이터 요구사항](DATA.md)을 참고하세요.

## 코드
[소스](src/)는 기존 연구 구현에서 비공개 DB 기본값만 제거했습니다. 전체 기존 워크플로에는 호환 로컬 MariaDB 스키마가 필요합니다. 이식형 10분위 기준 분석은 검증된 CSV도 지원하며 시장 데이터를 다운로드하지 않습니다.

```bash
pip install -r requirements.txt
cd src
python run_all.py
```
실행 전 DATA.md의 DB 환경변수를 설정합니다.

## 로컬 CSV 기준 분석
[로컬 데이터 명세](DATA.md#portable-baseline)에 따라 구성 시점 소속 종목, 모든 종료 시점 가격 및 연속 월말 달력을 준비합니다. 독립 기준 코드는 원래 10분위 분류와 수익률 통계를 제공하며, 기존 SQL에는 추가 강건성 및 Fama–MacBeth 분석이 포함됩니다.
```bash
python -m unittest discover -s tests -v
python src/run_csv.py --formation /path/to/formation.csv --prices /path/to/prices.csv --calendar /path/to/calendar.csv --out /path/to/new-results
```

## 결과
[결과](results/)는 KIS 기반 재실행·검증 후 추가합니다. 연구자는 초기 소형주 효과를 보고했으나 근거 결과는 독립 검증할 수 없는 상태입니다. 여기서 수치 실증 결과를 주장하지 않습니다.

[팩터 투자로 돌아가기](../README.md)
