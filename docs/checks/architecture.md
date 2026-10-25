# Audit: architecture (docs/ARCHITECTURE.md)
mode: shadow
author-model: unknown (not stated in the document) · auditor-model: opus-5.5

## Verdict
OWNER
Stack differs from the quant router (Python 3.12 + uv, pyright, hypothesis, pydantic) with no ADR or owner answer; timezone trap has no recorded decision.

## Checklist
| # | Item | Result | Evidence |
|---|---|---|---|
| 1 | Every SPEC F-id appears in a component | PASS | architecture.4 "5 features traced" [script]; docs/ARCHITECTURE.md:3 "F5 not implemented" |
| 2 | Versions recorded with verification date | PASS | architecture.5 docs/ARCHITECTURE.md:8 [script] |
| 3 | Module requires/conflicts checked | PASS | architecture.6 "no modules chosen in SPEC" [script] |
| 4 | Each applicable known-trap has a recorded decision | FAIL | architecture.7 PASS "4 rows" [script]; architecture.8 (judged): family trap 'timestamps shifted by timezone/DST' applies (REVIEW R-11) and has no row in docs/ARCHITECTURE.md:40-46 |
| 5 | Any stack deviation has an ADR and the user answered it | FAIL | architecture.9 and architecture.13 PASS [script]; judged: docs/ARCHITECTURE.md:10 "3.11.9 local, 3.9+ intended" credited to router, router quant.md:45 says Python 3.12 + uv |
| 6 | Test DB/ports/secrets names defined | PASS | architecture.10 docs/ARCHITECTURE.md:34 [script] |
| 7 | Audit done per rules/audit.md | n/a | this report is that audit |
| J1 | Covers SPEC without over-design; end-to-end trace plausible (architecture.11) | PASS | docs/ARCHITECTURE.md:15 "`main()` -> config (`load_config` -> `PortfolioFactory`)" |
| J2 | Security surface where SPEC has money/auth/uploads/URL-fetch (architecture.12) | PASS | not applicable: fixed public endpoint, no keys; docs/ARCHITECTURE.md:35 "no secrets or keys exist" |

## Findings
- A-01 | P1 | source: checklist:5 | at: docs/ARCHITECTURE.md:10 | quote: "3.11.9 local, 3.9+ intended" | scenario: the row cites 'router finance/quant' as source, but that router fixes Python 3.12 + uv, pytest + hypothesis, pydantic and a build exit check of 'uv run pytest + mypy + pyright'; the T12 builder following the build brief either migrates the stack unasked or fails the router check, and no ADR records that the adopted pip/requirements stack is kept | fix: add an ADR 'keep existing pip + requirements stack for the adopted project' and get the owner's answer
- A-02 | P1 | source: checklist:4 | at: docs/ARCHITECTURE.md:40 | quote: "## 10. Risks and applied traps" | scenario: the finance family trap 'timestamps shifted by timezone/DST' applies (code parses and prints host-local time, REVIEW R-11, README.md:85) but the traps table has no row, so the T12 fixer has no bar-timestamp convention and period boundaries stay shifted by the host offset | fix: add a row with the decision (UTC, bar open) or a recorded limitation
- A-03 | P2 | source: step:architecture | at: docs/ARCHITECTURE.md:49 | quote: "See `docs/DECISIONS.md`." | scenario: docs/DECISIONS.md contains no ADR-1 entry (only owner/licence/router lines), so the engine choice the router requires to be 'recorded in an ADR' has no rationale or alternatives anywhere | fix: write ADR-1 in docs/DECISIONS.md or docs/adr/

## Notes (non-blocking)
- N-01 | opinion | at: docs/ARCHITECTURE.md:44 | Riskiest assumption: that the look-ahead fixes (R-01/R-02) fit the current single-loop engine design without changing the data model; ADR-1 calls it 'vectorized' while the system overview at line 15 describes a daily loop.
- N-02 | opinion | at: docs/ARCHITECTURE.md:8 | versions were verified via pip list, not context7 as the exit check wording says; the script accepted it.

## Disposition
| id | verdict | by | note |
|---|---|---|---|
| P1 router stack deviation | valid | orchestrator | ADR-2 recorded; owner confirmation pending (OWNER) |
| P1 timezone trap row | valid | orchestrator | fixed |
| P2 ADR-1 missing | valid | orchestrator | fixed in DECISIONS.md |

Read: E:/Main/Dev/coding-brain/rules/audit.md, E:/Main/Dev/coding-brain/process/architecture.md, E:/Main/Dev/coding-brain/known-traps.md, E:/Main/Dev/coding-brain/routers/projects/finance/_family.md, E:/Main/Dev/coding-brain/routers/projects/finance/quant.md, docs/ARCHITECTURE.md, docs/SPEC.md, docs/DECISIONS.md, docs/REVIEW.md, README.md, requirements.txt
