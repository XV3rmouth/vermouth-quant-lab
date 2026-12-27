[한국어](README.md) | **English**

# Net Current Asset Value (NCAV)

**Status: Pending Revalidation — historical signal calculation implemented.**

**Description**

Research on the net current asset value factor, comparing current assets less total liabilities against market capitalization. The original research implements a baseline using available annual filings, a multi-filing persistence variant, alternative equal/rank/NCAV weighting, parameter and rebalance-date sensitivity, and event-study horizons.

**Conclusion**

The existing implementation has not been revalidated on a current Korean point-in-time dataset. No profitability or investability conclusion is established. A portable subset constructs the original baseline ranking from local historical filing vintages. The research is distinct from a live trading strategy.

## Local execution

Use [the requirements](requirements.txt) and prepare authorized data:

- Filing CSV: `code,fiscal_end_date,available_from,current_assets,total_liabilities,net_income`. Use annual statements with consistently selected consolidated/separate scope, retaining each original and restated vintage **at its actual availability**. Do not backdate later revisions. Dates must reflect information already available at the signal close; after-close announcements become available on the following session. All statement amounts share the market-cap currency and units.
- Market CSV: `signal_date,code,market_cap`. At each historical signal close, supply only companies belonging to the date-specific eligible non-financial universe.

```bash
python -m pip install -r requirements.txt
python -m unittest discover -s tests -v
python ncav_signal.py --filings /path/to/filings.csv --market /path/to/signals.csv --minimum-ratio 1 --top-n 10 --positive-net-income --weighting equal --out /path/to/new-output
```

Example parameters illustrate a research design; they are not investment recommendations. The script produces historical research targets and filing-coverage counts; no order execution or return series is implemented. The script selects the latest fiscal period among filing vintages whose effective dates are no later than the signal, and retains revisions until they actually become available. Ambiguous duplicate filing vintages are rejected. Missing filings remain visible as a coverage shortfall; a complete historical universe and validated statements are still prerequisites.

For a subsequent backtest, the original baseline uses next-session open execution, not same-close execution. Historical corporate-action-adjusted execution and valuation data, terminal settlements, fees, tradability and accounting must be validated before claiming portfolio returns. The extended quarterly and event-study pipelines are not included.

[Back to Factor Investing](../README.en.md)
