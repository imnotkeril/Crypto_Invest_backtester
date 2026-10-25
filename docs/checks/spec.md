# Audit: spec (docs/SPEC.md)
mode: shadow
author-model: unknown (not stated in the document) · auditor-model: opus-5.5

## Verdict
OWNER
Non-goals exclude fees/slippage while AC5.2 requires them (owner scope decision); several P1 ACs state no command or test.

## Checklist
| # | Item | Result | Evidence |
|---|---|---|---|
| 1 | Every template heading present; no NEEDS CLARIFICATION; open questions empty | PASS | spec.1 "11 headings found", spec.2 "0 markers", spec.3 PASS docs/SPEC.md:58 [script] |
| 2 | Every P1 feature has >=2 ACs, each testable by a stated command/step | FAIL | >=2 ACs: spec.4 "5 features, 10 ACs" [script]; testable by stated command: only AC1.1 (command) and AC2.1 (test files) state one; docs/SPEC.md:22 "AC2.2 Given price above all zones, Then no trades." |
| 3 | Non-goals and "modules: no" lists exist | PASS | spec.7 docs/SPEC.md:13, spec.8 docs/SPEC.md:40 [script] |
| 4 | grep -c "NEEDS CLARIFICATION" docs/SPEC.md prints 0 | PASS | ran: output 0 |
| 5 | Status line says approved by user | PASS | spec.9 "not required without --require-approved (not approved docs/SPEC.md:3)" [script] |
| 6 | Audit done per rules/audit.md | n/a | this report is that audit; Disposition and STATE line are the orchestrator's |
| J1 | No invented requirements; gaps are questions or marked assumptions (spec.10) | PASS | docs/SPEC.md:3 "Numeric success criteria below are proposals, marked as such."; F5 marked "(P2, NOT met)" |
| J2 | Definition of done measurable (spec.11) | PASS | docs/SPEC.md:61 "Tests green offline, README commands run literally" |

## Findings
- A-01 | P1 | source: step:spec | at: docs/SPEC.md:13 | quote: "Non-goals: live trading or any order placement, other exchanges, intraday data, fees/slippage modelling, optimisation, UI." | scenario: AC5.2 (docs/SPEC.md:31) requires 'fees/slippage are applied'; the T12 fixer either implements a non-goal or leaves AC5.2 unmet, and release-prep cannot give a verdict against a SPEC that contradicts itself | fix: owner chooses; drop fees/slippage from Non-goals or reword AC5.2 as a stated limitation
- A-02 | P1 | source: checklist:2 | at: docs/SPEC.md:22 | quote: "AC2.2 Given price above all zones, Then no trades." | scenario: AC2.2, AC3.1, AC3.2, AC4.1 and AC4.2 name no command or test; QA could not map them and its AC table has no row for AC2.2 although tests/test_backtester.py:74 test_price_above_zone_buys_nothing exists | fix: append the pytest node id (or command) to each AC as AC2.1 already does
- A-03 | P2 | source: AC4.1 | at: docs/SPEC.md:27 | quote: "AC4.1 Given unknown ticker or API failure, When run, Then exit 1 and no CSV." | scenario: README.md:106 states a non-200 response mid-pagination returns the bars already received with no error, so an API failure on page 2 gives exit 0 and a CSV on truncated history while AC4.1 is ticked as met | fix: narrow AC4.1 to a failure of the first request, or untick it with a REVIEW R-10 reference
- A-04 | P2 | source: rule:routers/projects/finance/_family.md | at: docs/SPEC.md:55 | quote: "Default period 2022-04-01..2025-09-01 (hard-coded); daily bars; long-only, no leverage." | scenario: the family rule says the spec lists the timezone; SPEC is silent while README.md:85 documents host-local time, so a reader assumes UTC bars and the period boundaries are off by the host offset | fix: add the host-local-time assumption (or UTC target) to section 5 or 9

## Notes (non-blocking)
- N-01 | opinion | at: docs/SPEC.md:58 | Riskiest assumption: that the reverse-engineered code behaviour is the owner's intended strategy (status line 3 says not approved); every ticked AC inherits that assumption.
- N-02 | opinion | at: docs/SPEC.md:58 | doc-check spec.3 passes "open questions empty" although section 10 holds three owner questions; the script result is copied as decided, but its rule may need calibration.

## Disposition
| id | verdict | by | note |
|---|---|---|---|
| P1 non-goal vs AC5.2 | valid | orchestrator | fixed: non-goal reworded to MVP-only |
| P1 ACs without test | valid | orchestrator | fixed: test names added |
| P2 AC4.1 partial history | valid | orchestrator | fixed: caveat R-10 |
| P2 timezone | valid | orchestrator | fixed: assumption added |

Read: E:/Main/Dev/coding-brain/rules/audit.md, E:/Main/Dev/coding-brain/process/spec.md, docs/SPEC.md, docs/AUDIT_2026-10-24.md, README.md, docs/REVIEW.md, docs/QA.md, tests/test_backtester.py (grep), E:/Main/Dev/coding-brain/routers/projects/finance/_family.md
