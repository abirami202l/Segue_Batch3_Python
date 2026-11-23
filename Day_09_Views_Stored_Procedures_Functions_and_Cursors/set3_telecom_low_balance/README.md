# Set 3 – Telecom Low-Balance Follow-up

## Files
| File | Purpose |
|---|---|
| schema.sql | Tables, sample data and 20,000 bulk prepaid subscribers (SQL Server 2025) |
| views.sql | vw_prepaid_subscribers, vw_recharge_summary, role-based access |
| procedures.sql | usp_Recharge, fn_ValidityDaysLeft, fn_LastFiveRecharges |
| cursor.sql | Cursor and set-based notification procedures with timing |
| mongo_view.js | MongoDB 8.0 view of unread notifications (`mongosh mongo_view.js`) |

Run order: schema.sql, views.sql, procedures.sql, cursor.sql.

## Row-level Hiding
vw_prepaid_subscribers filters out Postpaid rows. role_support is granted the views and denied the base table, so postpaid users are never exposed.

## Timing Comparison
cursor.sql prints a Method / Milliseconds / RowsInserted table for both approaches on the same data. Record your results here:

| Method | Rows inserted | Time (ms) |
|---|---|---|
| Cursor | | |
| Set-based INSERT...SELECT | | |

Expected: both insert the same rows; the set-based statement is typically one to two orders of magnitude faster because it avoids per-row fetch and per-row insert overhead.

## MongoDB View vs SQL Server View
| | MongoDB view | SQL Server view |
|---|---|---|
| Definition | Aggregation pipeline | SELECT |
| Storage | Computed on read | Computed on read |
| Writes | Read-only | Updatable if simple |
| Aggregation | $group, $max | GROUP BY, MAX |
| Joins | $lookup only | Native |
