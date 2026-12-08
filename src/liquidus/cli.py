"""Command line: `liquidus <command>`."""

from __future__ import annotations

import argparse
import datetime as dt


def _fetch(args) -> None:
    if args.source == "binance":
        from .data import binance

        for sym in args.symbol.split(","):
            binance.update(sym.upper(), dt.date.fromisoformat(args.start), args.intervals.split(","), not args.no_oi)
    elif args.source == "chd":
        from .data import chd

        end = args.end or (dt.datetime.now(dt.UTC).date() - dt.timedelta(days=1)).isoformat()
        symbols = [s.upper() for s in args.symbol.split(",")]
        chd.fetch(symbols, end)
        for sym in symbols:
            print(sym, chd.reduce(sym), flush=True)
    elif args.source == "coinalyze":
        from .data import coinalyze, venues

        for sym in args.symbol.split(","):
            for interval in ("1hour", "daily"):
                for kind in ("liq", "oi"):
                    coinalyze.update(f"{sym.upper()}_PERP.A", interval, kind)
            venues.update(sym.upper(), ("1hour", "daily"))  # Bybit + OKX liquidations (fitting target)


def _evaluate(args) -> None:
    from . import evaluate
    from .model.spec import load_model

    raw = load_model(args.model).raw
    sets = {"holdout": raw.get("holdout_coins", []), "fit": raw.get("fit_coins", [])}
    sets["all"] = sets["fit"] + sets["holdout"]
    coins = sets.get(args.coins) or [c.strip().upper() for c in args.coins.split(",")]
    res = evaluate.run(coins, args.start, args.end, args.model, args.jobs, not args.no_bootstrap, args.liq_lag)
    print(evaluate.format_table(res))
    if args.out:
        evaluate.save(res, args.out)


def main(argv=None) -> None:
    ap = argparse.ArgumentParser(prog="liquidus")
    sub = ap.add_subparsers(dest="cmd", required=True)
    f = sub.add_parser("fetch", help="download market data into $LIQUIDUS_DATA (default ./data)")
    f.add_argument("source", choices=["binance", "coinalyze", "chd"])
    f.add_argument("--symbol", default="BTCUSDT", help="comma-separated, e.g. BTCUSDT,ETHUSDT")
    f.add_argument("--start", default="2019-09-01", help="first UTC day (Binance only; the archive starts at listing)")
    f.add_argument(
        "--intervals", default="1h,5m", help="Binance candle intervals (1m is optional: finer intrahour detail)"
    )
    f.add_argument("--no-oi", action="store_true", help="skip open interest (Binance only)")
    f.add_argument("--end", default=None, help="last UTC day (chd only; default yesterday)")

    r = sub.add_parser("reduce-chd", help="sum downloaded cryptohftdata events into hourly tables")
    r.add_argument("--symbol", required=True)
    r.add_argument("--raw", default=None, help="download directory (default <data>/chd/raw)")

    e = sub.add_parser("evaluate", help="validate a model against real liquidations (see liquidus.evaluate)")
    e.add_argument("--model", default="v1")
    e.add_argument("--coins", default="holdout", help="'holdout', 'fit', 'all' or a comma-separated list")
    e.add_argument("--start", default="2025-11-01")
    e.add_argument("--end", default="2026-10-01", help="exclusive")
    e.add_argument("--jobs", type=int, default=1)
    e.add_argument("--no-bootstrap", action="store_true")
    e.add_argument("--out", default=None, help="write the full result (JSON)")
    e.add_argument("--liq-lag", type=int, default=0, help="sensitivity: liquidation input from N hours earlier")
    s = sub.add_parser("serve", help="local chart server (needs the [server] extra)")
    s.add_argument("--host", default="127.0.0.1")
    s.add_argument("--port", type=int, default=8000)
    s.add_argument("--model", default="v1")
    s.add_argument("--bars", type=int, default=1000, help="bars kept per timeframe")
    s.add_argument("--refresh", type=int, default=0, help="download new data every N minutes (0 = off)")
    s.add_argument("--symbol", default="", help="comma-separated coins to build at start")
    args = ap.parse_args(argv)
    if args.cmd == "fetch":
        _fetch(args)
    elif args.cmd == "reduce-chd":
        from pathlib import Path

        from .data import chd

        for sym in args.symbol.split(","):
            print(sym, chd.reduce(sym.upper(), Path(args.raw) if args.raw else None), flush=True)
    elif args.cmd == "evaluate":
        _evaluate(args)
    elif args.cmd == "serve":
        from .server import serve

        syms = [x.strip().upper() for x in args.symbol.split(",") if x.strip()]
        serve(args.host, args.port, args.model, args.bars, args.refresh, syms)


if __name__ == "__main__":
    main()
