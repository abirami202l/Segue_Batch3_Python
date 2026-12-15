# Set 1 – Support Ticket Queue: Notes

**Test data and results.** `tickets.csv` holds the 30 test tickets (also embedded in `ticket_queue.py`). Six of them are duplicates (same user and same summary after trimming and lower-casing), so 24 remain. Ticket #129 deliberately shares a summary with #126 but comes from a different user, so it is kept: the duplicate rule is user *and* summary.

**Task 1 – set for de-duplication.** Tickets are walked in order of creation time, and a `set` of `(user, normalised summary)` keys records what has been seen. The first ticket for a key is kept, later ones are dropped, so the earliest always wins. Set membership is O(1), which keeps this linear for large queues.

**Task 2 – sorting.** Two equivalent versions are shown and checked against each other. The key-function version sorts by `(-priority, created, number)`; negating the priority gives "descending" inside an otherwise ascending tuple. The `attrgetter` version relies on Python's sort being stable: sort by the least significant field first (number), then created, then priority with `reverse=True`.

**Task 3 – heapq.** `heapq` is a min-heap, so each entry is `(-priority, created, number, ticket)`. The most urgent ticket has the smallest tuple. Ties are resolved by the next fields: same priority means the older ticket first, and the unique ticket number settles anything still tied. Because the number is unique, Python never needs to compare two `Ticket` objects (which would raise `TypeError`). Only the 17 open tickets are queued, and the serving order matches the sorted order.

**Task 4 – Counter and defaultdict.** `Counter` gives tickets per category with `most_common()`. `defaultdict(list)` groups ticket numbers per user without "key exists?" checks, and `defaultdict(Counter)` shows a category-by-user breakdown.

**Task 5 – custom iterator.** `UnresolvedTickets` is the iterable (its `__iter__` returns a fresh iterator each time, so it can be looped over repeatedly). `UnresolvedIterator` implements `__iter__` (returns itself) and `__next__`, which skips resolved tickets and raises `StopIteration` at the end.
