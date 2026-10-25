"""QA extra tests: tier A accounting properties, golden values, error paths,
data-adapter parsing. Offline only (no network). Known defects are pinned with
xfail(strict=True) so the suite stays green and flips red when they are fixed.
"""
import json
import os
import random
import sys
from datetime import datetime, timedelta

import pandas as pd
import pytest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import crypto_backtester as cb  # noqa: E402

EPS = 1e-9


# ---------------------------------------------------------------- helpers
def make_df(rows, open_=None):
    """rows: (high, low, close) per day; open defaults to close"""
    start = datetime(2024, 1, 1)
    return pd.DataFrame([
        {"date": start + timedelta(days=i),
         "open": (open_[i] if open_ else c), "high": h,
         "low": lo, "close": c, "volume": 1.0}
        for i, (h, lo, c) in enumerate(rows)
    ])


class FakeProvider:
    def __init__(self, df):
        self.df = df

    def get_historical_data(self, ticker, start, end):
        return self.df


def build(zones, tps, deposit=1000.0, max_assets=1):
    p = cb.Portfolio("t", deposit, max_assets)
    assert p.add_asset(cb.Asset("BTC", zones, tps))
    return p


def run(portfolio, df):
    e = cb.BacktestEngine(portfolio, FakeProvider(df))
    e.run_backtest()
    return e


def random_path(rng, n=120, start=100.0):
    rows, price = [], start
    for _ in range(n):
        price = max(1.0, price * (1 + rng.uniform(-0.08, 0.09)))
        hi = price * (1 + rng.uniform(0, 0.06))
        lo = price * (1 - rng.uniform(0, 0.06))
        rows.append((hi, lo, price))
    return rows


TP_SETS = {
    "pct3": [cb.TakeProfit("percent", v) for v in (10, 25, 40)],
    "standard": [
        cb.TakeProfit("percent", 20), cb.TakeProfit("percent", 40),
        cb.TakeProfit("percent", 80), cb.TakeProfit("ath"),
        cb.TakeProfit("trailing"),
    ],
    "pct5": [cb.TakeProfit("percent", v) for v in (5, 10, 15, 20, 30)],
}


# ------------------------------------------- tier A: accounting properties
@pytest.mark.parametrize("seed", range(150))
def test_property_accounting_invariants(seed):
    rng = random.Random(seed)
    zones = [cb.Zone(100.0, 70.0)]
    if seed % 2:
        zones.append(cb.Zone(70.0, 40.0))
    tps = TP_SETS[list(TP_SETS)[seed % 3]]
    deposit = rng.choice([500.0, 1000.0, 12345.67])
    p = build(zones, tps, deposit)
    engine = run(p, make_df(random_path(rng)))
    asset = p.assets[0]
    pos = engine.positions["BTC"]
    trades = engine.trade_logger.trades
    buys = [t for t in trades if t.action == "buy"]
    sells = [t for t in trades if t.action == "sell"]

    # invested == sum of buys, never above the asset allocation / deposit
    assert pos.total_invested == pytest.approx(sum(t.amount_usd for t in buys))
    assert pos.total_invested <= p.allocation_per_asset + EPS
    assert p.allocation_per_asset <= deposit + EPS

    # each (zone, level) bought at most once, only with the fixed 20% size
    nonzero = [a for z in pos.zone_investments for a in z if a > 0]
    assert len(nonzero) == len(buys) <= 5 * len(zones)
    assert all(a == pytest.approx(asset.allocation_per_zone * 0.2)
               for a in nonzero)

    # no negative quantities anywhere
    assert all(q >= 0 for z in pos.zone_quantities for q in z)
    assert all(s >= 0 for s in pos.tp_sold_quantity)
    assert pos.get_current_quantity() >= -EPS
    assert sum(t.quantity for t in sells) <= pos.total_quantity + 1e-7

    # trade-level consistency: amount == price * quantity, positive, ordered
    for t in trades:
        assert t.price > 0 and t.quantity > 0 and t.amount_usd > 0
        assert t.amount_usd == pytest.approx(t.price * t.quantity)
    assert [t.date for t in trades] == sorted(t.date for t in trades)

    # derived cash (deposit - buys + sells) never negative at any trade
    cash = deposit
    for t in trades:
        cash += -t.amount_usd if t.action == "buy" else t.amount_usd
        assert cash >= -EPS

    # stats agree with the log
    stats = engine.trade_logger.get_statistics(p)
    assert stats["total_invested"] == pytest.approx(pos.total_invested)
    assert stats["realized_profit"] == pytest.approx(
        stats["total_received"] - stats["total_invested"])

    # a stop-out (level 0) always flattens the position
    stop_idx = [i for i, t in enumerate(trades)
                if t.action == "sell" and t.level == 0]
    for i in stop_idx:
        later_buys = [t for t in trades[i + 1:] if t.action == "buy"]
        if not later_buys:
            assert pos.get_current_quantity() == pytest.approx(0, abs=1e-7)


