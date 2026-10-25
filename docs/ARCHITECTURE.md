# ARCHITECTURE — Crypto_Invest_backtester

Status: reverse-engineered (adopt-project), 2026-10-25.

## 1. Stack and versions
Python 3.9+, pandas >= 2.0, requests >= 2.31 (see `requirements.txt`); dev: pytest, ruff, mypy (`requirements-dev.txt`). Tested locally on Python 3.11.9, pandas 3.0.2.

## 2. System overview
`main()` -> config (`load_config` -> `PortfolioFactory`) or interactive `UserInterface` -> `Portfolio`/`Asset`/`Zone`/`TakeProfit` dataclasses -> `BacktestEngine` (per asset: `DataProvider` -> `BinanceAPI` klines -> daily loop: `_check_buy_conditions`, `_check_sell_conditions`) -> `TradeLogger` -> stats + CSV in `results/`.

## 3. Folder layout
`crypto_backtester.py` (all code), `tests/`, `config.example.json`, `results/` (gitignored CSV), `docs/`.

## 4. Data model
In-memory only. Trade row: date, asset, action, price, amount_usd, quantity, level.

## 5. Interfaces
CLI: `--config <json>`; no flag = interactive (requires TTY). Exit codes 0/1/130. Binance REST GET only.

## 7. Cross-cutting
Errors: `DataUnavailableError` -> exit 1. Output filename sanitised by `safe_filename`. No secrets exist.

## 9. Testing strategy
Offline pytest with synthetic frames and monkeypatched `BinanceAPI`. Network only in manual live run.

## 10. Risks and applied traps
Quant traps (same-bar fills, whole-sample ATH, no costs, no hold-out): see `docs/REVIEW.md`. Data-leak and lookahead are known limitations, not fixed (out of scope).

## 11. ADRs
ADR-1 vectorized/own simple daily engine instead of vectorbt/nautilus: single-file prototype, no live trading planned. See `docs/DECISIONS.md`.
