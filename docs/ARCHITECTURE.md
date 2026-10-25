# ARCHITECTURE — Crypto_Invest_backtester

Feature trace: F1 `main`/`load_config`, F2 `_check_buy_conditions`, F3 `_check_sell_conditions`, F4 `DataUnavailableError`/`safe_filename`, F5 not implemented.

Status: reverse-engineered (adopt-project), 2026-10-25.

## 1. Stack and versions
| Layer | Choice | Version (verified 2026-10-25 via pip list) | Source: router / ADR-n |
|---|---|---|---|
| Language | Python | 3.11.9 local, 3.9+ intended | router finance/quant |
| Data | pandas, requests | pandas 3.0.2 local (>=2.0 required), requests 2.33.1 | ADR-1 |
| Dev | pytest, ruff, mypy | 8.1.1, 0.15.12, 1.20.2 | router |

## 2. System overview
`main()` -> config (`load_config` -> `PortfolioFactory`) or interactive `UserInterface` -> `Portfolio`/`Asset`/`Zone`/`TakeProfit` dataclasses -> `BacktestEngine` (per asset: `DataProvider` -> `BinanceAPI` klines -> daily loop: `_check_buy_conditions`, `_check_sell_conditions`) -> `TradeLogger` -> stats + CSV in `results/`.

## 3. Folder layout
`crypto_backtester.py` (all code), `tests/`, `config.example.json`, `results/` (gitignored CSV), `docs/`.

## 4. Data model
In-memory only. Trade row: date, asset, action, price, amount_usd, quantity, level.

## 5. Interfaces
CLI: `--config <json>`; no flag = interactive (requires TTY). Exit codes 0/1/130. Binance REST GET only.

## 6. Modules wiring
| Module | Depth | `requires` satisfied by | Touches | Env vars |
|---|---|---|---|---|
| none | - | - | - | - |

## 7. Cross-cutting
Errors: `DataUnavailableError` -> exit 1. Output filename sanitised by `safe_filename`. No secrets exist.

## 8. Environments and ports
Local only. Test DB: none (no database). Ports: none (port 443 outbound only). Env var names: `PYTHONIOENCODING` (optional, defaulted in code), no other names such as BINANCE_API_KEY exist (public endpoint); no secrets or keys exist. Binance public REST over HTTPS.

## 9. Testing strategy
Offline pytest with synthetic frames and monkeypatched `BinanceAPI`. Network only in manual live run.

## 10. Risks and applied traps
| Trap / risk | Where it applies | Decision |
|---|---|---|
| Same-bar / optimistic fills | `_check_buy_conditions` fills at level price | recorded limitation (REVIEW R-03), fix proposed |
| Whole-sample ATH / MA200 (lookahead) | `structural_high`, `get_structural_low_ma200` | recorded P0 (REVIEW R-01/R-02), fix outside adopt scope |
| No costs, no hold-out, no trial count | whole engine | recorded limitation; research log counts trials |
| Timezone: dates in host local time, not UTC | `BinanceAPI.get_historical_data` | recorded limitation (REVIEW R-11) |
| Survivorship | only coins listed today | recorded limitation |

## 11. ADRs
ADR-1 (own simple daily engine, not vectorbt/nautilus) and ADR-2 (plain pip + requirements.txt instead of the router default uv/pyright/pydantic/hypothesis: adopted legacy project, no pyproject; owner to confirm) are recorded in `docs/DECISIONS.md`.
ADR-1 vectorized/own simple daily engine instead of vectorbt/nautilus: single-file prototype, no live trading planned. See `docs/DECISIONS.md`.
