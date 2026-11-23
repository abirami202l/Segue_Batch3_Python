# Set 1 – Retail Order Fulfilment

## Files
| File | Purpose |
|---|---|
| schema.sql | Tables and sample data (SQL Server 2025) |
| views.sql | vw_order_summary, vw_low_stock, vw_pending_orders (WITH CHECK OPTION) |
| procedures.sql | usp_PlaceOrder, fn_OrderTotalWithTax, fn_CustomerOrders |
| cursor.sql | Cursor procedure, set-based procedure, timing |
| mongo_view.js | MongoDB 8.0 view (run with `mongosh mongo_view.js`) |

Run order: schema.sql, views.sql, procedures.sql, cursor.sql.

## Function vs Procedure
| | usp_PlaceOrder | fn_OrderTotalWithTax | fn_CustomerOrders |
|---|---|---|---|
| Purpose | Changes data | Returns one value | Returns a rowset |
| DML allowed | Yes | No | No |
| Transactions / TRY...CATCH | Yes | No | No |
| Use inside SELECT | No | Yes | Yes (FROM / APPLY) |
| Output | OUTPUT parameter | Scalar | Table |
| Performance | Plan cached | Row-by-row when used on many rows | Inlined into the query plan, fastest |

## Cursor vs Set-based
| | Cursor | Set-based |
|---|---|---|
| Processing | One row per iteration | Whole set in one statement |
| Statements executed | N inserts | 1 insert |
| Locking / logging | Higher overhead | Lower |
| Speed at scale | Slow | Fast |
| Use when | Per-row side effects (calls, external logic) | Everything else |

Both produce identical rows. Run cursor.sql to see the timing output; the gap widens as pending orders grow.

## MongoDB View vs SQL Server View
| | MongoDB view | SQL Server view |
|---|---|---|
| Definition | Aggregation pipeline on one source collection | SELECT with joins |
| Storage | Not stored, computed on read | Not stored (unless indexed view) |
| Writes | Read-only | Updatable if simple |
| Indexes | Uses source collection indexes | Can be indexed (materialised) |
| Joins | Only via $lookup | Native |
| Security | Role-based access on the view | Permissions on the view |
