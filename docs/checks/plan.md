# Audit: plan (docs/plan.md)
mode: shadow
author-model: unknown (not stated in the document) · auditor-model: opus-5.5

## Verdict
FIX
Build-step phase skills of the router are missing from every task's uses; the one open build task bundles 13 review fixes.

## Checklist
| # | Item | Result | Evidence |
|---|---|---|---|
| 1 | Every task has all fields incl. uses; check is a command | PASS | plan.2 "15 tasks" [script]; T03/T04/T05 -k selections ran: 5, 5, 3 tests selected, all passed |
| 2 | Modules in uses; router phase-skills of build in some uses; blueprint in T01 | FAIL | plan.5 PASS, plan.6 PASS docs/plan.md:11 [script]; plan.7 judged: build brief lists mcp:context7, skill:sql-queries, skill:statistical-analysis, none in any uses |
| 3 | No two tasks in one [P gN] group share owns | PASS | plan.4 "0 groups checked" [script] |
| 4 | depends acyclic; T01 has no dependencies | PASS | plan.3 "15 ids, graph acyclic" [script] |
| 5 | Each phase ends with a build gate task | PASS | plan.8 "4 phases" [script] |
| 6 | Every P1 AC in the traceability table | PASS | plan.9 "8 ACs mapped" [script] |
| 7 | Hardening phase exists | PASS | plan.10 docs/plan.md:82 [script] |
| 8 | Audit done per rules/audit.md | n/a | this report is that audit |
| J1 | Slices vertical; tasks small (plan.11) | FAIL | docs/plan.md:90 "T12 Review fixes R-01..R-13" |
| J2 | Tier and model match risk (plan.12) | PASS | docs/plan.md:91 "layer: backend · tier: A · owner: quant-research · model: opus" |

## Findings
- A-01 | P1 | source: checklist:2 | at: docs/plan.md:93 | quote: "uses: skill:test-driven-development" | scenario: the router's build-step phase skills skill:statistical-analysis, skill:sql-queries and mcp:context7 appear in no task's uses, so T12 (the open task that fixes look-ahead and adds costs) gets a brief without the statistics skill or context7 for the pandas API, and plan lint item 2 cannot be ticked | fix: add them to T12 uses, or record sql-queries as not applicable
- A-02 | P1 | source: step:plan | at: docs/plan.md:90 | quote: "T12 Review fixes R-01..R-13 - NOT DONE: changes results, outside adopt scope; needs owner go" | scenario: one task holds 13 review fixes (two P0 look-ahead rewrites, fill model, fee model, metric redesign that needs the owner's profit-metric choice from the Backlog, validation); one check for all means a rate-limit cut or a partial fix cannot be resumed or ticked per fix | fix: split T12 into tasks per fix group (R-01/R-02, R-03, R-04 after owner decision, R-06, R-07..R-13) each with its own xfail-flip check

## Notes (non-blocking)
- N-01 | opinion | at: docs/plan.md:72 | T09 (README, LICENSE) is checked by doc-check --step plan, which does not test the README commands its done text claims.
- N-02 | opinion | at: docs/plan.md:66 | T08 done text cites 'pins QA-1..7', which were created later by T13 (tests/test_qa_extra.py owned by T13); history only, no effect.
- N-03 | opinion | at: docs/plan.md:96 | Riskiest assumption: that AC5.2 (fees applied) is a valid target although SPEC Non-goals exclude fee modelling (see docs/checks/spec.md A-01).

## Disposition
| id | verdict | by | note |
|---|---|---|---|
| P1 uses missing | valid | orchestrator | fixed for T12 (mcp:context7); statistical-analysis/sql-queries not applicable (no stats/SQL tasks) |
| P1 T12 bundle | valid | orchestrator | fixed: sub-items T12a-g |

Read: E:/Main/Dev/coding-brain/rules/audit.md, E:/Main/Dev/coding-brain/process/plan.md, docs/plan.md, docs/SPEC.md, docs/ARCHITECTURE.md, step-brief --step build output, tests/ (pytest -k runs)
