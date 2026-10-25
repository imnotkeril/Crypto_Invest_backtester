# Plan — Crypto_Invest_backtester

Source: `docs/ARCHITECTURE.md` (reverse-engineered) + `docs/AUDIT_2026-10-24.md`. Ticked: checkbox here + line in `docs/STATE.md` + local commit.
Legend: `[ ]` open · `[x]` done · `[!]` blocked.

## Phase 0 — Foundation
- [x] T01 Installable deps and venv
  layer: infra · tier: C · owner: devops · model: haiku
  owns: requirements.txt, requirements-dev.txt, .venv
  depends: -
  uses: blueprint:finance-research, stack:python
  check: `.venv/Scripts/python.exe -c "import pandas,requests,pytest"`
  done: requirements parse; venv recreated (system-site-packages because PyPI TLS fails). Commits d2282a9, 57beffa.
- [x] T02 Phase 0 build gate
  layer: infra · tier: C · owner: devops · model: haiku
  owns: -
  depends: T01
  uses: none
  check: `.venv/Scripts/python.exe -m pytest tests -q`
  done: green output in STATE.

## Phase 1 — Correctness (AC1.*, AC2.*, AC3.*, AC4.*)
- [x] T03 Fail non-zero on no data (AC4.1, AC1.2)
  layer: backend · tier: A · owner: backend-dev · model: sonnet
  owns: crypto_backtester.py, tests/**
  depends: T01
  uses: rule:python
  check: `.venv/Scripts/python.exe -m pytest tests -q -k "empty or nonzero"`
  done: exit 1, no CSV. Commit 717f67d.
- [x] T04 Sanitize CSV filename (AC4.2)
  layer: backend · tier: A · owner: backend-dev · model: sonnet
  owns: crypto_backtester.py
  depends: T03
  uses: rule:python
  check: `.venv/Scripts/python.exe -m pytest tests -q -k "safe_filename or evil"`
  done: no path traversal. Commit 717f67d.
- [x] T05 Stop-loss negative quantity bug (AC3.2)
  layer: backend · tier: A · owner: backend-dev · model: sonnet
  owns: crypto_backtester.py
  depends: T03
  uses: rule:python
  check: `.venv/Scripts/python.exe -m pytest tests -q -k stop_loss`
  done: remaining qty 0. Commit 717f67d.
- [x] T06 Remove dead CoinGecko/demo code
  layer: backend · tier: B · owner: backend-dev · model: haiku
  owns: crypto_backtester.py
  depends: T03
  uses: none
  check: `python -m ruff check .`
  done: no CoinGecko code. Commit 717f67d.
- [x] T07 Phase 1 build gate
  layer: infra · tier: C · owner: devops · model: haiku
  owns: -
  depends: T03, T04, T05, T06
  uses: none
  check: `.venv/Scripts/python.exe -m pytest tests -q`
  done: green in STATE.

## Phase 2 — Tests and docs
- [x] T08 Core-logic tests (AC1.* to AC4.*)
  layer: qa · tier: A · owner: qa-tester · model: sonnet
  owns: tests/**
  depends: T07
  uses: skill:test-driven-development
  check: `.venv/Scripts/python.exe -m pytest tests -q`
  done: 198 passed, 10 xfailed (pins QA-1..7).
- [x] T09 LICENSE, README, adopt docs
  layer: docs · tier: C · owner: tech-writer · model: sonnet
  owns: README.md, LICENSE, CLAUDE.md, docs/**
  depends: T07
  uses: none
  check: `node E:/Main/Dev/coding-brain/scripts/doc-check.mjs --project . --step plan`
  done: README matches code; commands run literally.
- [x] T10 Phase 2 build gate
  layer: infra · tier: C · owner: devops · model: haiku
  owns: -
  depends: T08, T09
  uses: none
  check: `.venv/Scripts/python.exe -m pytest tests -q && python -m ruff check .`
  done: green in STATE.

## Phase 3 — Hardening (always last)
- [x] T11 Review fixes input - REVIEW.md written (2 P0, 4 P1 found)
  layer: qa · tier: A · owner: reviewer · model: opus
  owns: docs/REVIEW.md
  depends: T10
  uses: none
  check: `test -f docs/REVIEW.md`
  done: every integrity row marked.
- [ ] T12 Review fixes R-01..R-13 - NOT DONE: changes results, outside adopt scope; needs owner go
  layer: backend · tier: A · owner: quant-research · model: opus
  owns: crypto_backtester.py
  depends: T11
  uses: skill:test-driven-development, mcp:context7
  check: `.venv/Scripts/python.exe -m pytest tests -q`
  done: AC5.1, AC5.2 met; strict xfails flip to pass.
- [x] T13 QA - QA.md verdict RED (7 defects pinned)
  layer: qa · tier: A · owner: qa-tester · model: sonnet
  owns: docs/QA.md, tests/test_qa_extra.py
  depends: T11
  uses: none
  check: `.venv/Scripts/python.exe -m pytest tests -q`
  done: counts pasted.
- [x] T14 Docs - README and research log
  layer: docs · tier: C · owner: tech-writer · model: sonnet
  owns: README.md, docs/research/**
  depends: T13
  uses: none
  check: `.venv/Scripts/python.exe -m pytest tests -q`
  done: README commands verified.
- [ ] T15 Release prep (verdict vs SPEC) — blocked by T12 (verdict would be no-go)
  layer: docs · tier: C · owner: tech-writer · model: sonnet
  owns: docs/REPORT.md
  depends: T12
  uses: none
  check: `test -f docs/REPORT.md`
  done: verdict traceable to SPEC criteria.

T12 sub-items (tick one by one; each flips its strict xfail in tests/test_qa_extra.py):
* T12a open: R-01 ATH target without future data
* T12b open: R-02 MA200 structural low without future data
* T12c open: R-03 buy fill min(level, open)
* T12d open: R-04 mark-to-market profit/ROI (owner decides metric)
* T12e open: R-05 trailing TP/stop real or removed from README
* T12f open: R-06 fees/slippage
* T12g open: R-07..R-13 and QA-3..QA-7 input validation, UTC dates, free_cash

## Traceability
| SPEC feature / AC | Tasks |
|---|---|
| F1 AC1.1 AC1.2 | T03, T08 |
| F2 AC2.1 AC2.2 | T08 |
| F3 AC3.1 AC3.2 | T05, T08 |
| F4 AC4.1 AC4.2 | T03, T04 |
| F5 AC5.1 AC5.2 | T12 (open) |

## Backlog (owner)
- Profit metric decision; lock file + pip-audit (PyPI TLS); numeric success criteria.
