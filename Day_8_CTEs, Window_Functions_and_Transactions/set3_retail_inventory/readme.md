# Set 3 – Retail Inventory Reservation
**Day 8 – CTEs, Window Functions and Transactions | SQL Server 2025 and MongoDB 8.0**

## 1. Business scenario
Reserve stock when an order is placed, and release it if payment fails.

## 2. Files
| File | Purpose |
|---|---|
| `reservation.sql` | Order transaction, rollback proof, stock release |
| `rank_report.sql` | Correlated subquery, top 3 per category, month-on-month change |
| `stock_update.js` | MongoDB single-document `$inc` update and transaction comparison |

## 3. Reservation transaction (Task 1)
`usp_PlaceOrder` takes the order lines as a table-valued parameter and runs in one transaction:
1. A single `UPDATE ... WHERE Stock >= Qty` decrements stock. A line is updated only if enough stock exists.
2. If the number of rows updated is less than the number of lines, `THROW 50020` ("Insufficient stock") and the `CATCH` block rolls back.
3. Insert the order, then the order lines (price taken from `Products`).
4. `COMMIT`.

**Rollback proof:** an order for 5 Headphones and 6 Tablets (only 5 Tablets in stock) fails. Headphone stock is back at its previous value (the decrement is undone), and the counts of `Orders` and `OrderLines` are unchanged.

**Payment failure:** `usp_ReleaseOrder` adds each line's quantity back to stock and sets the order to `CANCELLED`.

## 4. Correlated subquery (Task 2)
```sql
WHERE p.Stock < (SELECT AVG(CAST(p2.Stock AS DECIMAL(10,2)))
                 FROM dbo.Products p2 WHERE p2.Category = p.Category)
```
The inner query refers to the outer row's `Category`, so it is evaluated per outer row. Result: Laptop, Phone and Tablet (Electronics, average 17) and Cookbook and Textbook (Books, average 44.25).

## 5. Top 3 per category (Task 3)
A CTE sums sales per product, then `ROW_NUMBER() OVER (PARTITION BY Category ORDER BY TotalSales DESC)` numbers them within each category, and the outer query keeps `SalesRank <= 3`. `PARTITION BY` restarts the numbering for each category, so the fourth product in each category is dropped.

## 6. Month-on-month change (Task 4)
A `Monthly` CTE groups sales by product and month. Then:
- `LAG(Sales)` gives the previous month's sales.
- `Sales - LAG(Sales)` gives the change, and the percentage uses `NULLIF` to avoid division by zero.
- `LEAD(Sales)` gives the next month's sales.

`LAG` and `LEAD` look at the previous or next row that has sales. For strict calendar comparison, join to a calendar table first.

## 7. MongoDB: transaction or single-document update? (Task 5)
| Situation | Use |
|---|---|
| Only one product's stock must change atomically | **Single-document** `updateOne({ _id, stock: { $gte: qty } }, { $inc: { stock: -qty } })`. Each document update is atomic: fast, no snapshot, scales across shards. |
| Stock for several products **and** the order must succeed or fail together | **Multi-document transaction** (`session.withTransaction`), the same scenario as SQL Server. |
| Order lines can be embedded in the order document | Order creation is a single write; only the cross-product stock decrements need a transaction or compensation. |

**Single-document demo (`stock_update.js`):**
- `reserve("P1", 2)` updates one document, and stock goes from 15 to 13.
- `reserve("P4", 6)` is rejected because the guard `stock >= 6` fails, and nothing changes.
- `release("P1", 2)` uses `$inc` with a positive value to put the stock back.

The file also shows the multi-document version (`placeOrder`): order O-1 succeeds, and order O-2 rolls back with P1 untouched.

**Trade-off:** transactions cost extra latency, hold a snapshot, and can hit write conflicts. Prefer single-document atomic updates, and use transactions only where several documents must commit together.
