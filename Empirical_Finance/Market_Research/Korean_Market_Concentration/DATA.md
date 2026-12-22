# Data and Limitations

The original research used KRX capitalization and index observations, historical Naver adjusted prices, and FTC corporate-group membership information. The common market proxy ends September 11, 2026; the group price study ends November 30, 2026.

## Price definitions

The original price audit distinguished regular-session unadjusted closes from final prices including after-hours trading and legacy adjusted prices. A Samsung Electronics split example showed why unadjusted prices cannot be used directly for long-horizon returns. A SK Hynix capital-reduction observation in April 2003 materially affected cross-source return agreement; sensitivity analysis was recorded in the original study. Dividend-inclusive total returns were not established.

## Limitations

- Official index divisor and construction were not fully replicated.
- Complete market capitalization coverage after September 2026 was unavailable.
- November 2026 group membership was not fully reconciled with the May membership snapshot.
- Ex-post fixed group selection limits historical investability and causal interpretation.
- Independent historical industry factors and matched non-group controls were unavailable.
- Transaction costs and dividend-inclusive total returns are not established.

The original integrated report recorded 52 tests and four subtests passing in pandas 2.3.3. This public transfer did not rerun those tests or reproduce the original results.

## Source references

- [KRX Data Marketplace](https://data.krx.co.kr/)
- [Naver Finance](https://stock.naver.com/)
- [Korea Fair Trade Commission](https://www.ftc.go.kr/)

Raw data, source responses and database extracts are not redistributed. The portable analysis accepts a locally prepared candidate panel and independent calendar. See [reproduction](REPRODUCTION.md). Full source reconstruction remains pending data-rights and implementation review.

[Back to research](README.md)
