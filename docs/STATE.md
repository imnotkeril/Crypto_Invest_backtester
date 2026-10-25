# STATE — Crypto_Invest_backtester

Append-only progress log. Resume: read this, then `docs/plan.md`, continue with "Next".

## Log
- [x] audit 2026-10-24 — report docs/AUDIT_2026-10-24.md
- [x] T01 deps/venv — requirements.txt parses; .venv recreated with --system-site-packages (old one pointed to missing Python 3.13; PyPI TLS fails "self-signed certificate in chain", not bypassed) — commits d2282a9, 57beffa
- [x] T03-T06 correctness — DataUnavailableError/exit 1, safe_filename, SL negative qty fix, dead code removed — commit 717f67d
- [x] T07/T08 tests — 198 passed, 0 failed, 0 skipped, 10 xfailed (strict, pin QA-1..7); ruff clean; mypy clean
- [x] T09 LICENSE (MIT, agent's choice), README, adopt docs (CLAUDE.md, SPEC/ARCHITECTURE reverse-engineered, plan) — router finance/quant applied (apply-router OK, 2 skills linked in .claude/, gitignored)
- [x] doc-check spec 8/0, architecture 10/0, plan 9/0 (pass/fail)
- [x] T11 review — docs/REVIEW.md: 2 P0 (lookahead ATH/MA200), 4 P1, 7 P2
- [x] T13 qa — docs/QA.md verdict RED (7 open defects pinned as strict xfail); clean-checkout reproduction diff 0 (13 trades, ROI 99.55%)
- [x] T14 docs — README rewritten against code, 7 commands run literally; docs/research/2026-10-25.md
- [x] audit/spec - OWNER, 4 findings (4 valid, fixed) [shadow]
- [x] audit/architecture - OWNER, 3 findings (3 valid; stack deviation ADR-2 awaits owner) [shadow]
- [x] audit/plan - FIX, 2 findings (2 valid, fixed) [shadow]
- [x] audit/qa - FIX, 2 findings (2 valid, fixed) [shadow]; cite-check on spec/qa reports now INVALID because quoted lines were fixed

## Next
- [ ] T12 review fixes R-01..R-13 (needs owner go: changes results)
- [ ] T15 release-prep verdict (blocked by T12)

## Needed from owner
- Go/no-go for T12: fix lookahead (ATH TP, MA200 stop), buy fill at min(level, open), fees, mark-to-market profit metric.
- Decide profit metric definition.
- Confirm router finance/quant, MIT license + holder name, approve reverse-engineered SPEC (success criteria are not numeric).
- Fix PyPI TLS (proxy cert) for lock file + pip-audit.
- Push / PR of `chore/audit`.
