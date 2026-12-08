# State

Append-only run log of the verify-commit workflow, shared through git. One line per event; never edit or delete lines. Order by the timestamp, not by position: after a merge, lines from different people may interleave.

Line: `<time> | <author> | <label> | <event> | <details>`
- `PASS` / `WARN`: a run that committed. Details: `pre <short HEAD before the commit> | commit <hash or: see git log for "<subject>">`. Resets the fail counters of that label.
- `FAIL <gate>`: one line per failed gate of a blocked run. Counter for a label+gate = its FAIL lines since that label's latest PASS/WARN line.
- `DRIFT <verdict>`: a drift check. Details: `since <hash or start> | through <hash>`.

<!-- lines below -->
2026-12-08T15:14+0530 | Nandani2024-tech | folder skeleton, contracts and feature stubs | WARN | pre 2c60e8b | commit 6054ab2
2026-12-08T15:14+0530 | Nandani2024-tech | folder skeleton, contracts and feature stubs | DRIFT ON TRACK | since start | through 6054ab2
2026-12-08T15:35+0530 | Nandani2024-tech | share verify-commit state via git | PASS | pre de1b20b | commit: see git log for "chore(config): share verify-commit logs and state through git"
2026-12-08T23:20+0530 | Nandani2024-tech | remove consent theory | PASS | pre 3b00d15 | commit: see git log for "refactor(docs,core): remove consent from docs and contract for now"
2026-12-08T23:20+0530 | Nandani2024-tech | remove consent theory | DRIFT ON TRACK | since 6054ab2 | through 3b00d15
2026-12-08T23:58+0530 | AUXID-01 | track the changes | WARN | pre 65fe59b | commit: see git log for "feat(core,docs): add contract v1 with typed replies and handling markers"
