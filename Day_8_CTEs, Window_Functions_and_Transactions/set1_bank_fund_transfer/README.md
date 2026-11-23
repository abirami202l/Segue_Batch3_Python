# Set 1 – Bank Funds Transfer
**Day 8 – CTEs, Window Functions and Transactions | SQL Server 2025 and MongoDB 8.0**

## 1. Business scenario
A bank transfers money between accounts. Either the debit and the credit both succeed, or neither does (atomicity).

## 2. Files
| File | Purpose |
|---|---|
| `transfer.sql` | Transfer procedure, rollback evidence, savepoint demo, isolation two-session script |
| `statement_cte.sql` | Monthly statement with CTE, `ROW_NUMBER`, `LAG` |
| `transaction.js` | MongoDB multi-document transfer |

## 3. Transfer procedure (Task 1)
`usp_Transfer` runs inside `BEGIN TRAN ... COMMIT` with `TRY...CATCH`. Before debiting, it checks that:
- the amount is positive,
- both accounts exist and are `ACTIVE`,
- the source balance covers the amount.

Each failed check raises an error with `THROW`. The `CATCH` block rolls back if `@@TRANCOUNT > 0` and re-raises the original error with `THROW;`. `SET XACT_ABORT ON` and `UPDLOCK` on the account rows keep the transaction safe if another session touches the same accounts.

## 4. Deliberate failure and rollback evidence (Task 2)
The `@FailAfterDebit = 1` switch raises an error after the debit but before the credit.

| Check | Before | After failed transfer |
|---|---|---|
| Balance of account 1 | 9,500 | 9,500 (unchanged) |
| Balance of account 2 | 5,500 | 5,500 (unchanged) |
| Rows in `Transactions` | n | n (debit row also undone) |
| `@@TRANCOUNT` | – | 0 |

The rollback undoes both the `UPDATE` and the `INSERT` of the ledger row.

## 5. Savepoint (Task 3)
`SAVE TRANSACTION FeePost` is set before the fee is posted. If the balance after the fee falls below the minimum of 100, `ROLLBACK TRANSACTION FeePost` undoes only the fee.
- Account 3 (balance 1,000) sends 950 with fee 20. Fee is rolled back, and the transfer stays: balance is 50 and there is no `FEE` row.
- Account 1 sends 100 with fee 10. The fee is posted normally.

A savepoint rollback does not end the transaction, so the final `COMMIT` still saves the transfer.

## 6. Monthly statement (Task 4)
`statement_cte.sql` uses three CTEs:
1. `Signed` gives credits as positive and debits/fees as negative amounts.
2. `Running` adds `ROW_NUMBER()` as the sequence number and `SUM() OVER (... ROWS UNBOUNDED PRECEDING)` as the balance after each transaction.
3. `WithPrev` adds `LAG(BalanceAfter, 1, 0)` as the previous balance.

The month filter is applied after the window functions, so the first October row shows the correct opening balance of 5,000.

## 7. Isolation levels (Task 5)
| | READ COMMITTED (default) | SNAPSHOT |
|---|---|---|
| Reader vs writer | Reader **blocks** until the writer commits | Reader **does not block**; reads the last committed version |
| Repeatable reads in one transaction | No | Yes (stable snapshot) |
| Cost | Blocking and lock waits | Version store in `tempdb`/PVR; update conflicts (error 3960) must be retried |
| Setup | none | `ALTER DATABASE BankDB SET ALLOW_SNAPSHOT_ISOLATION ON` |

**Two-session example:** Session 1 updates account 2 and leaves the transaction open.
- Under READ COMMITTED, Session 2's `SELECT` waits until Session 1 commits.
- Under SNAPSHOT, Session 2's `SELECT` returns immediately with the old balance and keeps returning it until its own transaction ends.

## 8. MongoDB equivalent and cost (`transaction.js`)
The transfer uses `session.withTransaction()`: validate, `$inc` the debit, insert a ledger document, `$inc` the credit, insert a ledger document. Throwing an error aborts everything.

**Cost of a multi-document transaction:**
- Extra round trips and commit coordination, so higher latency and lower throughput.
- The snapshot is held for the whole transaction (cache pressure; default lifetime limit 60 seconds).
- Write conflicts on the same document raise `WriteConflict` and must be retried (`withTransaction` does this).
- Across shards it becomes a distributed commit, which is the slowest case.
- Alternative: keep the balance and a pending ledger in one document, so one atomic update is enough.
