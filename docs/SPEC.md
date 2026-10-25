# SPEC — Crypto_Invest_backtester

Status: REVERSE-ENGINEERED from code and README on 2026-10-25 (adopt-project). NOT approved by the owner. Numeric success criteria below are proposals, marked as such.

## 1. Idea restated
CLI tool that replays a rule-based "zone accumulation" strategy on daily Binance USDT-pair candles: buy 20% of a zone's allocation at each of 5 price levels, sell 20% of the remaining position at each take-profit (percent / ATH / trailing), stop at breakeven after TP3 and at a structural low after TP4. Output: trade log (console + CSV) and summary stats.

## 2. Users and jobs
Owner (single user, research/education): "Given my buy zones and TP ladder for a coin, what would it have done since 2022-04?"

## 3. Scope
MVP (exists): interactive and `--config` modes, Binance daily klines, multi-asset portfolio with equal allocation per asset, CSV export.
Non-goals: live trading or any order placement, other exchanges, intraday data, fees/slippage modelling, optimisation, UI.

## 4. Features and acceptance criteria
### F1 Config run (P1)
- Given `config.example.json` and network, `python crypto_backtester.py --config config.json` exits 0 and writes `results/backtest_<safe name>_<ts>.csv`.
- Given missing config field, exit 1 with a readable message.
### F2 Zone accumulation (P1)
- Each zone has 5 equal levels; each level buys once, amount = 20% of zone allocation, price = level price when daily low <= level. (tests/test_backtester.py)
### F3 Take profit and stops (P1)
- TP1..n sell 20% of remaining once each; stop-loss after TP3 at average price; closes the position fully. (tests)
### F4 Data failure (P1)
- Unknown ticker or API failure: exit 1, no CSV. (tests, live run)

## 5. Data
Binance public REST `/api/v3/klines` 1d, no key, no stored data. Terms: public market data endpoint; no redistribution intended. Hold-out: none defined (limitation, see REVIEW).

## 6. Modules
None.

## 7. Design direction
No UI; console output with emoji.

## 8. Constraints and risks
Fills at level price (optimistic), no fees/slippage, ATH/structural-low use the whole period (lookahead), "Realized profit" counts open position as loss. Details: `docs/REVIEW.md`. Disclaimer: educational, not financial advice.

## 9. Assumptions
Default period 2022-04-01..2025-09-01 (hard-coded); daily bars; long-only, no leverage.

## 10. Open questions
Owner: approve this reverse-engineered spec; choose profit metric; define success criteria (proposal: net of 0.1%/side costs, OOS Sharpe >= 0.5, max DD <= 50%).

## 11. Definition of done
Tests green offline, README commands run literally, REVIEW and QA documents with no unmitigated fails.
