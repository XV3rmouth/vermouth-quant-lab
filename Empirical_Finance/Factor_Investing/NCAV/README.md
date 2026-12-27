**한국어** | [English](README.en.md)

# 순유동자산가치 (NCAV)

> [!NOTE]
> **English version available.** [Read this page in English.](README.en.md)

**상태: 재검증 대기 — 과거 신호 계산 구현 완료.**

## 연구 설명
유동자산에서 총부채를 차감한 값을 시가총액과 비교하는 팩터 연구입니다. 기존 연구에는 가용 연간 재무제표 기준 전략, 여러 공시의 지속성 조건, 동일·순위·NCAV 가중, 모수 및 리밸런싱 일자 민감도, 이벤트 스터디 기간이 포함됩니다.

## 결론
최신 한국 시점별 가용(PIT) 데이터셋에서 기존 구현을 재검증하지 않았습니다. 수익성이나 투자 가능성에 대한 결론은 확립되지 않았습니다. 공개된 이식형 코드는 로컬 과거 재무 공시 이력에서 기존 기준 순위를 산출하며 실제 거래 전략과 구분합니다.

## 로컬 실행
[의존성](requirements.txt)을 설치하고 사용 권한이 있는 데이터를 준비합니다.

- 공시 CSV: `code,fiscal_end_date,available_from,current_assets,total_liabilities,net_income`. 연결·별도 범위를 일관되게 선택한 연간 재무제표를 사용하고 원본 및 정정 공시를 **실제 가용 시점**에 보존합니다. 이후 정정을 과거로 소급하지 않습니다. 신호 종가 시점에 가용한 정보만 사용하며 장 마감 후 공시는 다음 거래일부터 가용합니다. 재무제표 금액과 시가총액 통화·단위를 통일합니다.
- 시장 CSV: `signal_date,code,market_cap`. 각 과거 신호 종가 시점에 해당되는 적격 비금융 기업군만 제공합니다.

```bash
python -m pip install -r requirements.txt
python -m unittest discover -s tests -v
python ncav_signal.py --filings /path/to/filings.csv --market /path/to/signals.csv --minimum-ratio 1 --top-n 10 --positive-net-income --weighting equal --out /path/to/new-output
```

예시 모수는 연구 설계이며 투자 권고가 아닙니다. 과거 연구 대상과 공시 커버리지 건수를 산출하며 주문 실행 및 수익률 시계열은 구현하지 않습니다. 신호 시점까지 유효해진 공시 버전 중 최신 회계기간을 선택하고 실제 정정 공시 가용 시점까지 이전 버전을 유지합니다. 모호한 중복 공시 버전은 거부합니다. 누락 공시는 커버리지 부족으로 표시하며 완전한 과거 종목군 및 검증된 재무제표가 필요합니다.

후속 백테스트에서 원래 기준 전략은 동일 종가가 아닌 다음 거래일 시가 체결을 사용합니다. 기업행사를 반영한 과거 체결·평가 데이터, 최종 정산, 비용, 거래 가능성 및 회계 검증이 선행되어야 수익률을 주장할 수 있습니다. 확장 분기 및 이벤트 스터디 파이프라인은 포함하지 않습니다.

[팩터 투자로 돌아가기](../README.md)
