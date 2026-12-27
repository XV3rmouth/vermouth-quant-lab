"""Collect a single KRX equity's daily history using the FSC official API."""
import argparse
import sys

from krx_source import (
    DataError, ProviderError, add_common_args, historical, make_client, print_progress, save,
)


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("code")
    parser.add_argument("start", help="YYYY-MM-DD (inclusive)")
    parser.add_argument("end", help="YYYY-MM-DD (inclusive)")
    parser.add_argument("output", help="Local CSV output")
    parser.add_argument("--isin", help="Optional ISIN for disambiguation")
    add_common_args(parser)
    args = parser.parse_args(argv)
    try:
        client = make_client(args)
        rows = historical(client, args.code, args.start, args.end, isin=args.isin,
                          page_size=args.page_size, max_pages=args.max_pages,
                          progress=print_progress)
        save(rows, args.output)
    except (DataError, ProviderError, OSError) as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 1
    incomplete = sum(row["status"] != "ok" for row in rows)
    print(f"Rows={len(rows)} dates={rows[0]['date']}..{rows[-1]['date']} "
          f"flagged={incomplete} requests={client.requests}")
    print("Provider observations only; no adjusted prices, independent calendar or delisting coverage certification.")
    return 2 if incomplete else 0


if __name__ == "__main__":
    sys.exit(main())
