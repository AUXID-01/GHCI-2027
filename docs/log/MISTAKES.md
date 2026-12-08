# Mistakes

Append-only tally of gate findings by root cause, shared through git. One line per occurrence; never edit or delete lines. `seen` for a key = the number of its finding lines (source is not `rule`). A `rule` line records the decision adopted for that key. Reuse an existing key exactly when the root cause is the same.

| time | author | key | source | detail |
| --- | --- | --- | --- | --- |
| 2026-12-08T15:14+0530 | Nandani2024-tech | no-test-config | test gate | no test runner / dependency config in repo; tests rely on globally installed packages |
