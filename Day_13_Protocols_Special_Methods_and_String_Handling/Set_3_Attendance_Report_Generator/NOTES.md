# Set 3 – Attendance Report Generator: Notes

## String immutability

A Python `str` can never be modified after creation. Methods such as `strip()`, `replace()`, `upper()` and `ljust()` return new strings and leave the original untouched, and item assignment (`s[0] = "X"`) raises `TypeError`. Even `s += "!"` does not change the old object; it rebinds the name to a new one. Immutability is what makes strings safe to share, hash and use as dictionary keys, and it is why the report builder collects pieces and joins them rather than editing one string repeatedly. In this report, `center`, `ljust` and `rjust` each produce a fresh padded string, and the finished report is assembled with a single `"\n".join(...)`.

## Dunder methods

Dunder ("double underscore") methods let our classes plug into Python's built-in syntax and protocols. `__eq__` and `__hash__` make `Learner` and `Course` behave as values, so two objects with the same learner ID are the same dictionary key (the demo shows a messy `" l101 "` landing on the existing `L101` entry). `__repr__` and `__str__` control debugging and display output. Python calls these implicitly (`==`, `hash()`, `print()`), and we should keep related ones consistent: equal objects must have equal hashes.

## Immutable record

`AttendanceRecord` is a `@dataclass(frozen=True)`. Assigning to or deleting a field raises `FrozenInstanceError`, and because frozen dataclasses with `eq=True` generate `__hash__`, records can be stored in sets, giving an audit-friendly record that cannot be altered after it is parsed.

## Validation and parsing

`Learner.is_valid_id` is a `@staticmethod` (pure validation, no `self`/`cls`), and `Learner.from_dict` is a `@classmethod` alternative constructor. `parse_line` splits on `|`, strips every field and reports a specific reason for each malformed line: wrong field count, bad ID, bad name, impossible date (`2024-13-01`) or unknown status.
