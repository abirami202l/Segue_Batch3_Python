"""Day 13 - Set 3: Attendance Report Generator."""
from __future__ import annotations

import re
from collections import defaultdict
from dataclasses import FrozenInstanceError, dataclass
from datetime import date


def banner(title: str) -> None:
    print(f"\n{'=' * 64}\n{title}\n{'=' * 64}")


# --------------------------------------------------------------------------
# Task 1 + 5 - Learner and Course (value equality, hashable, usable as keys)
# --------------------------------------------------------------------------
class Learner:
    _ID_PATTERN = re.compile(r"L\d{3,}")

    def __init__(self, learner_id: str, name: str) -> None:
        if not self.is_valid_id(learner_id):
            raise ValueError(f"Invalid learner id: {learner_id!r}")
        self.learner_id = learner_id.strip().upper()
        self.name = name.strip()

    # Task 5: staticmethod validator - needs neither the instance nor the class state
    @staticmethod
    def is_valid_id(learner_id: str) -> bool:
        return bool(Learner._ID_PATTERN.fullmatch(learner_id.strip().upper()))

    # Task 5: classmethod alternative constructor
    @classmethod
    def from_dict(cls, data: dict[str, str]) -> "Learner":
        try:
            return cls(data["id"], data["name"])
        except KeyError as missing:
            raise ValueError(f"Missing key {missing} in {data!r}") from None

    def __eq__(self, other: object) -> bool:
        if not isinstance(other, Learner):
            return NotImplemented
        return self.learner_id == other.learner_id  # identity = ID only

    def __hash__(self) -> int:
        return hash(self.learner_id)

    def __repr__(self) -> str:
        return f"Learner(learner_id={self.learner_id!r}, name={self.name!r})"

    def __str__(self) -> str:
        return f"{self.name} ({self.learner_id})"


class Course:
    def __init__(self, code: str, title: str) -> None:
        self.code = code.strip().upper()
        self.title = title.strip()

    def __eq__(self, other: object) -> bool:
        if not isinstance(other, Course):
            return NotImplemented
        return self.code == other.code

    def __hash__(self) -> int:
        return hash(self.code)

    def __repr__(self) -> str:
        return f"Course(code={self.code!r}, title={self.title!r})"

    def __str__(self) -> str:
        return f"{self.code} - {self.title}"


def demo_task1() -> None:
    banner("TASK 1 - Learner / Course as dictionary keys")
    asha1 = Learner("L101", "Asha")
    asha2 = Learner(" l101 ", "Asha Kumari")  # same learner, messy input
    ravi = Learner("L102", "Ravi")
    py, py_dup = Course("PY101", "Python Foundations"), Course("py101", "Python Foundations (copy)")

    print("asha1 == asha2 :", asha1 == asha2, "| hash equal:", hash(asha1) == hash(asha2))
    print("asha1 == ravi  :", asha1 == ravi)
    print("py == py_dup   :", py == py_dup)

    enrolment: dict[Learner, list[Course]] = {asha1: [py], ravi: []}
    enrolment[asha2].append(Course("SQL201", "SQL Basics"))  # lands on asha1's entry
    print("\nDict keyed by Learner (asha2 finds asha1's entry):")
    for learner, courses in enrolment.items():
        print(f"  {learner!s:<16} -> {[str(c) for c in courses]}")
    print("len(enrolment) =", len(enrolment), "(2, not 3)")

    seats: dict[Course, int] = {py: 30}
    seats[py_dup] = seats.get(py_dup, 0) + 5
    print("Dict keyed by Course (py_dup updates py's entry):", {str(k): v for k, v in seats.items()})


# --------------------------------------------------------------------------
# Task 4 - immutable AttendanceRecord
# --------------------------------------------------------------------------
@dataclass(frozen=True)
class AttendanceRecord:
    learner_id: str
    name: str
    day: date
    status: str  # 'P' present / 'A' absent


def demo_task4() -> None:
    banner("TASK 4 - @dataclass(frozen=True) AttendanceRecord")
    rec = AttendanceRecord("L101", "Asha", date(2024, 3, 1), "P")
    print("record        :", rec)
    try:
        rec.status = "A"  # type: ignore[misc]
    except FrozenInstanceError as exc:
        print("rec.status = 'A'  -> FrozenInstanceError:", exc)
    try:
        del rec.name
    except FrozenInstanceError as exc:
        print("del rec.name      -> FrozenInstanceError:", exc)
    print("hashable      :", isinstance(hash(rec), int), "| usable in a set:", len({rec, rec}) == 1)
    print("unchanged     :", rec)


