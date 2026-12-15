"""Day 14 - Set 3: Course Waitlist."""
from __future__ import annotations

import heapq
import itertools
from collections import defaultdict
from dataclasses import dataclass
from datetime import datetime
from functools import cmp_to_key, total_ordering
from typing import Iterable, Iterator


def banner(title: str) -> None:
    print(f"\n{'=' * 72}\n{title}\n{'=' * 72}")


# Task 5: mandatory prerequisites held in an immutable, hashable frozenset
MANDATORY_PREREQS: frozenset[str] = frozenset({"ORIENT", "BASICS"})
SEATS = {"PY101": 4, "SQL201": 3}


@dataclass(frozen=True)
class Registration:
    name: str
    course: str
    score: int
    seniority: int                 # years of experience; higher = more senior
    registered: datetime
    completed: frozenset[str] = frozenset()

    @property
    def key(self) -> tuple[str, str]:  # identity used for duplicate detection
        return (self.name.strip().lower(), self.course)

    def __str__(self) -> str:
        return f"{self.name:<8} {self.course:<7} score={self.score:<3} senior={self.seniority}y reg={self.registered:%H:%M}"


def at(hhmm: str) -> datetime:
    return datetime.strptime(f"2026-10-14 {hhmm}", "%Y-%m-%d %H:%M")


BOTH = frozenset({"ORIENT", "BASICS"})
RAW = [  # name, course, score, seniority, registered, completed
    ("Asha",    "PY101",  88, 3, "09:00", BOTH),
    ("Ravi",    "PY101",  76, 5, "09:05", BOTH | {"SQL"}),
    ("Meena",   "PY101",  91, 1, "09:10", BOTH),
    ("Karthik", "PY101",  67, 5, "09:15", BOTH),
    ("Divya",   "PY101",  82, 2, "09:20", BOTH),
    ("Asha",    "PY101",  88, 3, "09:25", BOTH),            # duplicate
    ("Suresh",  "PY101",  73, 4, "09:30", frozenset({"ORIENT"})),   # missing BASICS
    ("Nila",    "PY101",  95, 5, "09:35", BOTH),
    ("Farah",   "PY101",  79, 3, "09:40", BOTH),
    ("Ravi",    "PY101",  76, 5, "09:45", BOTH | {"SQL"}),  # duplicate
    ("Arjun",   "SQL201", 85, 2, "09:50", BOTH),
    ("Asha",    "SQL201", 88, 3, "09:55", BOTH),
    ("Divya",   "SQL201", 82, 2, "10:00", BOTH),
    ("Meena",   "SQL201", 91, 1, "10:05", BOTH),
    ("Karthik", "SQL201", 67, 5, "10:10", BOTH),
    ("Nila",    "SQL201", 95, 5, "10:15", BOTH),
    ("Arjun",   "SQL201", 85, 2, "10:20", BOTH),            # duplicate
    ("Imran",   "SQL201", 70, 4, "10:25", frozenset()),     # missing both
]
REGS = [Registration(n, c, s, y, at(t), done) for n, c, s, y, t, done in RAW]


# ---- Task 2: duplicates via a set -----------------------------------------
def remove_duplicates(regs: Iterable[Registration]) -> tuple[list[Registration], int]:
    seen: set[tuple[str, str]] = set()
    unique: list[Registration] = []
    removed = 0
    for r in sorted(regs, key=lambda r: r.registered):  # earliest registration wins
        if r.key in seen:
            removed += 1
        else:
            seen.add(r.key)
            unique.append(r)
    return unique, removed


# ---- Task 5: eligibility with set operations ------------------------------
def missing_prereqs(r: Registration) -> frozenset[str]:
    return MANDATORY_PREREQS - r.completed          # set difference


def is_eligible(r: Registration) -> bool:
    return MANDATORY_PREREQS <= r.completed         # subset test (same as issubset)


# ---- Task 1: heapq waitlist ------------------------------------------------
class CourseWaitlist:
    """Heap key = (-seniority, registered, seq). Most senior first; for equal
    seniority the EARLIER registration first; seq breaks exact ties so the
    Registration objects themselves are never compared."""

    def __init__(self, course: str, seats: int) -> None:
        self.course, self.seats = course, seats
        self.enrolled: list[Registration] = []
        self._heap: list[tuple[int, datetime, int, Registration]] = []
        self._seq = itertools.count()

    def register(self, r: Registration) -> None:
        heapq.heappush(self._heap, (-r.seniority, r.registered, next(self._seq), r))

    def fill_seats(self) -> None:
        while len(self.enrolled) < self.seats and self._heap:
            self.enrolled.append(heapq.heappop(self._heap)[-1])

    def cancel(self, name: str) -> Registration | None:
        """Free a seat and promote the best waiting learner."""
        for r in self.enrolled:
            if r.name == name:
                self.enrolled.remove(r)
                before = len(self.enrolled)
                self.fill_seats()
                return self.enrolled[-1] if len(self.enrolled) > before else None
        raise KeyError(f"{name} is not enrolled in {self.course}")

    def waiting(self) -> list[Registration]:  # non-destructive peek in promotion order
        return [item[-1] for item in sorted(self._heap)]


