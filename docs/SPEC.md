# SPEC — Crypto_Invest_backtester

Status: REVERSE-ENGINEERED from code and README on 2026-10-25 (adopt-project). NOT approved by the owner. Numeric success criteria below are proposals, marked as such.

## 1. Idea restated
CLI tool that replays a rule-based "zone accumulation" strategy on daily Binance USDT-pair candles: buy 20% of a zone's allocation at each of 5 price levels, sell 20% of the remaining position at each take-profit (percent / ATH / trailing), stop at breakeven after TP3 and at a structural low after TP4. Output: trade log (console + CSV) and summary stats.

## 2. Users and jobs
Owner (single user, research/education): "Given my buy zones and TP ladder for a coin, what would it have done since 2022-04?"

## 3. Scope
MVP (exists): interactive and `--config` modes, Binance daily klines, multi-asset portfolio with equal allocation per asset, CSV export.
Non-goals: live trading or any order placement, other exchanges, intraday data, fees/slippage modelling in the current MVP (becomes AC5.2, P2, needs owner go), optimisation, UI.

## 4. Features and acceptance criteria
### F1 Config run (P1)
Behaviour: `--config` JSON -> portfolio -> backtest -> console summary + CSV.
- [x] AC1.1 Given config.example.json and network, When `python crypto_backtester.py --config config.json`, Then exit 0 and `results/backtest_<safe name>_<ts>.csv` exists.
- [x] AC1.2 Given a config missing a required field, When run, Then exit 1 with a readable message and no CSV.
### F2 Zone accumulation (P1)
- [x] AC2.1 Given a zone, Then it has 5 equal levels and each level buys at most once with 20% of the zone allocation (tests/test_backtester.py, tests/test_qa_extra.py).
- [x] AC2.2 Given price above all zones, Then no trades (`test_price_above_zone_buys_nothing`).
### F3 Take profit and stops (P1)
- [x] AC3.1 Given TP percent targets, When the daily high reaches the target, Then 20% of the remaining position sells once per TP (`test_percent_take_profit_sells_20_percent_at_target`, `test_take_profit_triggers_only_once`).
- [x] AC3.2 Given 3 TPs hit, When close <= average price, Then the remaining position is sold and quantity is 0 (never negative) (`test_stop_loss_breakeven_after_third_tp_closes_position`).
### F4 Data failure (P1)
- [x] AC4.1 Given unknown ticker or API failure, When run, Then exit 1 and no CSV (`test_main_returns_nonzero_when_data_unavailable`). Caveat: an API error on a later page silently keeps partial history (REVIEW R-10).
- [x] AC4.2 Given an unsafe portfolio name (`../x`), Then the CSV is still written inside `results/` (`test_main_success_writes_csv_in_results`, `test_safe_filename`).
### F5 Trustworthy results (P2, NOT met)
- [ ] AC5.1 Given any run, Then no decision uses data from after its bar (fails: ATH TP and MA200 stop, REVIEW R-01/R-02).
- [ ] AC5.2 Given a run, Then fees/slippage are applied and profit is marked to market (REVIEW R-04/R-06).

## 5. Data
Binance public REST `/api/v3/klines` 1d, no key, no stored data. Terms: public market data endpoint; no redistribution intended. Hold-out: none defined (limitation, see REVIEW).

## 6. Modules (from `modules/`)
| Module | Depth | Why | Requires |
|---|---|---|---|
| none | - | research CLI, no accounts/payments | - |
Modules not chosen: auth no, payments no, db no, notifications no, background-jobs no, legal-compliance no.

## 7. Design direction
No UI; console output with emoji.

## 8. Constraints and risks
| Risk / constraint | Impact | Mitigation |
|---|---|---|
| Lookahead (ATH, MA200 low), optimistic fills, no costs | results unreliable | documented in REVIEW; fix = F5 |
| Binance public API only | no data = exit 1 | AC4.1 |
| Educational, not financial advice | - | README disclaimer |

Details: Fills at level price (optimistic), no fees/slippage, ATH/structural-low use the whole period (lookahead), "Realized profit" counts open position as loss. Details: `docs/REVIEW.md`. Disclaimer: educational, not financial advice.

## 9. Assumptions
Default period 2022-04-01..2025-09-01 (hard-coded); dates use host local time, not UTC (REVIEW R-11); daily bars; long-only, no leverage.

## 10. Open questions
Owner: approve this reverse-engineered spec; choose profit metric; define success criteria (proposal: net of 0.1%/side costs, OOS Sharpe >= 0.5, max DD <= 50%).

## 11. Definition of done
Tests green offline, README commands run literally, REVIEW and QA documents with no unmitigated fails.
