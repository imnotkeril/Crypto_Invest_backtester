# Review - chore/audit - 365ffa7..590e95d - 2026-10-25

Scope: `crypto_backtester.py` (engine, data adapter, CLI) and `tests/test_backtester.py` at HEAD `590e95d` (branch `chore/audit`, base `main` = `365ffa7`).
Reviewer: `reviewer` (correctness + finance integrity checklist). Security and design reviewers: not part of this run (design: no UI; security: not dispatched by the orchestrator in this step - the tool places no orders and uses no keys, but per `process/review.md` a trading-adjacent project should still get a `security-reviewer` pass before release).
Probes: offline only (synthetic DataFrames, monkeypatched `requests.Session.get`), script kept outside the repo in the session scratchpad.

## Summary

| Reviewer | P0 | P1 | P2 |
|---|---|---|---|
| reviewer | 2 | 4 | 7 |

Verdict: the engine runs and its 20 unit tests pass, but **any backtest result it prints right now is not trustworthy as research evidence**. Two look-ahead leaks (ATH take-profit, structural-low stop) and buy fills at prices the bar never traded at make results optimistic. There are also no costs, no equity curve and no out-of-sample discipline, and the "Realized profit" / ROI metric is mislabelled. All of these need a fix or a stated limitation before a result is shown to anyone.

## Backtest-integrity checklist (finance `_family.md`, 10 rows)

| # | Check | Result | Evidence |
|---|---|---|---|
| 1 | No look-ahead | **FAIL** | (a) `structural_high = df['high'].max()` over the WHOLE period (`crypto_backtester.py:441`, `:554`) feeds the ATH TP target (`:691`). Probe A: same first 6 bars, ATH TP with avg 100. Full data (7 bars, future max 950) gives a sell on day 7 at **950, the exact future top**. Truncated at bar 6 gives a sell on day 3 at 510. The decisions on the common prefix differ, so this is look-ahead. (b) `get_structural_low_ma200` (`:444-450`) takes the min low over all bars, past AND future, where close < MA200. It is called with the full `df` at `:655`. Probe B: the first 250 bars alone give 90; the full df (with a crash on bar 251) gives 10. The trailing stop price is set from future data. (c) `get_monthly_low` (`:453-459`) also reads future rows (`df['date'] >= month_start`), but it is dead code (no callers). |
| 2 | Label leakage / purge | n.a. | No ML or labels; rule-based engine. |
| 3 | Costs and frictions | **FAIL** | No fee, spread or slippage anywhere (grep `fee|commission|slippage` gives 0 hits). Buys fill at the level price when `low <= level` (`:583-590`), even when the whole bar is below the level. Probe C: bar H/L = 16/14, zone 100-60, and all 5 levels are "bought" at 100/90/80/70/60, prices the bar never traded at. A gap-down open below the level also fills at the level, not at the open. SL decides on the close and fills at the same close (`:659-664`), which is the "decide and fill at the same close" trap. A cost 0x/1x/2x sensitivity table is impossible because there is no cost parameter. |
| 4 | Multiple testing / DSR | **FAIL (limitation)** | No trial count is logged and there is no Sharpe/DSR. Zones and TPs are hand-picked by the user, usually after seeing the chart, which is implicit selection bias. |
| 5 | OOS / hold-out | **FAIL (limitation)** | One in-sample run. The period is hard-coded (`run_backtest()` defaults `2022-04-01..2025-09-01`, `:528`, called without args at `:1010`) and the config cannot set it. No hold-out and no walk-forward. |
| 6 | Robustness (plateau, permutation) | **FAIL (limitation)** | No parameter sweep, no regime split, no permutation test. A shuffle test is not meaningful until #1/#3 are fixed. |
| 7 | Sanity / leak hunt | **DONE - leaks found** | Leak hunt by truncation (probes A, B) found 2 leaks (row 1). Same-bar ordering (probe D): on one bar (H 115 / L 95 / C 105) the engine buys 5 levels at 100, then sells TP1 at 110 on the same bar. It assumes low-before-high inside the bar, and that is not knowable from daily OHLC. |
| 8 | Data (survivorship, PIT, tz, quality) | **FAIL (limitation)** | Survivorship: only pairs listed on Binance today can be fetched, so delisted coins (e.g. LUNA, FTT history) are missing and results are an optimistic upper bound. Timezone: `datetime.strptime(...).timestamp()` / `fromtimestamp` use the machine's local tz (`:304-309`, `:357`). Probe I: on this host the start is shifted by -9 h vs UTC midnight. Binance 1d bars open at 00:00 UTC. No quality gates (gaps, duplicates, OHLC consistency). Probe J: a non-200 on page 2 (`:329-331`) `break`s and silently returns the 1000 rows of page 1, so a backtest can run on truncated history with no error. |
| 9 | Implementation / golden values | **PARTIAL** | 20 offline tests cover zone levels, allocation, single buys, TP1, breakeven SL and filename safety (pass). Missing: golden tests for ATH TP in the engine loop, the trailing stop, re-entry after a stop, multi-asset, and the metric definitions. No second implementation to cross-check against. |
| 10 | Reporting | **FAIL** | Output is trade count, sums and "Realized profit" only. No equity curve, drawdown, exposure, turnover, CI, cost assumption, period or disclaimer in the output (README also lacks the "not investment advice" line). Probe H: buy 1000 USD at 100, no sells, close 290, and the report says **Realized profit -1000, ROI -100 %**, while the open position is worth 2900. |

