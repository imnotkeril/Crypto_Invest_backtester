# Crypto_Invest_backtester

Single-file CLI backtester (`crypto_backtester.py`): zone accumulation, percent/ATH/trailing take-profits, breakeven/trailing stop. Data: Binance public klines (no key, no orders ever).

- Router: finance/quant
- Modules: none
- Stack: Python 3.9+, pandas, requests, pytest, ruff, mypy
- Services: Binance public REST (klines), no keys
- Decisions: `docs/DECISIONS.md` · Spec: `docs/SPEC.md` · Architecture: `docs/ARCHITECTURE.md` · Plan: `docs/plan.md` · Progress: `docs/STATE.md` · Audit: `docs/AUDIT_2026-10-24.md`

(`Router:` and `Modules:` lines are read by `E:/Main/Dev/coding-brain/scripts/step-brief.mjs`; keep the exact form.)

## Commands
- Run: `python crypto_backtester.py --config config.json` (see `config.example.json`)
- Test: `.venv/Scripts/python.exe -m pytest tests` · lint: `ruff check .` · types: `mypy crypto_backtester.py --ignore-missing-imports`

## Working rules
- Progress lives in `docs/STATE.md`. On session start, resume from its last unchecked step.
- Before each process step and plan task: `node E:/Main/Dev/coding-brain/scripts/step-brief.mjs --project . --step <step>` / `--task <id>`.
- After each task: run its check -> tick `docs/plan.md` -> one line in `docs/STATE.md` -> local commit.
- Tests must not touch the network. Never place real orders. No push / deploy without the owner's yes.
