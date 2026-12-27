"""User-triggered provider search and exact ticker identity preview."""
from collections.abc import Mapping

from yahoo_builder import parse_tickers, confirmed_identity

US_EXCHANGES = frozenset(("NMS", "NGM", "NCM", "NYQ", "ASE", "PCX", "BATS", "BTS", "PNK", "OQB", "OQX", "OTC"))
SEARCH_LIMIT = 20


def provider_search(query):
    import yfinance as yf
    return yf.Search(query, max_results=SEARCH_LIMIT, news_count=0, lists_count=0,
                     include_cb=False, include_nav_links=False, include_research=False,
                     include_cultural_assets=False, enable_fuzzy_query=False,
                     recommended=0, timeout=20, raise_errors=True).quotes


def provider_metadata(ticker):
    import yfinance as yf
    # Request only the identity keys used by confirmed_identity; do not expand lazy metadata.
    return yf.Ticker(ticker).get_history_metadata()


def search_tickers(query, *, authorized=False, fetch=provider_search):
    if not authorized:
        raise ValueError("Confirm provider permission first.")
    query = query.strip()
    if not query or len(query) > 120 or any(ord(c) < 32 for c in query):
        raise ValueError("Enter a company name or ticker (1–120 characters).")
    result, seen = [], set()
    try:
        candidates = fetch(query)
    except Exception as exc:
        raise ValueError(f"Yahoo search failed ({type(exc).__name__}). Check connection or try again later.") from None
    for q in candidates:
        if not isinstance(q, Mapping) or q.get("quoteType") not in ("EQUITY", "ETF"):
            continue
        raw = q.get("symbol")
        if not isinstance(raw, str):
            continue
        try:
            parsed = parse_tickers(raw)
        except ValueError:
            continue
        if len(parsed) != 1 or parsed[0][0] != raw.upper():
            continue
        ticker, market = parsed[0]
        exchange = str(q.get("exchange") or "").strip().upper()
        name = str(q.get("longname") or q.get("shortname") or "").strip()
        short = str(q.get("shortname") or "").strip()
        if not name or ticker in seen:
            continue
        if market == "US" and exchange not in US_EXCHANGES:
            continue
        if market == "KR" and exchange != ("KSC" if ticker.endswith(".KS") else "KOE"):
            continue
        if market == "JP" and exchange != "JPX":
            continue
        seen.add(ticker)
        result.append({"ticker": ticker, "market": market, "name": name, "short_name": short,
                       "exchange": exchange, "exchange_name": str(q.get("exchDisp") or exchange),
                       "instrument_type": q["quoteType"]})
        if len(result) >= SEARCH_LIMIT:
            break
    return result


def preview_tickers(text, *, authorized=False, fetch=provider_metadata, progress=lambda _: None):
    if not authorized:
        raise ValueError("Confirm provider permission first.")
    tickers = parse_tickers(text)
    identities = {}
    for i, (ticker, market) in enumerate(tickers, 1):
        progress(f"Confirming [{i}/{len(tickers)}] {ticker}")
        try:
            identities[ticker] = confirmed_identity(fetch(ticker), ticker, market)
        except Exception as exc:
            # Do not expose request URLs, cookies, or provider exception contents.
            raise ValueError(f"Could not confirm {ticker} ({type(exc).__name__}). Check ticker and connection.") from None
    return identities


def display_name(item):
    short = item.get("short_name", "")
    name = item["name"]
    return f"{name} ({short})" if short and short.casefold() != name.casefold() else name


def append_tickers(text, selected):
    current = parse_tickers(text) if text.strip() else []
    existing = [t for t, _ in current]
    new = existing + [t for t in dict.fromkeys(selected) if t not in existing]
    if not new:
        return ""
    return ", ".join(t for t, _ in parse_tickers(", ".join(new)))