## Findings (ranked)

| ID | Sev | Where | Problem. Fix / limitation |
|---|---|---|---|
| R-01 | P0 | `crypto_backtester.py:554`, `:441`, `:691` | ATH TP target uses the max high of the whole backtest period (future), so it sells at the exact future top (probe A). Fix: use the running max of `high` up to the previous bar (`df['high'].cummax().shift(1)` evaluated at bar t), or ATH from data before `start_date`. |
| R-02 | P0 | `crypto_backtester.py:444-450`, `:655` | Trailing-stop "structural low" is computed from the full df, including future lows (probe B). Fix: pass `df.iloc[:idx+1]` (or a precomputed expanding series) so only bars <= t are used. Add a truncation test: trades on bars <= k must be identical for `df` and `df[:k+1]`. |
| R-03 | P1 | `crypto_backtester.py:583-590` | Buy fills at the level price even when the bar never traded there (`high < level`) or gapped below it (probe C). Fix: fill price = `min(level, open)` (a limit buy fills at the open on a gap down); never above `high`. |
| R-04 | P1 | `crypto_backtester.py:503-506`, `:1027-1031` | "Realized profit" = all sells - all buys, so an open position counts as a full loss and the ROI is wrong in sign and size (probe H). This is already flagged as an open owner decision in `docs/plan.md`. Fix: report realized PnL on the closed quantity (proceeds - avg cost x qty sold), plus unrealized MTM at the last close and total equity. |
| R-05 | P1 | `crypto_backtester.py:692-694`, `:198`, `:653` | README (`:8`, `:84`, `:89`) claims a trailing TP/trailing stop. In the code the `trailing` TP returns `inf` (never fires), `trailing_stop_active` is set but never read, and the "trailing" stop is a static price, not trailing. Fix: implement it, or rename to "structural-low stop" and drop the `trailing` TP type from README/config. |
| R-06 | P1 | engine overall (`:574-678`) | No fees/slippage, so results are gross. Fix: add `fee_bps` and `slippage_bps` config (default e.g. 10 bps per side for Binance spot taker, to be verified), apply them to every fill, and print results at 1x/2x. Until then state "gross of costs" in the output. |
| R-07 | P2 | `crypto_backtester.py:196`, `:203`, `:619` | `tp_sold_quantity` and the per-zone arrays are fixed at length 5. More than 5 TPs, or a zone with explicit `levels` longer than 5, crashes with `IndexError` (probe E). Fix: size from config, or validate in `PortfolioFactory.from_config` with a clear error. |
| R-08 | P2 | `crypto_backtester.py:243`, `:631` | Each TP sells 20 % of the *remaining* quantity (probe G: 0.20, 0.16, 0.128 of the original), while README `:82` implies fixed tranches. Fix: document it, or sell 20 % of the peak quantity. |
| R-09 | P2 | `crypto_backtester.py:659-678` | After a stop-out the stop stays active and unfilled levels keep buying, so a new buy can be stopped on the same or next close (probe F: buy at 90, then stop-sell at 95 on the same bar). Untested, and probably not intended. Fix: decide the rule (disable buys after a stop, or reset the stop) and test it. |
| R-10 | P2 | `crypto_backtester.py:329-331` | A non-200 response mid-pagination returns partial history silently (probe J). Fix: raise `DataUnavailableError` on a non-200 page, and check that the last bar date is >= end_date - 1 day. |
| R-11 | P2 | `crypto_backtester.py:304-309`, `:357` | Local-tz timestamp conversion shifts the period and the bar dates by the host UTC offset (probe I). Fix: `datetime.strptime(...).replace(tzinfo=timezone.utc)` and `datetime.fromtimestamp(..., tz=timezone.utc)`. |
| R-12 | P2 | `crypto_backtester.py:528`, `:1010` | The backtest period is hard-coded and cannot be set from config or CLI, and it is not printed with the results. Fix: add `start_date`/`end_date` to the config and echo them in the report. |
| R-13 | P2 | `crypto_backtester.py:45`, `:139`, `:453-459`, `:68-84` | Dead or misleading pieces. `rebalancing` is parsed and prompted but never used. `get_monthly_low` is dead and reads the future. `free_cash` = deposit - allocations, and sale proceeds never return to it, so the printed "Free cash" is not cash. Fix: remove them or implement them, and rename the stat. |

