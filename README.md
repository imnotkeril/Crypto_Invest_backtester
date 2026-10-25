# Crypto Portfolio Backtester

A single-file command-line backtester. It replays daily Binance spot prices for one or more assets against a zone-based accumulation plan (buy at fixed price levels) and a sequence of take-profit and stop rules, then prints a summary and writes the trade log to CSV.

> **Research and educational tool. Not financial advice.** Results are gross of fees, use a single in-sample period and contain known look-ahead leaks. Do not use any printed number as evidence of performance until the P0 findings in [docs/REVIEW.md](docs/REVIEW.md) are fixed.

## Quickstart

Requirements: Python 3.11+ (the resolved `pandas` 3.x needs 3.11; pandas 2.x also runs on 3.9+), network access to `api.binance.com`. No API key is needed.

```bash
pip install -r requirements.txt
cp config.example.json config.json
python crypto_backtester.py --config config.json
```

The run loads daily klines from Binance, prints the results and writes a CSV to `results/`. Exit code `0` on success.

## Commands

| Task | Command |
|---|---|
| Install runtime deps | `pip install -r requirements.txt` |
| Install dev deps (tests) | `pip install -r requirements-dev.txt` |
| Run a config-based backtest | `python crypto_backtester.py --config config.json` |
| Interactive mode | `python crypto_backtester.py` (needs a terminal; fails with exit 1 when stdin is not a TTY) |
| Run tests (offline) | `python -m pytest tests` |
| Lint | `ruff check .` |
| Types | `mypy crypto_backtester.py --ignore-missing-imports` |

Environment variables: none is required. The tool reads no `.env` file and no secrets; it only sets `PYTHONIOENCODING=utf-8` for its own process when that variable is unset. Binance public endpoints are used without a key.

## Configuration

`config.example.json` is the reference config. Fields:

| Path | Type | Meaning |
|---|---|---|
| `name` | string | Portfolio name; used in the CSV file name (sanitized). |
| `deposit` | number | Total budget in USD. Must be greater than 0 (not validated, see limitations). |
| `max_assets` | integer | Number of asset slots. Each asset gets `deposit / max_assets`. More `assets` than `max_assets` is an error. |
| `assets[].ticker` | string | Base symbol; `USDT` is appended if missing (`BTC` -> `BTCUSDT`). |
| `assets[].rebalancing` | boolean | Parsed but not used by the engine. |
| `assets[].zones[]` | list | Buy zones. Each zone takes an equal share of the asset allocation. |
| `zones[].price_from` / `price_to` | number | Zone top and bottom. The zone is split into 5 levels from `price_from` down to `price_to`, inclusive. An optional explicit `levels` list is accepted but must contain exactly 5 values. |
| `assets[].take_profits[]` | list | Ordered take-profit rules, at most 5 (see below). |
| `take_profits[].tp_type` | string | `percent`, `ath` or `trailing`. |
| `take_profits[].value` | number | Gain in percent, required for `percent`. |

## Strategy

### Zone accumulation

- A zone has 5 levels. A level buys once, when a bar's low is at or below it.
- Each buy invests 20% of the zone allocation, so all 5 levels together spend the zone allocation.
- The buy is recorded at the level price. The engine does not model a bar that gapped below the level (see limitations).

### Take profits

Each take-profit rule fires at most once, and sells **20% of the quantity still held at that moment** (not 20% of the original position).

1. `percent`: target = average cost x (1 + value / 100). Fires when a bar's high reaches the target; the sale is recorded at the target price.
2. `ath`: target = max(highest high of the whole backtest data set, 4 x average cost). The data set is the full period, so this uses future bars (look-ahead, see limitations).
3. `trailing`: target is infinite, so this rule **never fires**. The name suggests a trailing exit; it is not one.

### Stop loss

- After the 3rd take-profit fires, the stop is armed at the average cost (breakeven). If a bar's close is at or below the stop, the remaining quantity is sold at that close.
- After the 4th take-profit fires, the stop price is replaced by the structural low: the minimum low over bars whose close is below the 200-day moving average, computed on the whole data set (look-ahead). The price is then fixed. It does not trail upward.
- Once armed, a stop stays active. Unfilled levels can still buy afterwards (see limitations).

With the example config, TP4 is `ath` and TP5 is `trailing`, so the stop arms after the ATH sale and the trailing TP never triggers.

## Assumptions

