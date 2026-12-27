"""Collect all reported KRX stock rows for the latest available or specified date."""
import argparse
import sys

from krx_source import (
    DataError, ProviderError, add_common_args, daily_screen, make_client, print_progress, save,
)


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", help="Local CSV output")
    parser.add_argument("--date", help="Explicit observation date (YYYY-MM-DD)")
    parser.add_argument("--lookback-days", type=int, default=10)
    parser.add_argument("--sample-size", type=int, help="Only first N rows; not a full screen")
    add_common_args(parser)
    args = parser.parse_args(argv)
    try:
        client = make_client(args)
        rows, total = daily_screen(client, date=args.date, lookback_days=args.lookback_days,
                                   page_size=args.page_size, max_pages=args.max_pages,
                                   sample_size=args.sample_size, progress=print_progress)
        save(rows, args.output)
    except (DataError, ProviderError, OSError) as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 1
    incomplete = sum(row["status"] != "ok" for row in rows)
    print(f"Date={rows[0]['date']} rows={len(rows)}/{total} flagged={incomplete} requests={client.requests}")
    print("Provider-reported rows only; no adjusted prices or independent exchange-universe certification.")
    return 2 if incomplete or args.sample_size is not None else 0


if __name__ == "__main__":
    sys.exit(main())