Pointers for other reviewers (not full findings): `ensure_utf8_output` uses `except Exception: pass` with a reason comment (`:108-110`), which is acceptable. The broad `except Exception` in `get_historical_data` (`:371`) hides the error cause behind "no data" (security/ops: log the type, not the payload). Test nit: `tests/test_backtester.py:186` has an invalid escape `"a/b\c:d"` (DeprecationWarning); use a raw string.

## Stated limitations (if the owner chooses not to fix)
Put these in README and the run output: gross of fees/slippage; daily bars with a low-before-high intrabar assumption; single in-sample period, no hold-out, user-picked parameters (trial count unknown); Binance-listed survivors only; results are not evidence of future performance. Disclaimer line from `_family.md` to be added. R-01/R-02 (look-ahead) and R-03 (unobtainable fills) cannot be accepted as limitations; they must be fixed before any number is quoted.

## Commands run (PYTHONIOENCODING=utf-8)

```
$ .venv/Scripts/python.exe -m pytest tests -q
  tests\test_backtester.py:186: DeprecationWarning: invalid escape sequence '\c'
20 passed, 1 warning in 1.00s

$ .venv/Scripts/python.exe -m ruff check .
All checks passed!

$ .venv/Scripts/python.exe -m mypy crypto_backtester.py --ignore-missing-imports
crypto_backtester.py:466: note: By default the bodies of untyped functions are not checked, consider using --check-untyped-defs  [annotation-unchecked]
Success: no issues found in 1 source file
```
mypy is green only because most functions are unannotated (bodies unchecked). `--check-untyped-defs` was not part of the project check.

Probe output (offline integrity probes):
```
== A: ATH TP lookahead (full vs truncated) ==
full : [... 5 buys @100 ..., ('01-07', 'sell', 950, 4)]
trunc: [... 5 buys @100 ..., ('01-03', 'sell', 510, 4)]
== B: structural_low lookahead ==
low on first 250 bars: 90  on full: 10
== C: fill outside bar range ==
buys @ 100, 90, 80, 70, 60  bar high=16
== D: same-bar buy then sell ==
5 buys @100 on 01-01, ('01-01', 'sell', 110.0, 1)
== E: >5 TPs / 6 levels ==
6 TPs IndexError list index out of range
6 levels IndexError list index out of range
== F: re-entry after stop ==
... TP1-3 on 01-02, ('01-03', 'buy', 90.0, 2), ('01-03', 'sell', 95, 0)
== G: TP sizes are 20% of remaining, not of original ==
[0.2, 0.16, 0.128]
== H: realized_profit with open position ==
-1000.0 while position MTM = 2900.0
== I: timezone of date parsing ==
diff hours -9.0
== J: partial data on second-page failure ==
rows returned 1000 no error raised
```

## Trap-worthy (for `known-traps.md`)
- 2026-10-25, finance: "ATH" / "structural high/low" helpers called with the full backtest DataFrame leak the future into targets and stops. Symptom: take-profit sells at the exact period top. Fix: expanding/shifted stats or a `df.iloc[:t+1]` slice; detect with a truncation test (trades on bars <= k must be equal for df and df[:k+1]).
- 2026-10-25, finance: limit-buy at level when `low <= level` fills even when the entire bar is below the level (data starting below the zone, gap downs). Fill must be `min(level, open)`.
