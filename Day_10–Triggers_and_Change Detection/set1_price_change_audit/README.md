# Set 1 – Retail Price Change Audit

## Files
| File | Purpose |
|---|---|
| schema.sql | product_price, price_audit and sample data |
| triggers.sql | trg_product_price_guard (INSTEAD OF), trg_product_price_audit (AFTER), trg_price_audit_immutable |
| test_evidence.sql | Single-row and multi-row tests, audit checks |
| watch_changes.js | Change stream printing every price change |
| trigger_changes.js | Generates price changes while watch_changes.js is running |

Run order: schema.sql, triggers.sql, test_evidence.sql. In mongosh: run `watch_changes.js` in one shell and `trigger_changes.js` in another.

## Expected Test Outcome
| Test | Result |
|---|---|
| Price 650 to 700 | Applied, one audit row |
| Price 700 to 350 (cost 400) | Rejected, row unchanged, audit row with status Rejected |
| 30% cut on 4 products | Monitor rejected (5950 < 6000); other three applied; four audit rows |
| UPDATE with same price | No audit row |
| DELETE or UPDATE on price_audit | Error 50001 |

## Pitfalls
| Risk | Detail |
|---|---|
| Hidden logic | The price rule lives in the trigger; developers reading the UPDATE statement or application code cannot see it, and the rejected rows are skipped silently |
| Cascading | The INSTEAD OF trigger's update fires the AFTER trigger; with more triggers or tables this chain grows hard to trace, slows bulk updates and risks recursion |

Application code is better when the rule needs context the database lacks: for example a price rule that depends on the user's role, an approval workflow, a promotion calendar or a call to an external pricing service, or when the user needs a friendly error message with a retry flow.

## Change Stream vs Trigger
| | SQL Server trigger | MongoDB change stream |
|---|---|---|
| Runs | Inside the transaction, synchronously | After commit, asynchronously in a client |
| Can block a change | Yes | No |
| Requires | Nothing extra | Replica set or sharded cluster (also Atlas); oplog |
| Old values | deleted table | Pre-images only if changeStreamPreAndPostImages is enabled |
| Failure impact | Rolls back the statement | Consumer failing does not affect the write |
| Resume | Not applicable | Resume token |
| Typical use | Enforcement, auditing | Notification, sync, event-driven processing |
