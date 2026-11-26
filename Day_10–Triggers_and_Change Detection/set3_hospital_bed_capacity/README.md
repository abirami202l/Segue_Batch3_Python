# Set 3 – Hospital Bed Capacity Control

## Files
| File | Purpose |
|---|---|
| schema.sql | wards, admissions, admission_audit and sample data |
| triggers.sql | trg_admissions_capacity, trg_admissions_audit, trg_admission_audit_immutable |
| test_evidence.sql | Single-row, multi-row, discharge and audit tests |
| watch_wards.js | Change stream printing ward and time of critical alerts |
| trigger_wards.js | Generates alerts while watch_wards.js is running |

Run order: schema.sql, triggers.sql, test_evidence.sql. In mongosh: run `watch_wards.js` in one shell and `trigger_wards.js` in another.

## Multi-row Insert Behaviour
The ICU has capacity 3 and one occupied bed. Inserting three patients would make four occupied, so the AFTER trigger rolls back and raises error 50001 naming the ward, its capacity and the occupancy it would reach. None of the three rows is admitted, and the audit rows written by the audit trigger are rolled back with them. This is all-or-nothing per statement: a statement cannot admit two patients and reject one. To admit partially, use an INSTEAD OF trigger that inserts only the rows that fit, or admit patients one at a time through a stored procedure. Two sessions admitting at the same time can both pass a count-based check, so the check needs locking (UPDLOCK, HOLDLOCK on the ward row) to be safe under concurrency.

## Constraint or Stored Procedure vs Trigger
| Situation | Better choice | Reason |
|---|---|---|
| Rule depends only on the row's own columns (capacity > 0, discharge after admission) | CHECK constraint | Declarative, cheap, visible in the schema, cannot be bypassed |
| Rule is referential (ward must exist) | FOREIGN KEY | Enforced by the engine, optimised |
| Rule is uniqueness (one active bed per patient) | Unique filtered index | Concurrency-safe and fast |
| Admission needs validation, locking, several tables, a returned admission number and a friendly error | Stored procedure | Explicit, testable, parameterised, can lock the ward row and return a result |
| Every route to the table must be covered, including ad hoc SQL and other applications, and the rule needs a count across rows | Trigger (as a safety net) | Only a trigger sees every write; a constraint cannot count other rows without a function workaround |

Best practice: admit through a stored procedure that locks and checks the ward, and keep the trigger as the last line of defence.

## Change Stream Notes
Requires a replica set or sharded cluster. The stream runs after commit in the client, so it can notify staff about critical alerts but cannot block or roll back a write.
