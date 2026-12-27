[한국어](README.md) | **English**

# Korea — Fundamentals

## [OpenDART](OpenDART/README.en.md)

Official corporate disclosure and financial statement services. Filing dates, receipt numbers, original reports, amended reports, company identifiers and reported financial facts are useful for constructing point-in-time research inputs. A standalone receipt-metadata collector and SQLite schema are provided; the implementation has offline tests but no new live verification. Numerical financial-statement reconstruction is pending.

## KIS

Earlier research used balance-sheet and income-statement requests and valuation snapshots from the [KIS developer API](https://apiportal.koreainvestment.com/intro). Prior source research identified October 2026 notices about changes to domestic fundamental services but did not verify their full text, affected endpoint list or effective availability. Existing API examples are not proof that those endpoints still work. Current access and historical financial coverage must be verified before using them.

## Other Sources

- [FnGuide](https://www1.fnguide.com/Home/AllServices): financial statements, ratios and reference data. Distinguish web snapshots from licensed data products. Historical vintage, access rights and automated collection permissions are not established here.
- [KIND](https://kind.krx.co.kr/): exchange disclosures and listing, delisting and corporate-action context, rather than a normalized financial-statement dataset.

See [data quality guidelines](../../DATA_QUALITY.md) for publication timing, statement conventions and reproducible historical inputs. No raw data is distributed.

[Back to Fundamentals](../README.en.md)
