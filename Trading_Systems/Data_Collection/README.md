**한국어** | [English](README.en.md)

# 데이터 수집

> [!NOTE]
> **English version available.** [Read this page in English.](README.en.md)

명시적으로 요청한 마감 거래일의 국내 주식 일별 데이터를 검증·저장합니다. 과거 대량 수집은 [금융 데이터](../../Financial_Data/) 영역입니다.

## 구현 — 오프라인 검증
- [daily.py](daily.py): KIS 국내 일별 차트의 호환 읽기 전용 요청 규약, OHLCV 및 반환 거래일의 정확한 일치 검증.
- 호출자가 마감 세션 확인 함수, 원천 환경 및 중복 없는 명시적 종목군을 제공해야 합니다. 기본 전체 시장 다운로드는 수행하지 않습니다.
- SQLite 키: `(symbol, trade_date, price_type)`. 원주가와 수정주가를 분리하며 원천 라벨로 같은 저장소에서 환경 혼합을 방지합니다. 동일 재실행은 중복 삽입하지 않고 충돌 정정은 검토 전 실패 처리하며 한 종목이라도 실패하면 요청 배치 전체를 저장하지 않습니다.
- 구현 안에 스키마가 있으며 SQLite만 테스트했습니다.

요청 규약은 기존 구현의 일별 국내 차트 경로, TR ID, 날짜, 가격 유형 플래그를 활용했습니다. 원천 형식은 라이브가 아닌 합성 응답으로 검증했습니다. 실제 수집에는 유효한 데이터 이용 권한, 인증된 사용자 클라이언트, 정확한 가격 정의와 검증된 거래일 달력이 필요합니다. 자동 인증은 구현하지 않았습니다. 선택적 [금융 데이터 차트 어댑터](../../Financial_Data/Equities/Korea/KIS/)는 미리 발급한 토큰을 사용하는 호환 읽기 전용 HTTP를 제공합니다. 인증·권한 지침을 참고하세요. 연구 스토어 스키마는 거래 워크플로 스토어와 분리됩니다. [공식 KIS 예제](https://github.com/koreainvestment/open-trading-api)에서 최신 필드와 요구사항을 확인하세요. 기업행사 후 수정종가가 변경될 수 있으며 정정값을 조용히 덮어쓰지 않습니다.

## 사용 방법
```python
from Trading_Systems.Data_Collection.daily import collect_date

# Supply an authenticated read-only client implementing get(path=, tr_id=, params=),
# an explicit calendar-verified closed trading date, and entitled symbol codes.
result = collect_date(client, database_path, trade_date, symbols,
                      session_is_closed=verified_calendar_check, source=verified_environment)
```
실행 가능한 완전 합성 입력은 [오프라인 예제](../demo.py)를 참고하세요. 임시 DB를 생성하지만 네트워크 요청을 하지 않습니다. 수집 실패는 직접 보고하며 [시스템 모니터링](../System_Monitoring/)에서 제한된 재시도 요청 여부를 결정합니다. 라이브 데이터, API 인증정보, 운영 DB, 스케줄러는 포함하지 않습니다.

[트레이딩 시스템으로 돌아가기](../README.md)