def test_property_runs_are_deterministic():
    rows = random_path(random.Random(7))
    a = run(build([cb.Zone(100, 70)], TP_SETS["pct3"]), make_df(rows))
    b = run(build([cb.Zone(100, 70)], TP_SETS["pct3"]), make_df(rows))
    assert a.trade_logger.get_trades_df().equals(b.trade_logger.get_trades_df())


# -------------------------------------------------------- golden values
def test_golden_full_zone_buy_and_first_tp():
    """Hand-computed: 5 buys of $200 at 100/90/80/70/60, TP +100%."""
    p = build([cb.Zone(100.0, 60.0)], [cb.TakeProfit("percent", 100.0)])
    # day1 low 55 touches all 5 levels; day2 high 160 >= TP 154.886
    engine = run(p, make_df([(101, 55, 70), (160, 70, 150)]))
    pos = engine.positions["BTC"]
    assert pos.total_invested == pytest.approx(1000.0)
    assert pos.total_quantity == pytest.approx(12.912698412698413)
    assert pos.get_average_price() == pytest.approx(77.44314689612784)
    sells = [t for t in engine.trade_logger.trades if t.action == "sell"]
    assert len(sells) == 1
    assert sells[0].price == pytest.approx(154.88629379225569)
    assert sells[0].quantity == pytest.approx(2.5825396825396827)
    assert sells[0].amount_usd == pytest.approx(400.0)
    stats = engine.trade_logger.get_statistics(p)
    assert stats["realized_profit"] == pytest.approx(400.0 - 1000.0)


def test_golden_two_zone_allocation_amounts():
    p = cb.Portfolio("t", 1000.0, 2)
    a = cb.Asset("BTC", [cb.Zone(100, 80), cb.Zone(60, 40)],
                 [cb.TakeProfit("percent", 50)])
    assert p.add_asset(a)
    engine = run(p, make_df([(101, 39, 50)]))
    buys = [t for t in engine.trade_logger.trades if t.action == "buy"]
    assert len(buys) == 10
    assert all(t.amount_usd == pytest.approx(50.0) for t in buys)
    assert engine.positions["BTC"].total_invested == pytest.approx(500.0)
    assert p.free_cash == 500.0


def test_golden_ath_tp_floor_and_trailing_inf():
    p = build([cb.Zone(100.0, 100.0)], [cb.TakeProfit("ath")])
    engine = run(p, make_df([(101, 99, 100), (399, 150, 300)]))
    # ATH structural high 399 < 4 * avg(100) = 400 -> floor 400 not reached
    assert [t for t in engine.trade_logger.trades if t.action == "sell"] == []


def test_stop_loss_sells_at_close_not_stop_price():
    tps = [cb.TakeProfit("percent", v) for v in (10, 20, 30)]
    p = build([cb.Zone(100.0, 100.0)], tps)
    engine = run(p, make_df([(101, 99, 100), (140, 100, 135), (120, 90, 95)]))
    stop = [t for t in engine.trade_logger.trades if t.level == 0][0]
    assert stop.price == 95  # fills at close (gap/slippage-free, documented)
    pos = engine.positions["BTC"]
    # TP1..3 each sell 20% of the remainder: remaining = 0.8**3 of total
    assert stop.quantity == pytest.approx(pos.total_quantity * 0.8 ** 3)


def test_stop_loss_not_active_before_third_tp():
    tps = [cb.TakeProfit("percent", v) for v in (10, 500, 600)]
    p = build([cb.Zone(100.0, 100.0)], tps)
    engine = run(p, make_df([(101, 99, 100), (115, 100, 112), (112, 50, 60)]))
    assert not engine.positions["BTC"].stop_loss_active
    assert all(t.level != 0 for t in engine.trade_logger.trades)


def test_fourth_tp_arms_trailing_stop_at_structural_low():
    tps = [cb.TakeProfit("percent", v) for v in (10, 20, 30, 40)]
    p = build([cb.Zone(100.0, 100.0)], tps)
    df = make_df([(101, 99, 100), (150, 100, 145), (146, 98, 99)])
    engine = run(p, df)
    pos = engine.positions["BTC"]
    assert pos.trailing_stop_active
    assert pos.stop_loss_price == pytest.approx(98.0)  # df low min (no MA200)


