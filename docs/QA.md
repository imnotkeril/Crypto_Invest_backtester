# QA report — Crypto_Invest_backtester

Date: 2026-10-25 · Build: 590e95d (branch chore/audit; working tree has uncommitted `tests/test_qa_extra.py`) · Env: CLI, offline tests (no network), Python venv `.venv` · Author: qa-tester
Verdict: **RED** — suite is green (0 failed, 0 skipped) but 7 open defects are pinned as `xfail(strict)`, among them a tier-A look-ahead that affects the headline result (QA-1). Not GREEN while tier A/B defects are open.

## 1. Risk map
| Area / feature | Tier | Why | Tests written | Result |
|---|---|---|---|---|
| Buy fills, 20% sizing, once-per-level (`_check_buy_conditions`, `Position.buy_at_level`) | A | sizes money | existing 4 + 150 seeded property runs + golden (hand-computed 5-level buy) + 2-zone allocation golden | pass; gap-fill optimism QA-2 (xfail) |
| TP / PnL accounting (`sell_tp_percentage`, `get_statistics`) | A | PnL | property (invested = sum buys, qty >= 0, sold <= bought, amount = price*qty, derived cash >= 0, stats agree with log), golden TP revenue 400.00 / realized -600.00 | pass; ATH look-ahead QA-1, free_cash QA-7 (xfail) |
| Stop-loss (breakeven after TP3; "trailing" after TP4 is a static level) | A | closes position | existing 1 + not-active-before-TP3, fills-at-close qty = 0.8^3, TP4 arms static stop, property "stop-out flattens" | pass |
| CSV write / safe_filename / results dir | A (data write) | file path from user input | existing 3 + header-only CSV, round-trip vs trade log, no CSV on failure (bad data, 2nd asset missing) | pass |
| Config parsing (`PortfolioFactory`, `load_config`, `main` exit codes) | B | user input | 9 bad-config cases + missing file + zero assets + non-tty -> exit 1; explicit levels honoured | pass; missing validation QA-3..6 (xfail) |
| Binance adapter + DataProvider cache | B | external data | offline fake session: pagination 1000+250, sort/unique, HTTP error, exception, bad date, cache hit | pass |
| Interactive `UserInterface` | C | prompts only | not tested (needs stdin + live ticker check) | not covered |

Quant bar (finance integrity checklist): row 1 look-ahead FAIL (QA-1); row 3 costs: engine has no fee/slippage model at all (limitation, see section 7); row 4/5/6 trials, DSR, hold-out, permutation: not applicable, the tool is a rule simulator with no parameter search; row 9 golden values PASS; row 10 reporting: gross of costs.

## 2. Commands run
| Command | Result | Counts |
|---|---|---|
| `.venv/Scripts/python.exe -m pytest tests -q -rxXfEs` | pass | **198 passed, 0 failed, 0 skipped, 10 xfailed (strict), 1 warning** (20 pre-existing + 178 new) |
| same, clean checkout (`git archive HEAD` into scratchpad + `test_qa_extra.py`) | pass | 198 passed, 10 xfailed, 0 failed, 0 skipped |
| `ruff check .` | pass | All checks passed! |
| `mypy crypto_backtester.py --ignore-missing-imports` | pass | Success: no issues found in 1 source file (1 note: untyped body line 466 unchecked) |
| Mutation check (in a scratch copy, source of repo untouched) | tests detect bugs | buy size 0.2->0.25: 144 failed; remove once-per-level guard: 138 failed; disable stop-loss: 2 failed |
| Reproduction: `python crypto_backtester.py --config config.example.json` from clean checkout, network reachable | exit 0 | 1249 days BTCUSDT, 13 trades (9 buy / 4 sell), invested $450.00, received $897.99, ROI 99.55% |

Warning: `tests/test_backtester.py:186` `"a/b\c:d"` invalid escape sequence (DeprecationWarning; will become SyntaxWarning). Not fixed: that file is outside this task's edit scope. Trivial fix: raw string.

hypothesis is not installed (and no installs were made); the property tests use 150 seeded `random.Random` paths x varied zones, TP sets and deposits, deterministic and offline.

Reproduction: committed reference (audit 2026-10-24) is 13 trades / 9 buy / 4 sell / ROI 99.55%; today's clean-checkout run gives the identical 13/9/4 and 99.55%, diff = 0. Binance data can drift, so this is a same-day-ish match, not a guarantee. Note the 4th sell (ATH TP) price 124474.00 is the maximum high of the whole sample, which is the QA-1 look-ahead showing up in the headline.

