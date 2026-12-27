"""Collect a single Korean equity's historical daily prices."""
import argparse
import sys

from naver_source import CHARTS, DataError, NaverClient, ProviderError, historical
from prices import save


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("code", help="Six-character Naver domestic security code")
    p.add_argument("start", help="YYYY-MM-DD, inclusive")
    p.add_argument("end", help="YYYY-MM-DD, inclusive")
    p.add_argument("output", help="Local CSV output")
    p.add_argument("--authorized", action="store_true",
                   help="Confirm that your access and collection are permitted")
    p.add_argument("--delay", type=float, default=1.0)
    p.add_argument("--timeout", type=float, default=20.0)
    p.add_argument("--max-pages", type=int, default=160)
    p.add_argument("--max-requests", type=int, default=400)
    p.add_argument("--chart", choices=CHARTS, default="legacy")
    a = p.parse_args(argv)
    if not a.authorized:
        p.error("Network requests require --authorized and applicable permission")
    try:
        client = NaverClient(authorized=a.authorized, delay=a.delay, timeout=a.timeout,
                             max_requests=a.max_requests, chart=a.chart)
        frame, chart_error = historical(
            client, a.code, a.start, a.end, max_pages=a.max_pages,
            progress=lambda i, n: print(f"[history] page {i}/{n} (source maximum)", flush=True),
        )
        save(frame, a.output)
    except (DataError, ProviderError, ValueError, OSError) as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 1
    missing = int(frame.status.ne("ok").sum())
    print(f"Rows={len(frame)} dates={frame.date.min()}..{frame.date.max()} "
          f"incomplete={missing} requests={client.requests} output={a.output}")
    if chart_error:
        print(f"Adjusted series: {chart_error}", file=sys.stderr)
    print("Source coverage only; exchange-calendar completeness is not certified.")
    return 2 if missing else 0


if __name__ == "__main__":
    sys.exit(main())