# --------------------------------------------------------------------------
# Task 3 - parse / validate 'L101|Asha|2024-03-01|P'
# --------------------------------------------------------------------------
def parse_line(line: str) -> AttendanceRecord:
    """Parse one line or raise ValueError with a precise reason."""
    parts = [p.strip() for p in line.strip().split("|")]
    if len(parts) != 4:
        raise ValueError(f"expected 4 fields separated by '|', got {len(parts)}")
    lid, name, day_s, status = parts
    if not Learner.is_valid_id(lid):
        raise ValueError(f"bad learner id {lid!r} (expected like L101)")
    if not name or not name.replace(" ", "").isalpha():
        raise ValueError(f"bad name {name!r} (letters only, non-empty)")
    try:
        day = date.fromisoformat(day_s)
    except ValueError:
        raise ValueError(f"bad date {day_s!r} (expected YYYY-MM-DD)") from None
    status = status.upper()
    if status not in {"P", "A"}:
        raise ValueError(f"bad status {status!r} (expected P or A)")
    return AttendanceRecord(lid.upper(), name.title(), day, status)


RAW_LINES = [
    "L101|Asha|2024-03-01|P",
    "L102|Ravi|2024-03-01|P",
    "L103|Meena|2024-03-01|A",
    "L101|Asha|2024-03-02|P",
    "L102|Ravi|2024-03-02|A",
    "L103|Meena|2024-03-02|P",
    "L101|Asha|2024-03-03|A",
    "L102|Ravi|2024-03-03|P",
    "L103|Meena|2024-03-03|P",
    "L10|Karan|2024-03-01|P",          # bad id
    "L104|Divya|2024-13-01|P",         # bad date
    "L105|Suresh|2024-03-01",          # missing field
    "L106|Nila|2024-03-01|X",          # bad status
    "L107||2024-03-01|P",              # empty name
    "  l108 | Farah |2024-03-01| p ",  # messy but valid
]


def demo_task3() -> list[AttendanceRecord]:
    banner("TASK 3 - Parse and validate lines")
    good: list[AttendanceRecord] = []
    bad: list[tuple[int, str, str]] = []
    for n, line in enumerate(RAW_LINES, start=1):
        try:
            good.append(parse_line(line))
        except ValueError as exc:
            bad.append((n, line, str(exc)))
    print(f"Parsed OK: {len(good)}   Malformed: {len(bad)}\n")
    print("Malformed line report:")
    for n, line, why in bad:
        print(f"  line {n:>2}: {line!r:<32} -> {why}")
    return good


# --------------------------------------------------------------------------
# Task 2 - text report using ljust / rjust / center / format
# --------------------------------------------------------------------------
def build_report(records: list[AttendanceRecord], width: int = 56) -> str:
    stats: dict[str, dict[str, int | str]] = defaultdict(lambda: {"name": "", "p": 0, "t": 0})
    for r in records:
        s = stats[r.learner_id]
        s["name"] = r.name
        s["t"] = int(s["t"]) + 1
        if r.status == "P":
            s["p"] = int(s["p"]) + 1

    lines = [
        "=" * width,
        "TRAINING ATTENDANCE REPORT".center(width),
        "Python Track - Batch Segue 2026".center(width),
        "=" * width,
        "ID".ljust(8) + "Learner".ljust(16) + "Present".rjust(9) + "Total".rjust(8) + "Attend %".rjust(11),
        "-" * width,
    ]
    for lid in sorted(stats):
        s = stats[lid]
        pct = int(s["p"]) / int(s["t"]) * 100
        lines.append(
            lid.ljust(8)
            + str(s["name"]).ljust(16)
            + str(s["p"]).rjust(9)
            + str(s["t"]).rjust(8)
            + "{:>10.1f}%".format(pct)  # str.format with percentage-style value
        )
    total_p = sum(int(s["p"]) for s in stats.values())
    total_t = sum(int(s["t"]) for s in stats.values())
    lines += [
        "-" * width,
        "OVERALL".ljust(24) + str(total_p).rjust(9) + str(total_t).rjust(8) + f"{total_p / total_t * 100:>10.1f}%",
        "=" * width,
    ]
    return "\n".join(lines)


def demo_task2(records: list[AttendanceRecord]) -> None:
    banner("TASK 2 - Attendance report (center / ljust / rjust / format)")
    print(build_report(records))


def demo_task5() -> None:
    banner("TASK 5 - staticmethod validator and classmethod from_dict")
    for lid in ("L101", "l205", "101", "LX12", "L1"):
        print(f"  Learner.is_valid_id({lid!r:7}) -> {Learner.is_valid_id(lid)}")
    print()
    for d in ({"id": "L110", "name": "Nila"}, {"id": "bad", "name": "Zed"}, {"name": "NoId"}):
        try:
            print("  from_dict ->", repr(Learner.from_dict(d)))
        except ValueError as exc:
            print("  from_dict ->", f"ValueError: {exc}")


if __name__ == "__main__":
    demo_task1()
    records = demo_task3()
    demo_task2(records)
    demo_task4()
    demo_task5()
