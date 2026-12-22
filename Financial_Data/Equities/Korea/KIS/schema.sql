-- Independent local research store. Keep source price bases and environments separate.
CREATE TABLE IF NOT EXISTS kis_daily_prices (
    environment TEXT NOT NULL CHECK (environment IN ('demo', 'real')),
    market TEXT NOT NULL CHECK (market = 'J'),
    symbol TEXT NOT NULL,
    trade_date TEXT NOT NULL,
    price_basis TEXT NOT NULL CHECK (price_basis IN ('original', 'adjusted')),
    open_price TEXT NOT NULL,
    high_price TEXT NOT NULL,
    low_price TEXT NOT NULL,
    close_price TEXT NOT NULL,
    volume INTEGER NOT NULL CHECK (volume >= 0),
    trading_value TEXT,
    collected_at_utc TEXT NOT NULL,
    PRIMARY KEY (environment, market, symbol, trade_date, price_basis)
);
CREATE INDEX IF NOT EXISTS kis_daily_date_lookup
    ON kis_daily_prices(environment, market, trade_date, price_basis, symbol);