# ---------------------------------------------------- error paths (tier A/B)
def write_cfg(tmp_path, text):
    cfg = tmp_path / "cfg.json"
    cfg.write_text(text, encoding="utf-8")
    return cfg


def call_main(monkeypatch, tmp_path, cfg, df=None):
    monkeypatch.chdir(tmp_path)
    monkeypatch.setattr(sys, "argv", ["bt", "--config", str(cfg)])
    monkeypatch.setattr(
        cb.BinanceAPI, "get_historical_data",
        lambda self, t, s, e: df if df is not None else pd.DataFrame())
    return cb.main()


GOOD_ASSET = ('{"ticker": "BTC", "zones": [{"price_from": 10,'
              ' "price_to": 5}], "take_profits":'
              ' [{"tp_type": "percent", "value": 10}]}')


@pytest.mark.parametrize("text", [
    "{ not json",
    "[]",
    '{"name": "x"}',
    '{"name":"x","deposit":100,"max_assets":1,"assets":{}}',
    '{"name":"x","deposit":"abc","max_assets":1,"assets":[]}',
    '{"name":"x","deposit":100,"max_assets":0,"assets":[' + GOOD_ASSET + ']}',
    '{"name":"x","deposit":100,"max_assets":1,"assets":[{"ticker":"BTC"}]}',
    '{"name":"x","deposit":100,"max_assets":1,"assets":[' + GOOD_ASSET + ','
    + GOOD_ASSET + ']}',
    '{"name":"x","deposit":100,"max_assets":1,"assets":[{"ticker":"BTC",'
    '"zones":[{"price_from":10}],"take_profits":[{"tp_type":"percent"}]}]}',
], ids=["bad-json", "json-list", "missing-fields", "assets-not-list",
        "deposit-nan-text", "max-assets-zero", "asset-incomplete",
        "asset-limit", "zone-missing-price"])
def test_main_bad_config_exits_1_without_csv(tmp_path, monkeypatch, text):
    cfg = write_cfg(tmp_path, text)
    assert call_main(monkeypatch, tmp_path, cfg) == 1
    assert not list((tmp_path / "results").glob("*.csv"))


def test_main_missing_config_file_exits_1(tmp_path, monkeypatch):
    assert call_main(monkeypatch, tmp_path, tmp_path / "nope.json") == 1


def test_main_zero_assets_exits_1(tmp_path, monkeypatch):
    cfg = write_cfg(
        tmp_path,
        '{"name":"x","deposit":100,"max_assets":1,"assets":[]}')
    assert call_main(monkeypatch, tmp_path, cfg) == 1


