# Set 2 – Insurance Premium Processing

## Files
| File | Purpose |
|---|---|
| schema.sql | Tables and sample data (SQL Server 2025) |
| views.sql | vw_policy_due (no NationalID, DateOfBirth or BankAccountNo) |
| procedures.sql | fn_PremiumWithNoClaimDiscount, fn_RenewalQuotes, usp_RenewPolicy |
| cursor.sql | Cursor lapse procedure, set-based procedure, timing |
| mongo_view.js | MongoDB 8.0 view of unresolved complaints (`mongosh mongo_view.js`) |

Run order: schema.sql, views.sql, procedures.sql, cursor.sql.

## Premium Rule
5% discount per no-claim year, capped at 25%.

## Cursor vs Set-based
| | Cursor | Set-based |
|---|---|---|
| Processing | UPDATE and log INSERT per policy | One UPDATE with OUTPUT INTO the log |
| Statements executed | 2 per row | 1 |
| Atomicity | Per statement | Whole set in one statement |
| Logging | Separate insert | Captured by OUTPUT |
| Speed at scale | Slow | Fast |

Both lapse the same policies and write the same log rows. cursor.sql resets the data between runs and prints the timing for each.

## MongoDB View vs SQL Server View
| | MongoDB view | SQL Server view |
|---|---|---|
| Definition | Aggregation pipeline ($match, $project) | SELECT |
| Storage | Computed on read | Computed on read |
| Writes | Read-only | Updatable if simple |
| Field hiding | $project | Column list |
| Joins | $lookup only | Native |
