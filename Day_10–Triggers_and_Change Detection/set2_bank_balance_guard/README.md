# Set 2 – Bank Account Balance Guard

## Files
| File | Purpose |
|---|---|
| schema.sql | Tables, vw_accounts and sample data |
| triggers.sql | Audit trigger, append-only guard, INSTEAD OF UPDATE guard on vw_accounts |
| test_evidence.sql | Audit tests, five-account batch test, recursion demo |
| watch_alerts.js | Change stream on fraud_alerts inserts |
| trigger_alerts.js | Generates alerts while watch_alerts.js is running |

Run order: schema.sql, triggers.sql, test_evidence.sql. In mongosh: run `watch_alerts.js` in one shell and `trigger_alerts.js` in another.

## Batch Test Outcome
The five-account update subtracts 500 from every account. Account 3 (Savings, 300) would reach -200, so the INSTEAD OF trigger throws error 50001 naming the account. Nothing is applied: all five rows keep their original balances because the trigger throws before its own UPDATE runs. Current accounts may go negative; the rule applies to Savings only. Re-running the update without account 3 succeeds for the other four accounts, and accounts 2 and 4 stay positive.

## Nested and Recursive Triggers
| Type | Meaning | Control |
|---|---|---|
| Nested (indirect) | Trigger A changes table B and fires trigger B | `nested triggers` server option (default ON); limit of 32 levels |
| Recursive, direct | A trigger's own update fires the same trigger again | Database option RECURSIVE_TRIGGERS (default OFF) |
| Recursive, indirect | A fires B, B updates A's table and fires A | Controlled by nested triggers, not RECURSIVE_TRIGGERS |

With RECURSIVE_TRIGGERS ON and no guard, trg_accounts_touch re-fires until error 217 (nesting level 32) and the statement is rolled back. The guard `IF TRIGGER_NESTLEVEL(OBJECT_ID('dbo.trg_accounts_touch'), 'AFTER', 'DML') > 1 RETURN;` stops the loop after one pass. Other ways to prevent loops: keep RECURSIVE_TRIGGERS OFF, update only when a value actually changes, avoid writing back to the triggering table, and keep trigger chains short.

## Trigger Limits
| Limit | Detail |
|---|---|
| Statement-level | Fires once per statement, not per row; code must handle zero, one or many rows |
| No parameters or return values | Cannot take input or return results to the caller |
| Nesting | Maximum 32 levels |
| INSTEAD OF | One per table or view per action; the trigger must perform the DML itself |
| Performance | Runs inside the caller's transaction and extends lock time |
| Visibility | Hidden from application code; hard to debug |
| TRUNCATE | Does not fire DML triggers |
| Bulk loads | Do not fire triggers unless FIRE_TRIGGERS is specified |
| Disabled triggers | Can be disabled by an administrator, so audit is not tamper-proof against privileged users |
| Ordering | Order among multiple AFTER triggers is not guaranteed except first and last via sp_settriggerorder |
