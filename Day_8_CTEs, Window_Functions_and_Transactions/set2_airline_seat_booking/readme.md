# Set 2 – Airline Seat Booking
**Day 8 – CTEs, Window Functions and Transactions | SQL Server 2025 and MongoDB 8.0**

## 1. Business scenario
Reserve a seat and record the booking atomically, even when two customers pick the same seat.

## 2. Files
| File | Purpose |
|---|---|
| `booking_transaction.sql` | Booking procedure, safe version, two-session experiments |
| `ranking_report.sql` | `RANK` / `DENSE_RANK` report and CTE with running revenue |
| `booking_txn.js` | MongoDB session and transaction |

## 3. Booking transaction (Task 1)
`usp_BookSeat` does three things in one transaction with `TRY...CATCH`:
1. Check that the seat is `AVAILABLE` (otherwise `THROW 50010`).
2. `INSERT` into `Bookings`.
3. `UPDATE Seats SET Status = 'BOOKED'`.

On any error the `CATCH` block rolls back and re-throws. A `@Delay` parameter (`WAITFOR DELAY`) sits between the check and the write so that two sessions overlap during the demo.

## 4. Observed behaviour with two sessions on seat 101/12A (Task 2)
| Level | What happens | Result |
|---|---|---|
| **READ COMMITTED** | Both sessions read `AVAILABLE` because the shared lock is released right after the check. Both inserts succeed. | **Two bookings for one seat** (double booking). No error is raised. |
| **SERIALIZABLE** | Both sessions keep range-shared locks from the check. Each `UPDATE` then needs an exclusive lock that the other session blocks. | **Deadlock** (error 1205). One session is the victim; the other commits. Exactly **one booking**. |

The victim must retry; the retry then gets "Seat is not available."

**Recommended fix (`usp_BookSeat_Safe`):** use one conditional `UPDATE ... WHERE Status = 'AVAILABLE'` and check `@@ROWCOUNT`. The second session waits for the exclusive lock, then updates 0 rows and fails cleanly. This works even under READ COMMITTED, with no deadlock. A unique index on `Bookings(FlightId, SeatNo)` is a good backstop.

**Trade-off:** SERIALIZABLE gives correctness but costs blocking, deadlocks and retry logic. An atomic conditional update is cheaper.

## 5. Ranked report (Task 3)
`RANK()` and `DENSE_RANK()` are both used with `PARTITION BY FlightId ORDER BY Fare DESC`.

For flight AI101, fares are 9000, 9000, 7500, 6000, 6000, 4500:
| Fare | RANK | DENSE_RANK |
|---|---|---|
| 9000 | 1 | 1 |
| 9000 | 1 | 1 |
| 7500 | **3** | 2 |
| 6000 | 4 | 3 |
| 6000 | 4 | 3 |
| 4500 | **6** | 4 |

- `RANK` gives tied rows the same rank and then **skips** numbers (gaps).
- `DENSE_RANK` gives tied rows the same rank with **no gaps**.
- Use `RANK` for position in the field and `DENSE_RANK` for fare tier.

## 6. CTE with running revenue (Task 4)
A `Ranked` CTE holds the rankings, and the outer query adds
`SUM(Fare) OVER (PARTITION BY FlightId ORDER BY Fare DESC, BookingId ROWS UNBOUNDED PRECEDING)`.
- `ROWS` is used rather than the default `RANGE`, otherwise tied fares would all show the same running total.
- `BookingId` breaks ties so the total is deterministic.
- A second window, `SUM(Fare) OVER (PARTITION BY FlightId)`, gives the flight total.

## 7. MongoDB equivalent (`booking_txn.js`)
Inside `session.withTransaction()`:
1. `updateOne({ _id, status: "AVAILABLE" }, { $set: { status: "BOOKED" } })`. If `matchedCount === 0`, throw "Seat is not available".
2. `insertOne` the booking document.

Throwing aborts the transaction, so no booking is inserted. A unique index on `{ flightNo, seatNo }` is the backstop.

**Concurrency:** With snapshot isolation the second writer to the same seat document gets a `WriteConflict` (a transient error). `withTransaction` retries it, the retry sees `BOOKED`, and it fails cleanly. The outcome is one booking, the same as SERIALIZABLE in SQL Server, without range locks or deadlocks.