## 3. Acceptance criteria
AC ids follow `docs/SPEC.md` (reverse-engineered, written after this QA run; mapping below).
| AC | How verified | Result |
|---|---|---|
| AC2.1 Zone = 5 equal levels, buy 20% of zone allocation once per level | `test_zone_levels_five_equal_steps`, `test_buys_each_touched_level_once_at_20_percent`, property test | pass |
| AC3.1 Percent / ATH TP, each fires once (trailing TP never fires, see REVIEW R-05) | existing TP tests, golden TP, `test_golden_ath_tp_floor_and_trailing_inf` | pass |
| AC3.2 Breakeven stop after TP3 closes position (stop after TP4 is static, not trailing, REVIEW R-05) | stop-loss tests | pass (breakeven); trailing = limitation |
| AC4.1 Missing/empty data -> exit 1, no CSV | `test_main_returns_nonzero_when_data_unavailable`, 2nd-asset-missing test | pass |
| AC1.2 Bad config -> exit 1 with message | 9 parametrized cases + missing file | pass |
| AC4.2 CSV name sanitised, written in `results/` | `test_main_success_writes_csv_in_results`, `test_safe_filename` | pass |
| AC1.1 `--config` run reproduces 13 trades | clean-checkout live run | pass |
| No network in tests | all Binance access monkeypatched / fake session | pass |

## 4. Browser pass
Not applicable: CLI, no UI.

## 5. Non-functional basics
Error/empty states covered (empty frame, HTTP error, exception, bad date, no trades -> header-only CSV). Data safety: tests run in `tmp_path` with `monkeypatch.chdir`; the repo `results/` folder was not touched by tests (the live reproduction ran in the scratch checkout). No `.env` read, no keys needed. Timezone: `datetime.fromtimestamp` uses the machine's local zone (trade dates in the live run show 09:00), so dates depend on the host TZ (family rule says UTC) — see section 7. Performance: full suite about 3 s.

## 6. Bugs
All are open; tier-A/B code is not changed by QA (`crypto_backtester.py` untouched). Each is pinned with `xfail(strict=True)`: when fixed the test XPASSes, strict mode turns it red, and the marker must then be removed.
| # | Severity | Repro | Status | Regression test |
|---|---|---|---|---|
| QA-1 | High (tier A, look-ahead) | `get_structural_high(df)` / `get_structural_low_ma200(df)` use the whole dataframe, so the ATH take-profit target and the TP4 trailing-stop level depend on future bars. Two series identical up to day 2 give different trades on day 2. The headline run's 4th sell equals the sample max high. | open | `test_no_lookahead_ath_target_independent_of_future` |
| QA-2 | Medium (tier A) | Buy fills at the level price even if the bar opened below it (gap down): open 50, level 100 -> fill at 100. Optimistic. Same bar also assumes buy happens before TP hit (intrabar order). | open | `test_gap_down_buy_not_filled_above_open` |
| QA-3 | High (tier A/B) | Zone prices not validated: `price_to <= 0` yields a level <= 0 (negative buy quantity, or ZeroDivisionError mid-run); `price_from < price_to` accepted. | open | `test_config_invalid_zone_rejected_at_load[negative-price / zero-price / inverted-zone]` |
| QA-4 | Medium (B) | Explicit `levels` need not have 5 entries; 6 -> IndexError mid-run, fewer -> allocation silently under-used. | open | `...[six-levels]` |
| QA-5 | Medium (B) | `deposit` <= 0 accepted (`max_assets` 0 only fails by ZeroDivisionError with a cryptic message). | open | `test_config_nonpositive_deposit_rejected[...]` |
| QA-6 | Low (B) | More than 5 take profits accepted; IndexError when the 6th is evaluated. | open | `test_config_more_than_five_tps_rejected` |
| QA-7 | Medium (A, reporting) | `Portfolio.free_cash` = deposit - asset allocation; trades never update it. The live run prints "Free cash $500.00" with $450 invested and $898 received. No cash ledger, so "equity = cash + positions" cannot be asserted from engine state; the property test derives cash from the trade log instead. | open | `test_free_cash_reflects_trades` |
Other observations (no test): after a stop-out the `stop_loss_active` flag stays on, so a later fresh buy of an untouched level can be stopped immediately at close; duplicate tickers in one config share one `Position` (second overwrites the first).

## 7. Not tested / residual risk
- No hold-out: the project has none (not applicable, limitation). It is a rule simulator with no parameter search, so trials count, deflated Sharpe and permutation tests do not apply; any quoted ROI is in-sample over 2022-04 to 2025-09 for one asset.
- No fees, spread or slippage anywhere (integrity row 3): results are gross; a 2x cost sensitivity cannot be run. Sharpe/drawdown are not computed.
- Survivorship and point-in-time not applicable to a user-chosen ticker; Binance free endpoint terms not reviewed.
- Timestamps use host local time rather than UTC.
- Live Binance behaviour beyond one reproduction run (rate limits, pagination at real scale) and the interactive prompt flow are not covered. Equity curve / drawdown not produced by the tool.
- The reproduction matches today but the data source can restate or drift.
