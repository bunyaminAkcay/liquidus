import datetime as dt
import json

from liquidus.data import binance


def test_listing_date_from_first_daily_candle(monkeypatch):
    first = int(dt.datetime(2024, 4, 11, tzinfo=dt.UTC).timestamp() * 1000)
    monkeypatch.setattr(binance, "_http", lambda url: json.dumps([[first, "1", "1", "1", "1", "0"]]).encode())
    assert binance.listing_date("TAOUSDT") == dt.date(2024, 4, 11)


def test_update_starts_at_listing_not_at_default(monkeypatch):
    seen = {}
    monkeypatch.setattr(binance, "listing_date", lambda s: dt.date(2024, 4, 11))
    monkeypatch.setattr(binance, "klines", lambda s, iv, start, end: seen.setdefault("start", start) and binance.pd.DataFrame(columns=["t"]))
    monkeypatch.setattr(binance.store, "merge_save", lambda *a, **k: ([], []))
    binance.update("TAOUSDT", dt.date(2019, 9, 1), ["5m"], with_oi=False)
    assert seen["start"] == dt.date(2024, 4, 11)


def test_update_keeps_start_when_listing_unknown(monkeypatch):
    seen = {}
    monkeypatch.setattr(binance, "listing_date", lambda s: None)
    monkeypatch.setattr(binance, "klines", lambda s, iv, start, end: seen.setdefault("start", start) and binance.pd.DataFrame(columns=["t"]))
    monkeypatch.setattr(binance.store, "merge_save", lambda *a, **k: ([], []))
    binance.update("XUSDT", dt.date(2019, 9, 1), ["5m"], with_oi=False)
    assert seen["start"] == dt.date(2019, 9, 1)
