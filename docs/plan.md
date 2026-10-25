# Plan — Crypto_Invest_backtester

Source: `docs/ARCHITECTURE.md` (reverse-engineered) + `docs/AUDIT_2026-10-24.md`. Ticked as done: checkbox here + line in `docs/STATE.md` + local commit.
Legend: `[ ]` open · `[x]` done · `[!]` blocked. Check = one command, exit 0 = done.

## Phase 0 — Foundation
- [x] T01 Installable deps
  layer: infra · tier: C · owner: devops · model: haiku · owns: requirements*.txt · depends: -
  uses: stack:python
  check: `python -m pip install --dry-run -r requirements.txt` (parses; PyPI blocked by SSL)
  done: requirements.txt has only valid requirement lines. Commit d2282a9, 57beffa.
- [x] T02 Recreate .venv
  layer: infra · tier: C · owner: devops · model: haiku · owns: .venv (gitignored) · depends: -
  check: `.venv/Scripts/python.exe -c "import pandas,requests,pytest"`
  done: venv works (system-site-packages because PyPI TLS fails). Rebuild, not data deletion.

## Phase 1 — Correctness
- [x] T03 Fail non-zero on empty data / network failure (AC F4)
  layer: backend · tier: A · owner: backend-dev · model: sonnet · owns: crypto_backtester.py, tests/** · depends: T02
  uses: rule:python
  check: `.venv/Scripts/python.exe -m pytest tests -q`
  done: exit 1, no CSV. Commit 717f67d.
- [x] T04 Sanitize CSV filename
  tier: A · owns: crypto_backtester.py · check: `pytest tests -q -k safe_filename or evil`
  done: no path traversal. Commit 717f67d.
- [x] T05 Stop-loss leaves negative remaining quantity (bug found in tests)
  tier: A · check: `pytest tests -q -k stop_loss` · Commit 717f67d.
- [x] T06 Remove dead CoinGecko/demo code
  tier: B · check: `ruff check . && grep -c CoinGecko crypto_backtester.py` (0) · Commit 717f67d.

## Phase 2 — Tests
- [x] T07 Core-logic tests (zones, buys, TP, SL, exit codes)
  tier: A · owner: backend-dev · check: `.venv/Scripts/python.exe -m pytest tests -q` -> 20 passed · Commit 717f67d.

## Phase 3 — Docs and framework adoption
- [x] T08 LICENSE, README (Python 3.9+, tests, exit codes, data sources) — d3bd8e3, 80fbf38, 54399e4
- [x] T09 adopt-project: CLAUDE.md, STATE, plan, SPEC/ARCHITECTURE/DECISIONS (reverse-engineered), apply-router finance/quant
- [ ] T10 Review (docs/REVIEW.md) — reviewer
- [ ] T11 QA (docs/QA.md) — qa-tester
- [ ] T12 Docs pass (README verification, assumptions table, research log) — tech-writer
- [ ] T13 Release-prep verdict (docs/REPORT?) — see STATE

## Backlog (not doing; needs owner or new features)
- [ ] Profit metric: "Realized profit" = sells - all buys, open position counted as loss. Owner decision.
- [ ] Lookahead: ATH TP and MA200 structural low use whole-sample data. Feature-level fix, out of scope.
- [ ] Fees/slippage, hold-out, DSR: out of scope (no new features).
- [ ] Lock file + pip-audit: blocked by PyPI SSL.
