"""Command line: `liquidus <command>`."""

from __future__ import annotations

import argparse
import datetime as dt


def _fetch(args) -> None:
    if args.source == "binance":
        from .data import binance

        for sym in args.symbol.split(","):
            binance.update(sym.upper(), dt.date.fromisoformat(args.start), args.intervals.split(","), not args.no_oi)
    elif args.source == "coinalyze":
        from .data import coinalyze

        from .data import venues

        for sym in args.symbol.split(","):
            for interval in ("1hour", "daily"):
                for kind in ("liq", "oi"):
                    coinalyze.update(f"{sym.upper()}_PERP.A", interval, kind)
            venues.update(sym.upper(), ("1hour", "daily"))  # Bybit + OKX liquidations (fitting target)


def main(argv=None) -> None:
    ap = argparse.ArgumentParser(prog="liquidus")
    sub = ap.add_subparsers(dest="cmd", required=True)
    f = sub.add_parser("fetch", help="download market data into $LIQUIDUS_DATA (default ./data)")
    f.add_argument("source", choices=["binance", "coinalyze"])
    f.add_argument("--symbol", default="BTCUSDT", help="comma-separated, e.g. BTCUSDT,ETHUSDT")
    f.add_argument("--start", default="2025-07-01", help="first UTC day (Binance only)")
    f.add_argument("--intervals", default="1h,1m", help="Binance candle intervals")
    f.add_argument("--no-oi", action="store_true", help="skip open interest (Binance only)")
    args = ap.parse_args(argv)
    if args.cmd == "fetch":
        _fetch(args)


if __name__ == "__main__":
    main()
