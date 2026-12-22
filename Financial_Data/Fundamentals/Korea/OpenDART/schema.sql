CREATE TABLE IF NOT EXISTS dart_filing_history (
    receipt_no TEXT PRIMARY KEY NOT NULL,
    corp_code TEXT NOT NULL,
    stock_code TEXT,
    report_name TEXT NOT NULL,
    reported_period_month TEXT,
    filing_date TEXT NOT NULL,
    available_from TEXT NOT NULL,
    remark TEXT NOT NULL,
    collected_at_utc TEXT NOT NULL
);
CREATE INDEX IF NOT EXISTS dart_filing_availability
    ON dart_filing_history(corp_code, available_from, receipt_no);