def test_main_no_config_non_tty_exits_1(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    monkeypatch.setattr(sys, "argv", ["bt"])
    monkeypatch.setattr(sys.stdin, "isatty", lambda: False, raising=False)
    assert cb.main() == 1


def test_main_second_asset_without_data_exits_1_no_csv(tmp_path, monkeypatch):
    cfg = write_cfg(
        tmp_path,
        json.dumps({"name": "x", "deposit": 200, "max_assets": 2, "assets": [
            {"ticker": "BTC", "zones": [{"price_from": 100,
                                         "price_to": 100}],
             "take_profits": [{"tp_type": "percent", "value": 10}]},
            {"ticker": "ZZZ", "zones": [{"price_from": 100,
                                         "price_to": 100}],
             "take_profits": [{"tp_type": "percent", "value": 10}]}]}))
    good = make_df([(101, 99, 100)])

    def fake(self, t, s, e):
        return good if t == "BTC" else pd.DataFrame()

    monkeypatch.chdir(tmp_path)
    monkeypatch.setattr(sys, "argv", ["bt", "--config", str(cfg)])
    monkeypatch.setattr(cb.BinanceAPI, "get_historical_data", fake)
    assert cb.main() == 1
    assert not list((tmp_path / "results").glob("*.csv"))


def test_main_no_trades_writes_header_only_csv(tmp_path, monkeypatch):
    cfg = write_cfg(
        tmp_path,
        '{"name":"x","deposit":100,"max_assets":1,"assets":[' + GOOD_ASSET
        + ']}')
    assert call_main(monkeypatch, tmp_path, cfg,
                     make_df([(500, 400, 450)] * 3)) == 0
    files = list((tmp_path / "results").glob("*.csv"))
    assert len(files) == 1
    assert files[0].read_text().strip() == (
        "date,asset,action,price,amount_usd,quantity,level")


def test_main_csv_roundtrip_matches_trade_log(tmp_path, monkeypatch):
    cfg = write_cfg(
        tmp_path,
        '{"name":"rt","deposit":1000,"max_assets":1,"assets":[{"ticker":'
        '"btc","zones":[{"price_from":100,"price_to":100}],"take_profits":'
        '[{"tp_type":"percent","value":10}]}]}')
    assert call_main(monkeypatch, tmp_path, cfg,
                     make_df([(101, 99, 100), (130, 100, 120)])) == 0
    df = pd.read_csv(next((tmp_path / "results").glob("*.csv")))
    buys, sells = df[df.action == "buy"], df[df.action == "sell"]
    assert len(buys) == 5 and len(sells) == 1
    assert buys.amount_usd.sum() == pytest.approx(1000.0)
    assert (df.asset == "BTC").all()  # ticker upper-cased


def test_config_zone_explicit_levels_honoured():
    p = cb.PortfolioFactory.from_config({
        "name": "x", "deposit": 100, "max_assets": 1, "assets": [{
            "ticker": "eth",
            "zones": [{"price_from": 10, "price_to": 5,
                       "levels": [10, 9, 8, 7, 6]}],
            "take_profits": [{"tp_type": "percent", "value": 5}]}]})
    assert p.assets[0].ticker == "ETH"
    assert p.assets[0].zones[0].levels == [10, 9, 8, 7, 6]


# ------------------------------------------------ data adapter (offline)
class FakeResp:
    def __init__(self, status, payload=None, text=""):
        self.status_code, self._p, self.text = status, payload, text

    def json(self):
        return self._p


class FakeSession:
    def __init__(self, responses):
        self.responses, self.calls = list(responses), []
        self.headers = {}

    def get(self, url, params=None, timeout=None):
        self.calls.append(params)
        r = self.responses.pop(0)
        if isinstance(r, Exception):
            raise r
        return r


def candle(i):
    t = 1_700_000_000_000 + i * 86_400_000
    return [t, "1", "2", "0.5", "1.5", "10", t + 86_399_999]


def api_with(monkeypatch, responses):
    monkeypatch.setattr(cb.time, "sleep", lambda s: None)
    api = cb.BinanceAPI()
    api.session = FakeSession(responses)
    return api


def test_adapter_paginates_and_sorts(monkeypatch):
    page1 = [candle(i) for i in range(1000)]
    page2 = [candle(i) for i in range(1000, 1250)]
    api = api_with(monkeypatch, [FakeResp(200, page1), FakeResp(200, page2)])
    df = api.get_historical_data("BTC", "2020-01-01", "2030-01-01")
    assert len(df) == 1250
    assert df["date"].is_monotonic_increasing
    assert df["date"].is_unique
    assert api.session.calls[0]["symbol"] == "BTCUSDT"
    assert api.session.calls[1]["startTime"] == page1[-1][6] + 1
    assert {"open", "high", "low", "close"} <= set(df.columns)
    assert (df["high"] >= df["low"]).all()


def test_adapter_http_error_returns_empty(monkeypatch):
    api = api_with(monkeypatch, [FakeResp(400, text="bad symbol")])
    assert api.get_historical_data("ZZZ", "2020-01-01", "2021-01-01").empty


def test_adapter_exception_returns_empty(monkeypatch):
    api = api_with(monkeypatch, [RuntimeError("down")])
    assert api.get_historical_data("BTC", "2020-01-01", "2021-01-01").empty


def test_adapter_bad_date_returns_empty(monkeypatch):
    api = api_with(monkeypatch, [])
    assert api.get_historical_data("BTC", "not-a-date", "2021-01-01").empty


def test_data_provider_caches(monkeypatch):
    n = {"c": 0}

    def fake(self, t, s, e):
        n["c"] += 1
        return make_df([(2, 1, 1)])

    monkeypatch.setattr(cb.BinanceAPI, "get_historical_data", fake)
    dp = cb.DataProvider()
    dp.get_historical_data("BTC", "a", "b")
    dp.get_historical_data("BTC", "a", "b")
    assert n["c"] == 1


# ------------------------------- KNOWN DEFECTS (xfail strict, see QA.md s.6)
@pytest.mark.xfail(strict=True, reason=(
    "QA-1: structural_high/low computed on the WHOLE dataframe -> ATH TP "
    "target and trailing-stop level use future data (look-ahead)"))
def test_no_lookahead_ath_target_independent_of_future():
    prefix = [(101, 99, 100), (450, 150, 300)]

    def trades_upto_day1(future_high):
        rows = prefix + [(future_high, 150, 300)]
        p = build([cb.Zone(100.0, 100.0)], [cb.TakeProfit("ath")])
        e = run(p, make_df(rows))
        cutoff = datetime(2024, 1, 2)
        return [(t.date, t.action, t.price) for t in e.trade_logger.trades
                if t.date <= cutoff]

    assert trades_upto_day1(450) == trades_upto_day1(5000)


@pytest.mark.xfail(strict=True, reason=(
    "QA-2: limit buys fill at the level price even when the bar opens "
    "below it (gap down) -> optimistic fill"))
def test_gap_down_buy_not_filled_above_open():
    p = build([cb.Zone(100.0, 100.0)], [cb.TakeProfit("percent", 50)])
    df = make_df([(60, 50, 55)], open_=[50])
    buys = [t for t in run(p, df).trade_logger.trades if t.action == "buy"]
    assert buys and all(t.price <= 50 for t in buys)


@pytest.mark.parametrize("zone", [
    pytest.param({"price_from": 100, "price_to": -50}, id="negative-price",
                 marks=pytest.mark.xfail(strict=True, reason=(
                     "QA-3: zone prices not validated; negative level gives "
                     "a negative buy quantity"))),
    pytest.param({"price_from": 60, "price_to": 100}, id="inverted-zone",
                 marks=pytest.mark.xfail(strict=True, reason=(
                     "QA-3: price_from < price_to accepted silently"))),
    pytest.param({"price_from": 100, "price_to": 0}, id="zero-price",
                 marks=pytest.mark.xfail(strict=True, reason=(
                     "QA-3: price_to == 0 accepted (level 0 -> ZeroDivision "
                     "at buy time)"))),
    pytest.param({"price_from": 100, "price_to": 60,
                  "levels": [100, 90, 80, 70, 60, 50]}, id="six-levels",
                 marks=pytest.mark.xfail(strict=True, reason=(
                     "QA-4: explicit levels not required to be 5 -> "
                     "IndexError mid-run"))),
])
def test_config_invalid_zone_rejected_at_load(zone):
    with pytest.raises(ValueError):
        cb.PortfolioFactory.from_config({
            "name": "x", "deposit": 1000, "max_assets": 1, "assets": [{
                "ticker": "BTC", "zones": [zone],
                "take_profits": [{"tp_type": "percent", "value": 10}]}]})


@pytest.mark.parametrize("override", [
    pytest.param({"deposit": -100}, id="negative-deposit",
                 marks=pytest.mark.xfail(strict=True, reason=(
                     "QA-5: non-positive deposit accepted"))),
    pytest.param({"deposit": 0}, id="zero-deposit",
                 marks=pytest.mark.xfail(strict=True, reason=(
                     "QA-5: non-positive deposit accepted"))),
])
def test_config_nonpositive_deposit_rejected(override):
    cfg = {"name": "x", "deposit": 1000, "max_assets": 1, "assets": [{
        "ticker": "BTC", "zones": [{"price_from": 10, "price_to": 5}],
        "take_profits": [{"tp_type": "percent", "value": 10}]}]}
    cfg.update(override)
    with pytest.raises(ValueError):
        cb.PortfolioFactory.from_config(cfg)


@pytest.mark.xfail(strict=True, reason=(
    "QA-6: more than 5 take profits accepted; IndexError when the 6th is "
    "evaluated (tp_sold_quantity has 5 slots)"))
def test_config_more_than_five_tps_rejected():
    tps = [{"tp_type": "percent", "value": v} for v in range(10, 70, 10)]
    with pytest.raises(ValueError):
        cb.PortfolioFactory.from_config({
            "name": "x", "deposit": 1000, "max_assets": 1, "assets": [{
                "ticker": "BTC", "zones": [{"price_from": 10, "price_to": 5}],
                "take_profits": tps}]})


@pytest.mark.xfail(strict=True, reason=(
    "QA-7: Portfolio.free_cash is only deposit minus asset allocation; "
    "buys/sells never update it, so reported 'Free cash' ignores trades"))
def test_free_cash_reflects_trades():
    p = build([cb.Zone(100.0, 100.0)], [cb.TakeProfit("percent", 10)],
              deposit=1000.0, max_assets=2)
    e = run(p, make_df([(101, 99, 100), (130, 100, 120)]))
    s = e.trade_logger.get_statistics(p)
    expected = 500.0 - s["total_invested"] + s["total_received"]
    assert s["free_cash"] == pytest.approx(expected)
