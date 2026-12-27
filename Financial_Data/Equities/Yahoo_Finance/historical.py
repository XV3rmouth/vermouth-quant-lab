"""Research reference: Yahoo Finance daily history for a single equity."""
import argparse
import sys

from yahoo_source import MARKETS, DataError, ProviderError, YahooClient, historical, save


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("region", choices=MARKETS)
    p.add_argument("ticker", help="Exact Yahoo symbol, e.g. 005930.KS, AAPL, 7203.T")
    p.add_argument("start", help="YYYY-MM-DD, inclusive")
    p.add_argument("end", help="YYYY-MM-DD, inclusive")
    p.add_argument("output", help="Local CSV output")
    p.add_argument("--authorized", action="store_true",
                   help="Confirm separate applicable access and data-use permission")
    p.add_argument("--delay", type=float, default=1.0)
    p.add_argument("--timeout", type=float, default=20.0)
    a = p.parse_args(argv)
    if not a.authorized:
        p.error("Do not make network calls without separate applicable permission")
    try:
        client = YahooClient(authorized=a.authorized, delay=a.delay, timeout=a.timeout)
        frame = historical(client, a.ticker, a.region, a.start, a.end)
        save(frame, a.output)
    except (DataError, ProviderError, ImportError, OSError, ValueError) as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 1
    incomplete = int(frame.status.ne("ok").sum())
    print(f"Rows={len(frame)} dates={frame.date.min()}..{frame.date.max()} "
          f"incomplete={incomplete} output={a.output}")
    print("Provider daily bars only; exchange prices, sessions and date coverage are not certified.")
    return 2 if incomplete else 0


if __name__ == "__main__":
    sys.exit(main())
