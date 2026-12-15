"""Day 14 - Set 1: Support Ticket Queue."""
from __future__ import annotations

import csv
import heapq
import itertools
from collections import Counter, defaultdict
from dataclasses import dataclass
from datetime import datetime
from operator import attrgetter
from pathlib import Path
from typing import Iterable, Iterator

PRIORITY_NAME = {4: "Critical", 3: "High", 2: "Medium", 1: "Low"}


def banner(title: str) -> None:
    print(f"\n{'=' * 78}\n{title}\n{'=' * 78}")


@dataclass
class Ticket:
    number: int
    user: str
    summary: str
    category: str
    priority: int          # 4 = most urgent
    created: datetime
    resolved: bool = False

    @property
    def dedup_key(self) -> tuple[str, str]:
        return (self.user.strip().lower(), " ".join(self.summary.lower().split()))

    def line(self) -> str:
        flag = "RESOLVED" if self.resolved else "open"
        return (f"#{self.number:<3} P{self.priority} {PRIORITY_NAME[self.priority]:<8} "
                f"{self.created:%d-%b %H:%M}  {self.user:<7} {self.category:<9} {flag:<8} {self.summary}")


# ---- 30 test tickets (also saved to tickets.csv) --------------------------
# number, user, summary, category, priority, created, resolved
ROWS = [
    (101, "asha",   "Cannot log in to VPN",          "Network",  3, "2026-10-12 09:05", 0),
    (102, "ravi",   "Laptop battery drains fast",    "Hardware", 2, "2026-10-12 09:20", 0),
    (103, "meena",  "Email not syncing on phone",    "Email",    2, "2026-10-12 09:45", 1),
    (104, "karthik","Printer on floor 3 offline",    "Hardware", 1, "2026-10-12 10:00", 0),
    (105, "asha",   "cannot log in to vpn",          "Network",  3, "2026-10-12 10:10", 0),   # dup of 101
    (106, "divya",  "Server room AC alarm",          "Facility", 4, "2026-10-12 10:15", 0),
    (107, "suresh", "Software licence expired",      "Software", 3, "2026-10-12 10:30", 1),
    (108, "nila",   "Password reset request",        "Access",   2, "2026-10-12 10:35", 1),
    (109, "ravi",   "Laptop battery drains  fast",   "Hardware", 2, "2026-10-12 10:50", 0),   # dup of 102
    (110, "farah",  "Cannot open shared drive",      "Access",   3, "2026-10-12 11:00", 0),
    (111, "meena",  "Teams audio crackling",         "Software", 1, "2026-10-12 11:05", 0),
    (112, "arjun",  "Production DB timeout",         "Software", 4, "2026-10-12 11:10", 0),
    (113, "divya",  "New joiner laptop setup",       "Hardware", 2, "2026-10-12 11:20", 1),
    (114, "karthik","Printer on floor 3 offline",    "Hardware", 1, "2026-10-12 11:40", 0),   # dup of 104
    (115, "asha",   "Request second monitor",        "Hardware", 1, "2026-10-12 12:00", 0),
    (116, "suresh", "VPN drops every 10 minutes",    "Network",  3, "2026-10-12 12:05", 0),
    (117, "nila",   "Wi-Fi weak in meeting room 2",  "Network",  2, "2026-10-12 12:15", 0),
    (118, "arjun",  "Production DB timeout",         "Software", 4, "2026-10-12 12:20", 0),   # dup of 112
    (119, "ravi",   "Phishing email reported",       "Email",    4, "2026-10-12 12:30", 1),
    (120, "farah",  "Cannot open shared drive",      "Access",   3, "2026-10-12 12:45", 0),   # dup of 110
    (121, "meena",  "Excel keeps crashing",          "Software", 2, "2026-10-12 13:00", 0),
    (122, "divya",  "Badge reader not working",      "Facility", 3, "2026-10-12 13:10", 0),
    (123, "karthik","Mouse double-click issue",      "Hardware", 1, "2026-10-12 13:20", 1),
    (124, "nila",   "Shared mailbox access",         "Email",    2, "2026-10-12 13:35", 0),
    (125, "asha",   "Blue screen on startup",        "Hardware", 4, "2026-10-12 13:40", 0),
    (126, "suresh", "Backup job failed",             "Software", 3, "2026-10-12 14:00", 0),
    (127, "arjun",  "Install Python 3.12",           "Software", 1, "2026-10-12 14:10", 1),
    (128, "farah",  "Calendar invites missing",      "Email",    2, "2026-10-12 14:15", 0),
    (129, "ravi",   "Backup job failed",             "Software", 3, "2026-10-12 14:20", 0),   # same summary, DIFFERENT user
    (130, "meena",  "Teams audio crackling",         "Software", 1, "2026-10-12 14:30", 0),   # dup of 111
]


def load_tickets() -> list[Ticket]:
    return [Ticket(n, u, s, c, p, datetime.strptime(d, "%Y-%m-%d %H:%M"), bool(r))
            for n, u, s, c, p, d, r in ROWS]


def save_csv(path: Path) -> None:
    with path.open("w", newline="", encoding="utf-8") as fh:
        w = csv.writer(fh)
        w.writerow(["number", "user", "summary", "category", "priority", "created", "resolved"])
        w.writerows(ROWS)


# ---- Task 1: de-duplicate with a set, keep the earliest ------------------
def dedupe_keep_earliest(tickets: Iterable[Ticket]) -> tuple[list[Ticket], list[Ticket]]:
    seen: set[tuple[str, str]] = set()
    kept: list[Ticket] = []
    dropped: list[Ticket] = []
    # earliest first (by created, then number) so the first one we meet is the one to keep
    for t in sorted(tickets, key=attrgetter("created", "number")):
        if t.dedup_key in seen:
            dropped.append(t)
        else:
            seen.add(t.dedup_key)
            kept.append(t)
    return kept, dropped