| Area | Assumption in the code |
|---|---|
| Universe | Binance spot `<BASE>USDT` pairs that have daily klines today. Delisted coins are not available (survivorship). |
| Period | Hard-coded `2022-04-01` to `2025-09-01` (`run_backtest` defaults). Not settable from config or CLI. One in-sample run. |
| Bar | Daily (`1d`) Binance klines. Open-to-close path is unknown; the engine assumes the low happens before the high within a bar. |
| Fills | Buys at the level price when `low <= level`. Take-profits at the target price when `high >= target`. Stop-loss at the bar close. No gap or open-price fills. |
| Costs | None. No fees, spread or slippage. All results are gross. |
| Rebalancing | None. The `rebalancing` flag is ignored. |
| Sizing | `deposit / max_assets` per asset, split evenly across zones, 20% per level. |
| Timezone | Dates are parsed and printed in the host's local timezone, not UTC. Binance bars open at 00:00 UTC, so on a UTC+9 host they appear at 09:00. The period boundaries shift by the same offset. |
| Currency | USD, as quoted by USDT pairs. |

## Output

Console: portfolio header, trade count, buys, sells, total invested, total received, "Realized profit", ROI, the last 10 trades and an asset summary.

- **Free cash** = deposit minus asset allocations. Trades do not change it, so it is not a cash balance.
- **Realized profit** = total received - total invested over all trades. An open position is counted as a loss (its cost is in "invested", its value is not counted). It is not a closed-trade PnL.
- **ROI** = realized profit / total invested.

CSV: `results/backtest_<name>_<YYYYmmdd_HHMMSS>.csv` with columns `date,asset,action,price,amount_usd,quantity,level`. `level` is the zone level (1-5) for buys, the take-profit index (1-5) for sells, and `0` for a stop-loss sale. The file is written even when there are no trades (header only).

## Exit codes

`0` success, `1` error (bad config, no data for a ticker, Binance unreachable, interactive input unavailable), `130` interrupted.

## Data source

- Binance public REST API `https://api.binance.com/api/v3/klines`, interval `1d`, 1000 bars per request.
- No fallback provider. Unknown ticker or network failure gives no data and exit code `1`.
- A non-200 response in the middle of pagination stops the download and returns the bars already received, with no error (see limitations).

## Supported assets

Any Binance spot pair `<BASE>USDT` with daily klines is accepted. The code contains a hard-coded list used for the interactive `list` command and as a fallback; it includes `MATIC`, which was not checked against Binance for this release. Use a ticker that returns data; otherwise the run exits with code `1`.

## Known limitations

The engine currently has known integrity defects. Read these before using any result:

- Look-ahead: the ATH target and the structural-low stop use the whole data set, including future bars ([REVIEW R-01, R-02](docs/REVIEW.md); QA-1).
- Unobtainable fills: buys fill at the level even when the bar never traded there or gapped below it ([REVIEW R-03](docs/REVIEW.md); QA-2).
- No costs, no equity curve, no drawdown, no hold-out, no parameter search ([REVIEW R-06, #4-#6](docs/REVIEW.md)).
- "Realized profit" and ROI mishandle open positions ([REVIEW R-04](docs/REVIEW.md)).
- The `trailing` take-profit never fires and the trailing stop is static ([REVIEW R-05](docs/REVIEW.md)).
- Input validation missing: zone prices, deposit, explicit `levels` length (must be 5), and more than 5 take-profits (IndexError) are not checked ([QA.md QA-3 to QA-6](docs/QA.md)).
- Stop stays armed after firing; new buys can be stopped on the same close ([REVIEW R-09](docs/REVIEW.md)).
- Partial history on pagination errors is silent ([REVIEW R-10](docs/REVIEW.md)).
- Timestamps use local time ([REVIEW R-11](docs/REVIEW.md)).
- Full list and severities: [docs/REVIEW.md](docs/REVIEW.md) and [docs/QA.md](docs/QA.md).

## Tests

```bash
pip install -r requirements-dev.txt
python -m pytest tests
```

Current result: 198 passed, 10 xfailed (strict). The xfail markers pin the open defects above; when a defect is fixed its test XPASSes and the marker must be removed. Tests use synthetic data and fake sessions; they make no network calls.

## Project files

```
crypto_backtester.py   engine, Binance adapter, config loader, CLI
config.example.json    reference config
tests/                 offline pytest suite
results/               generated CSV logs (git-ignored)
docs/                  SPEC, ARCHITECTURE, REVIEW, QA, STATE, plan, research log
```

## License

MIT, see [LICENSE](LICENSE). Educational and research use only. Not financial advice; trading can lose all capital.
