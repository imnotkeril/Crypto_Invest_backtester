# Handoff
status: active
date: 2026-11-02
from-chat-tokens: ~300k

## Goal
Crypto_Invest_backtester (single-file CLI, Binance daily klines, zone buys + TP ladder + breakeven stop): bring to done per coding-brain, router finance/quant. Owner allowed only local commits, no push/PR/deploy.

## State
- Done: tests, exit codes, safe CSV name, SL qty fix, dead code removed, LICENSE, README (simple, with docs/img/example_trades.png), SPEC/ARCH/plan/REVIEW/QA/research/checks docs, doc-check spec/arch/plan green.
- Evidence: `pytest tests` 198 passed, 10 xfailed (strict, pin QA-1..7), 0 failed/skipped; ruff and mypy clean; example run exit 0, 13 trades, ROI 99.55%.
- Running: nothing.
- Branch/commit: chore/audit @ d5d9e68 (+ this note), tree clean. 17 local commits NOT pushed (origin/main = 365ffa7). No PR.
- .venv recreated with --system-site-packages (PyPI TLS fails: self-signed cert in chain; not bypassed).

## Decisions
- Look-ahead P0 NOT fixed: out of agreed scope, it changes every result number. Needs owner go (plan T12a-g).
- MIT licence, router finance/quant, ADR-2 (pip not uv) chosen by agent; owner to confirm.

## Next
1. Fix look-ahead R-01/R-02 (T12a, T12b), TDD: in `crypto_backtester.py` `_process_asset` computes `structural_high = get_structural_high(df)` (max high of WHOLE df) and `_check_sell_conditions` calls `get_structural_low_ma200(df)` on the WHOLE df. Proposal: pass `df.iloc[:idx+1]` (bars up to the current one) to both; ATH = running max of high over bars before t (`high.cummax().shift(1)`). Flip strict xfail `test_no_lookahead_ath_target_independent_of_future` and add truncation test: trades on bars <= k identical for df and df[:k+1].
2. Then T12c buy fill `min(level, open)` (R-03), then metric R-04 once owner picks it; re-run example, update README numbers (ROI will drop, 4th sell no longer 124474).
3. Remove xfail markers as defects close; tick plan.md, STATE line, commit per fix.

## Open questions
- Go for T12 (changes results)? Which profit metric: mark-to-market or closed-trades only?
- Confirm MIT + holder imnotkeril, router finance/quant, ADR-2 (pip vs uv), approve reverse-engineered SPEC; push/PR of chore/audit?

## Traps
- Windows: use `.venv/Scripts/python.exe`, set `PYTHONIOENCODING=utf-8`; Cyrillic path breaks `uv run`.
- Strict xfail: a fixed bug makes its test XPASS = failure until the marker is removed.
- Tests must not touch the network; Binance only in manual runs. Never place orders.
- Never bypass TLS for pip; lock file and pip-audit blocked until owner fixes proxy cert.

## Verify
- `.venv/Scripts/python.exe -m pytest tests -q` (198 passed, 10 xfailed)
- `python -m ruff check . && python -m mypy crypto_backtester.py --ignore-missing-imports`
- `git status -s && git log --oneline origin/main..HEAD | wc -l`
