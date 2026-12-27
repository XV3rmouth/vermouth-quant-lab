[한국어](README.md) | **English**

# OpenDART — Filing History and Financial Availability

OpenDART is an official disclosure source maintained by the Financial Supervisory Service. Its services include corporation identifiers, disclosure searches, original documents, financial statements, and financial indicators. The financial-statement API and bulk download products have different coverage; prior source research identified the full financial-statement API's business-year scope as 2015 onward, not proof that every reporter and historical revision is available.

## Receipt-level filing history

A financial-period date alone does not identify when information was public. This standalone example adapts a receipt-history collection workflow with the official disclosure-list endpoint:

- Collect by corporation code and receipt-date range, not by financial-period date.
- Request regular disclosures with `last_reprt_at=N` instead of limiting results to the final report.
- Split requests by calendar year and verify reported pagination and counts.
- Preserve receipt number, filing date, corporation and stock identifiers, report name, reported period month when present, and the returned remark. Correction remarks and names are preserved, not discarded; this is not a complete correction-to-original mapping.
- Compute a conservative first eligible session **strictly after** the receipt date using an independently supplied trading calendar.
- Store metadata by receipt number in local SQLite. Identical inputs are no-ops; differences fail rather than rewriting existing receipts.

This makes it possible to inspect filing availability, but **does not reconstruct historical numeric financial statements**. Latest statement values, even with earlier filing dates attached, are not necessarily the values originally published. Further work must join the original and amended document/fact revisions explicitly by receipt and validate account mappings, units, currency, and consolidated/separate statements. Interim income and cash-flow statements may report cumulative year-to-date values.

## Usage

Python 3.10+; no third-party dependencies. In this directory:

```bash
python -m unittest discover -s tests -v
```

The tests use only synthetic responses and mocked network operations. No real API or data was used to verify this version.

For authorized local collection, obtain your own OpenDART key and keep it in `DART_API_KEY`. Obtain the corporation's **eight-digit OpenDART corporation code** from the official corporation-code resource (not the six-digit stock code). Prepare a local text file of validated exchange trading dates, one ISO date per line, extending from at least one trading session at/before the start date to at least one after the end date. The script checks calendar bounds but does not verify holidays or the correctness of the supplied calendar.

An example using a synthetic placeholder corporation code:

```bash
python filing_history.py --corp-code 00000001 --start 2020-01-01 --end 2020-12-31 --calendar market_sessions.txt --db local_filings.sqlite --execute
```

Replace the placeholder ID with an authorized target, and use local input and database paths outside the repository. Without `--execute` no request is sent. The client uses only the official list endpoint, paced at one request per second by default, and stops on errors or exceeded limits; increase `--interval-seconds` as required by your account's terms. It does not access documents, XBRL archives, financial-statement APIs, or an operational database. A successful receipt list does not establish that every historical record was in the API response or that the financial data is ready for PIT research.

No provider data or credentials are distributed. Check the current API documentation, quotas, source rights and terms before collecting or redistributing anything.

- [filing_history.py](filing_history.py) · [SQLite schema](schema.sql) · [Synthetic tests](tests/test_filing_history.py)
- [OpenDART](https://opendart.fss.or.kr/intro/main.do)
- [Disclosure search API](https://opendart.fss.or.kr/guide/detail.do?apiGrpCd=DS001&apiId=2019001)
- [Full financial statement API](https://opendart.fss.or.kr/guide/detail.do?apiGrpCd=DS003&apiId=2019020)
- [Financial statement bulk downloads](https://opendart.fss.or.kr/disclosureinfo/fnltt/dwld/main.do)
- [Terms of use](https://opendart.fss.or.kr/intro/terms.do)

[Back to Korean Fundamentals](../README.en.md)
