# Decisions

- 2026-10-24 Owner approved finishing project (via orchestrator session); focus: tests, fail non-zero on no data, sanitize CSV name, remove dead CoinGecko/demo code, recreate .venv, LICENSE, README Python version.
- 2026-10-24 License MIT chosen by agent (owner to confirm).
- 2026-10-25 Router finance/quant chosen by agent (backtester of trading strategy); owner not asked, confirm.
- Binance only; no fallback data source.
- ADR-1 2026-10-25 Engine: own single-file daily engine. Why: prototype, no live trading; vectorbt/nautilus unnecessary. Consequence: optimistic fills, see REVIEW.
- ADR-2 2026-10-25 Tooling: pip + requirements.txt + ruff/mypy/pytest, not uv/pyright/pydantic/hypothesis from router finance/quant. Why: adopt-project forbids rewrites/migrations. Owner to confirm or order migration.