# ---- Task 2: sorting -------------------------------------------------------
def sort_with_key_function(tickets: list[Ticket]) -> list[Ticket]:
    """Single pass: key function; priority negated for 'descending'."""
    return sorted(tickets, key=lambda t: (-t.priority, t.created, t.number))


def sort_with_attrgetter(tickets: list[Ticket]) -> list[Ticket]:
    """attrgetter version using Python's stable sort: least significant key first."""
    result = sorted(tickets, key=attrgetter("number"))
    result.sort(key=attrgetter("created"))
    result.sort(key=attrgetter("priority"), reverse=True)  # reverse keeps stability
    return result


# ---- Task 3: heapq work queue ---------------------------------------------
class TicketQueue:
    """Min-heap of (-priority, created, number, ticket).
    Highest priority pops first; ties -> older ticket; still tied -> lower number.
    The unique ticket number guarantees the Ticket objects themselves are never compared."""

    def __init__(self) -> None:
        self._heap: list[tuple[int, datetime, int, Ticket]] = []

    def push(self, t: Ticket) -> None:
        heapq.heappush(self._heap, (-t.priority, t.created, t.number, t))

    def pop(self) -> Ticket:
        return heapq.heappop(self._heap)[-1]

    def __len__(self) -> int:
        return len(self._heap)


# ---- Task 5: custom iterator ----------------------------------------------
class UnresolvedTickets:
    """Iterable whose iterator yields only unresolved tickets (__iter__ + __next__)."""

    def __init__(self, tickets: list[Ticket]) -> None:
        self._tickets = tickets

    def __iter__(self) -> "UnresolvedIterator":
        return UnresolvedIterator(self._tickets)


class UnresolvedIterator(Iterator[Ticket]):
    def __init__(self, tickets: list[Ticket]) -> None:
        self._tickets = tickets
        self._pos = 0

    def __iter__(self) -> "UnresolvedIterator":
        return self

    def __next__(self) -> Ticket:
        while self._pos < len(self._tickets):
            t = self._tickets[self._pos]
            self._pos += 1
            if not t.resolved:
                return t
        raise StopIteration


if __name__ == "__main__":
    here = Path(__file__).parent
    save_csv(here / "tickets.csv")
    tickets = load_tickets()

    banner(f"TEST DATA - {len(tickets)} tickets (also in tickets.csv)")
    for t in tickets:
        print(t.line())

    banner("TASK 1 - Remove duplicates (same user + summary), keep earliest")
    kept, dropped = dedupe_keep_earliest(tickets)
    print(f"Before: {len(tickets)}   After: {len(kept)}   Removed: {len(dropped)}")
    print("Removed duplicates:")
    for t in dropped:
        print("  ", t.line())
    print("(#129 'Backup job failed' by ravi is kept: same summary as #126 but a different user.)")

    banner("TASK 2 - Sort: priority desc, created asc, number asc")
    by_key = sort_with_key_function(kept)
    by_attr = sort_with_attrgetter(kept)
    print("key-function result == attrgetter result:", by_key == by_attr)
    for t in by_key:
        print("  ", t.line())

    banner("TASK 3 - heapq work queue (highest priority first, ties handled)")
    q = TicketQueue()
    for t in kept:
        if not t.resolved:  # resolved tickets need no work
            q.push(t)
    print(f"Queue size: {len(q)} open tickets ({len(kept) - len(q)} resolved ones excluded).  Serving order:")
    order = []
    while len(q):
        t = q.pop()
        order.append(t)
        print(f"  serve #{t.number:<3} P{t.priority} {t.created:%H:%M} {t.summary}")
    print("Heap order identical to the sorted order of open tickets:",
          order == [t for t in by_key if not t.resolved])
    # tie demo: same priority AND same created time -> lower ticket number first
    tie_time = datetime(2026, 10, 13, 8, 0)
    tq = TicketQueue()
    tq.push(Ticket(902, "x", "tie B", "Misc", 3, tie_time))
    tq.push(Ticket(901, "y", "tie A", "Misc", 3, tie_time))
    print("Tie demo (same priority and time) -> first served:", f"#{tq.pop().number}", "(lower number wins)")

    banner("TASK 4 - Counter and defaultdict reports")
    per_cat = Counter(t.category for t in kept)
    print("Tickets per category (Counter):")
    for cat, n in per_cat.most_common():
        print(f"  {cat:<10}{n}")
    per_user: defaultdict[str, list[int]] = defaultdict(list)
    for t in kept:
        per_user[t.user].append(t.number)
    print("\nTickets per user (defaultdict(list)):")
    for user in sorted(per_user, key=lambda u: (-len(per_user[u]), u)):
        print(f"  {user:<8}{len(per_user[user])}  {per_user[user]}")
    cat_user: defaultdict[str, Counter[str]] = defaultdict(Counter)
    for t in kept:
        cat_user[t.category][t.user] += 1
    print("\nCategory -> user counts (defaultdict(Counter)):")
    for cat in sorted(cat_user):
        print(f"  {cat:<10}{dict(cat_user[cat])}")

    banner("TASK 5 - Custom iterator: only unresolved tickets")
    unresolved = UnresolvedTickets(by_key)
    print("Unresolved tickets (via for-loop):")
    count = 0
    for t in unresolved:
        count += 1
        print("  ", t.line())
    print(f"Count: {count}; resolved skipped: {len(by_key) - count}")
    it = iter(unresolved)
    print("Manual next():", next(it).number, next(it).number, "...")
    print("Can be iterated again (fresh iterator each time):", len(list(unresolved)) == count)
