# Audit: qa (docs/QA.md)
mode: shadow
author-model: unknown (document says 'Author: qa-tester') · auditor-model: opus-5.5

## Verdict
FIX
AC table is not keyed to the SPEC P1 AC ids and omits AC2.2; counts and commands verified as stated.

## Checklist
| # | Item | Result | Evidence |
|---|---|---|---|
| 1 | Every tier-A area has strict tests incl. error and auth paths (listed) | PASS | docs/QA.md:9-12 tier A rows with tests; auth not applicable (no accounts) |
| 2 | Build, typecheck, full suite green, 0 failed 0 skipped, output pasted | PASS | docs/QA.md:22 "198 passed, 0 failed, 0 skipped, 10 xfailed (strict), 1 warning"; re-run today: 198 passed, 10 xfailed; ruff and mypy green |
| 3 | Every P1 AC verified (test id or step) in the AC table | FAIL | docs/QA.md:36 "No `docs/SPEC.md` exists"; no row for SPEC AC2.2 |
| 4 | Browser pass on production build | PASS | docs/QA.md:49 "Not applicable: CLI, no UI." |
| 5 | Tests ran on the TEST database only | PASS | no database; docs/QA.md:52 "tests run in `tmp_path` with `monkeypatch.chdir`" |
| 6 | Verdict GREEN only if nothing open in tier A/B | PASS | docs/QA.md:4 "Verdict: **RED**" |
| 7 | Audit done per rules/audit.md | n/a | this report is that audit |

## Findings
- A-01 | P1 | source: checklist:3 | at: docs/QA.md:36 | quote: "No `docs/SPEC.md` exists (single-file tool; AC taken from README/CLAUDE.md/audit)." | scenario: docs/SPEC.md exists with P1 ids AC1.1..AC4.2; the table uses none of them, has no row for AC2.2 (price above all zones, no trades; test_price_above_zone_buys_nothing exists but is not cited) and rows like 'existing TP tests' are not test ids, so T15 'verdict traceable to SPEC criteria' cannot trace | fix: re-key the table to SPEC AC ids with one test node id each
- A-02 | P2 | source: step:qa | at: docs/QA.md:40 | quote: "Percent / ATH / trailing TP, each fires once" | scenario: REVIEW R-05 (docs/REVIEW.md:38) says the trailing TP returns inf and never fires and the trailing stop is static; the row and line 41 'trailing stop after TP4' are marked pass, so a reader concludes trailing exits work | fix: reword both rows to 'trailing TP never fires (pinned), stop is static after TP4'

## Notes (non-blocking)
- N-01 | opinion | at: docs/QA.md:3 | 'working tree has uncommitted tests/test_qa_extra.py' is stale; git status now shows only docs/STATE.md modified.
- N-02 | opinion | at: docs/QA.md:14 | the adapter row says HTTP error pass, but REVIEW R-10 (silent partial history on a page-2 non-200) is neither pinned nor listed in section 7.
- N-03 | opinion | at: docs/QA.md:27 | Riskiest assumption: that a same-day reproduction (13 trades, ROI 99.55%) is a regression baseline, while the doc itself notes the 4th sell is the look-ahead sample maximum.

## Disposition
| id | verdict | by | note |
|---|---|---|---|
| P1 SPEC ids | valid | orchestrator | fixed: AC ids mapped |
| P2 trailing pass | valid | orchestrator | fixed: reworded as limitation |

Read: E:/Main/Dev/coding-brain/rules/audit.md, E:/Main/Dev/coding-brain/process/qa.md, docs/QA.md, docs/SPEC.md, docs/REVIEW.md, tests/test_backtester.py (grep), tests/test_qa_extra.py (grep), pytest/ruff/mypy runs