# ---- Task 3: sorting the roster -------------------------------------------
@total_ordering
class RosterEntry:
    """Comparator-style: the class defines its own ordering (course, score DESC, name)."""

    def __init__(self, r: Registration) -> None:
        self.r = r

    def _k(self) -> tuple[str, int, str]:
        return (self.r.course, -self.r.score, self.r.name)

    def __eq__(self, other: object) -> bool:
        return isinstance(other, RosterEntry) and self._k() == other._k()

    def __lt__(self, other: "RosterEntry") -> bool:
        return self._k() < other._k()

    __hash__ = None  # type: ignore[assignment]


def compare_old_style(a: Registration, b: Registration) -> int:
    """Classic cmp(a, b) -> negative / 0 / positive, used with functools.cmp_to_key."""
    if a.course != b.course:
        return -1 if a.course < b.course else 1
    if a.score != b.score:
        return -1 if a.score > b.score else 1     # higher score first
    return (a.name > b.name) - (a.name < b.name)


# ---- Task 4: generator-based lazy batches ---------------------------------
def learner_batches(learners: list[Registration], size: int) -> Iterator[list[Registration]]:
    for start in range(0, len(learners), size):
        print(f"      [generator] preparing batch starting at index {start} ...")
        yield learners[start:start + size]


if __name__ == "__main__":
    banner(f"SAMPLE DATA - {len(REGS)} registrations")
    for r in REGS:
        print("  ", r, "| done:", ",".join(sorted(r.completed)) or "-")

    banner("TASK 2 - Remove duplicate registrations (set)")
    unique, removed = remove_duplicates(REGS)
    print(f"Registrations received: {len(REGS)} | unique: {len(unique)} | duplicates removed: {removed}")

    banner("TASK 5 - frozenset prerequisites + set operations")
    print("Mandatory prerequisites:", sorted(MANDATORY_PREREQS), "| type:", type(MANDATORY_PREREQS).__name__)
    try:
        MANDATORY_PREREQS.add("EXTRA")  # type: ignore[attr-defined]
    except AttributeError as exc:
        print("Try to modify it ->", f"AttributeError: {exc}")
    eligible: list[Registration] = []
    for r in unique:
        miss = missing_prereqs(r)
        if is_eligible(r):
            eligible.append(r)
        else:
            print(f"  NOT ELIGIBLE: {r.name:<7} {r.course:<7} completed={sorted(r.completed)} missing={sorted(miss)}")
    print(f"Eligible: {len(eligible)} of {len(unique)}")
    print("Example: BASICS in ORIENT|BASICS? ", "BASICS" in MANDATORY_PREREQS,
          "| prereqs & {'ORIENT','SQL'} =", sorted(MANDATORY_PREREQS & {"ORIENT", "SQL"}))

    banner("TASK 1 - heapq waitlist (senior first, then earlier registration)")
    lists = {c: CourseWaitlist(c, n) for c, n in SEATS.items()}
    for r in eligible:
        lists[r.course].register(r)
    for wl in lists.values():
        wl.fill_seats()
        print(f"\n{wl.course} ({wl.seats} seats)")
        print("  ENROLLED:")
        for r in wl.enrolled:
            print("    ", r)
        print("  WAITLIST (promotion order):")
        for i, r in enumerate(wl.waiting(), 1):
            print(f"    {i}. {r}")
    print("\n-- Cancellations --")
    for course, who in (("PY101", "Ravi"), ("SQL201", "Nila")):
        promoted = lists[course].cancel(who)
        print(f"  {who} cancels {course} -> promoted: {promoted.name if promoted else 'nobody'}"
              f" (seniority {promoted.seniority}y, reg {promoted.registered:%H:%M})" if promoted else
              f"  {who} cancels {course} -> nobody waiting")

    roster = [r for wl in lists.values() for r in wl.enrolled]

    banner("TASK 3 - Roster sorted by course, score (high first), name")
    by_key = sorted(roster, key=lambda r: (r.course, -r.score, r.name))
    by_total_ordering = [e.r for e in sorted(RosterEntry(r) for r in roster)]
    by_cmp = sorted(roster, key=cmp_to_key(compare_old_style))
    for r in by_key:
        print("  ", r)
    print("\nkey function == total_ordering class:", by_key == by_total_ordering)
    print("key function == cmp_to_key comparator:", by_key == by_cmp)
    e1, e2 = RosterEntry(by_key[0]), RosterEntry(by_key[1])
    print(f"{by_key[0].name} < {by_key[1].name}: {e1 < e2} | <=: {e1 <= e2} | >: {e1 > e2} | >=: {e1 >= e2}")

    banner("TASK 4 - Generator: lazily yield learners one batch at a time")
    gen = learner_batches(by_key, 3)
    print("Generator created. Nothing has run yet:", gen)
    for n, batch in enumerate(gen, 1):
        print(f"   batch {n}: {[r.name for r in batch]}")
    print("Exhausted ->", end=" ")
    try:
        next(gen)
    except StopIteration:
        print("StopIteration")
    print("Memory idea: only one batch is built at a time, so this works for very large rosters.")
