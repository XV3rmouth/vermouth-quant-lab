**한국어** | [English](README.en.md)

# 트레이딩 시뮬레이터

> [!NOTE]
> **English version available.** [Read this page in English.](README.en.md)

**상태:** 진행 중 — 공개 오프라인 미리보기. 브라우저 및 Windows 인수 검증 대기.

기존 오프라인 매매 연습 앱을 브라우저 기반 과거 데이터 리플레이 도구로 수정한 버전입니다. 모든 주문은 모의 주문이며 증권사 연결, 실시간 시세 요청, 서버 계좌 및 실주문 실행 기능은 없습니다.

## 기능
- 일봉·주봉·월봉 OHLCV 차트, 지표, 그래픽 도구.
- 리플레이 조작, 종목·날짜 블라인드, 기록된 세션 복기.
- 매수 전용 모의 주문(다음 시가, 지정가, 현재 종가), 취소·정정, FIFO 보유분, 거래비용 설정.
- 완전한 원주가 스냅샷의 포트폴리오 모드 및 가격 전용 스냅샷의 개별 종목·차트 탐색 모드.
- 가져온 스냅샷과 세션의 브라우저 로컬 저장, CSV 내보내기, 차트 캡처.

## 합성 데이터로 실행
이 폴더에서 Python 3 및 Node.js 22 이상으로 실행합니다.
```sh
node test.js fixture 4500 > synthetic.json
python -m http.server 8765 --bind 127.0.0.1
```
http://127.0.0.1:8765/index.html 에 접속하여 **Import**에서 `synthetic.json`을 선택하고 세션을 시작합니다. 합성 봉은 테스트 스크립트로 생성하며 시장 데이터가 아닙니다. 서버는 로컬 전용이며 같은 브라우저 프로필에서 세션을 이어가려면 같은 포트를 유지합니다.

실제 연습에는 사용 권한이 있는 데이터를 제공해야 합니다. 선택적 CSV 변환기는 데이터 제공처에 접속하지 않습니다.
```sh
python make_snapshot.py my_authorized_prices.csv my_snapshot.json
```
입력 헤더: `market,code,name,date,open,high,low,close,volume`. 시장 태그 KR/US/JP, YYYY-MM-DD 날짜, 수정하지 않은 양의 OHLC 및 양의 정수 거래량을 사용합니다. **가격 전용** 스냅샷으로 환율·기업행사·검증된 거래일 달력·거래정지 이력·완전한 포트폴리오 모드는 제공하지 않습니다. 누락 데이터를 임의 가격으로 채우지 마세요.

고급 원주가 스냅샷 스키마(버전 1)는 `schema`, `basis: "raw"`, 64자리 소문자 16진수 버전 식별자와 market, code, name, 일별 봉을 가진 자산을 요구합니다. 봉 필수 필드는 `d,o,h,l,c,v,fx,index,open,close,blocked,split,dividend`, 선택 필드는 `tax`, `fxKnownAt`입니다. UTC 개장·폐장 시각, 실제 기업행사, 개장 전에 알려진 환율, 거래일 달력 및 세금 정보는 검증된 원천에서 확보해야 합니다. 합성 예제는 구조만 보여주며 실제 거래 세션을 나타내지 않습니다. 가격 전용 변환기로 검증된 원주가 스냅샷을 생성할 수 없습니다.

## 한계
일봉 OHLC만으로 장중 거래 순서, 호가 우선순위 및 실제 체결확률을 알 수 없습니다. 엔진은 시가 주문 우선 등 결정론적 체결 가정을 사용합니다. 현재 종가 체결은 연습상의 규칙이며 그 종가를 신호로 사용하는 실전 전략의 실행 가능성을 입증하지 않습니다. 기본 비용은 예시이며 증권사 수수료나 세율 검증값이 아닙니다. 환율·분할·배당 필드는 독립 검증해야 하며 로컬 브라우저 저장소는 백업이 아닙니다.

## 검증
```sh
node test.js
python -m unittest -v test_snapshot
```
독립적인 오프라인 브라우저 회귀검증은 테스트 환경에서 Playwright와 Chromium을 설치해 수행합니다.
```sh
python -m pip install playwright
python -m playwright install chromium
python test_browser.py
```
공개 미리보기는 기존 앱 엔진과 차트를 유지하며 저장 이름 및 가져오기 흐름을 변경했습니다. 기존 DB 연결기, 사전 정의 종목군, 플랫폼별 배포 패키지 및 모든 비공개 데이터는 제외합니다. 제3자 html-to-image 스크립트는 [MIT 고지](vendor/LICENSE.txt)와 함께 배포합니다.

[애플리케이션으로 돌아가기](../README.md)
