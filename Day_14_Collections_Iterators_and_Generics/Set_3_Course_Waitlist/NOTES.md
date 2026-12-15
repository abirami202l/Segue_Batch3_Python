# Set 3 – Course Waitlist: Notes

**Pipeline.** 18 registrations → duplicates removed (3) → prerequisite check (2 ineligible) → 13 learners enter per-course waitlists → seats filled → two cancellations demonstrate promotion → final roster sorted. Seats are 4 for PY101 and 3 for SQL201. Seniority is years of experience (higher is more senior), and score ordering is highest first; these are assumptions stated here because the brief does not say.

**Task 1 – heapq waitlist.** The heap key is `(-seniority, registered, seq)`. The most senior learner pops first; among equal seniority the earlier registration wins (Asha at 09:00 before Farah at 09:40, both 3 years); the sequence number breaks any exact tie so learner objects are never compared. After a cancellation, `fill_seats()` promotes the next learner, as the demo shows (Ravi cancels, Farah is promoted).

**Task 2 – duplicates with a set.** A learner can legitimately register for two different courses, so the duplicate key is `(name, course)`. Registrations are processed earliest first, so the first registration is kept. The report shows 18 received, 15 unique, 3 removed.

**Task 3 – sorting the roster.** Three equivalent approaches are compared and produce identical results: a key function `(course, -score, name)`; a `RosterEntry` class using `total_ordering` (comparison defined by the object itself); and an old-style `cmp(a, b)` function wrapped with `functools.cmp_to_key`. The key function is the simplest and fastest because it computes each key once, while comparator styles call a Python function on every pair, so key functions are preferred unless the ordering genuinely cannot be expressed as a key.

**Task 4 – generator batches.** `learner_batches` uses `yield`, so no batch exists until the loop asks for it. The demo prints a message from inside the generator to show each batch being prepared only on demand, and `StopIteration` once it is exhausted.

**Task 5 – frozenset prerequisites.** `MANDATORY_PREREQS` is a `frozenset`: immutable (calling `.add` fails), so no code can quietly weaken the rules. Eligibility uses set operations: `PREREQS <= completed` (subset test) decides eligibility, and `PREREQS - completed` (difference) lists exactly what is missing, e.g. Suresh lacks BASICS, Imran lacks both.
