# Crypto Portfolio Backtester

Command-line tool that replays daily Binance prices against a simple plan: **buy in price zones, sell in steps (take-profits), stop out at breakeven**. It prints a summary and saves every trade to a CSV file.

> Educational tool, not financial advice. Results are gross of fees and contain known look-ahead leaks (see [Limitations](#limitations)), so do not treat the numbers as proof of performance.

## What it does

- You describe an asset, 1-2 buy zones and a take-profit ladder in a JSON file.
- Each zone is split into 5 price levels. The first time the price touches a level, 20% of the zone budget is invested.
- Take-profits (`percent` or `ath`) each sell 20% of what is still held. After the 3rd one, a breakeven stop closes the rest.
- Price data comes from the public Binance API (daily candles, no API key).

## Install

Python 3.11+ and internet access to `api.binance.com`.

```bash
pip install -r requirements.txt
```

## Run

```bash
cp config.example.json config.json
python crypto_backtester.py --config config.json
```

Without `--config` the tool asks questions in the terminal (portfolio name, deposit, assets, zones).

### Config

```json
{
  "name": "demo_portfolio",
  "deposit": 1000,
  "max_assets": 2,
  "assets": [
    {
      "ticker": "BTC",
      "zones": [
        { "price_from": 30000, "price_to": 20000 },
        { "price_from": 20000, "price_to": 15000 }
      ],
      "take_profits": [
        { "tp_type": "percent", "value": 100 },
        { "tp_type": "percent", "value": 200 },
        { "tp_type": "percent", "value": 300 },
        { "tp_type": "ath" },
        { "tp_type": "trailing" }
      ]
    }
  ]
}
```

- `deposit` is split equally between `max_assets` slots, then equally between the asset's zones.
- `ticker` is a Binance spot symbol against USDT (`BTC` means `BTCUSDT`).
- `tp_type`: `percent` (gain over average cost, needs `value`) or `ath`. `trailing` is accepted but never triggers.
- Maximum 5 take-profits, and the backtest period is fixed to 2022-04-01 .. 2025-09-01.

## Example output

Real run of `config.example.json` (BTC, 1,249 daily candles):

```
📊 BACKTEST RESULTS
💼 Portfolio: demo_portfolio
💰 Initial deposit: $1,000.00
📈 Total trades: 13
🟢 Buys: 9
🔴 Sells: 4
💵 Total invested: $450.00
💰 Total received: $897.99
📊 Realized profit: $447.99
🎯 ROI: 99.55%

      date asset action        price amount_usd quantity  level
2022-06-18   BTC    buy  $20000.0000     $50.00 0.002500      5
2023-12-04   BTC   sell  $42238.0471    $180.00 0.004262      1
2025-08-14   BTC   sell $124474.0000    $271.59 0.002182      4

💾 Full log saved: results/backtest_demo_portfolio_<date>_<time>.csv
```

Trades from the saved CSV (`date, asset, action, price, amount_usd, quantity, level`):

![Trades of the example run](docs/img/example_trades.png)

Exit code is `0` on success and `1` on any error (bad config, unknown ticker, Binance unreachable).

## Tests

```bash
pip install -r requirements-dev.txt
python -m pytest tests
```

Offline, no network: 198 passed, 10 xfailed (the xfails mark known defects listed below).

## Limitations

- **Look-ahead:** the `ath` target and the stop after the 4th take-profit use the whole price history, including the future. The 99.55% ROI above is inflated by this.
- Buys are filled at the level price even if the price gapped below it. No fees or slippage.
- "Realized profit" counts a still-open position as a loss; "Free cash" is deposit minus allocations and never changes.
- Dates are in your local timezone, not UTC.
- Invalid input such as a zone price of 0 or more than 5 take-profits is not validated and can crash the run.

Details: [docs/REVIEW.md](docs/REVIEW.md), [docs/QA.md](docs/QA.md).

## Files

```
crypto_backtester.py   the whole tool
config.example.json    example config
tests/                 offline tests
results/               generated CSV files (git-ignored)
docs/                  review, QA, spec and other notes
```
