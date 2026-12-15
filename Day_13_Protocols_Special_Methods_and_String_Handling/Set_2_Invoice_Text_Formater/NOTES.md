# Set 2 – Invoice Text Formatter: Notes

## Timing table (Task 1)

Best-of-N timings on the machine used to generate `sample_output.txt`; absolute numbers will differ on yours.

| Method | 1,000 lines (ms) | 100,000 lines (ms) |
|---|---|---|
| `+=` in a loop | 1.436 | 113.740 |
| `"\n".join(...)` | 1.093 | 126.890 |
| `io.StringIO` | 1.154 | 115.584 |

At 1,000 lines the three approaches are all around a millisecond. Most of the time goes into `str(line)` formatting, not concatenation. CPython can optimise `s += t` in place when the string has only one reference, which is why `+=` stays competitive here. That optimisation is an implementation detail, not a language guarantee: on other interpreters, or when a second reference exists, `+=` copies the whole string on every iteration and grows quadratically. `join()` and `StringIO` are the portable choices, and `StringIO` is handy when output is produced piece by piece.

## `__str__` vs `__repr__` (Task 3)

`__str__` is the readable, user-facing form. It is used by `print()`, `str()`, `format()` and f-strings (`f"{inv}"`), so here it produces the aligned invoice text. `__repr__` is the unambiguous, developer-facing form, used by `repr()`, the interactive prompt, debuggers and logs, and, importantly, when an object is shown inside a container (`[line]`, `{'k': inv}`). If only one is defined, define `__repr__`, because `str()` falls back to it. `Invoice.__repr__` deliberately summarises lines as `<4 lines>` to stay short, while `InvoiceLine.__repr__` could rebuild the object.

## `typing.Final` (Task 4)

`TAX_RATE: Final = Decimal("0.18")` tells the type checker that the name must never be rebound. Python itself does not enforce it: `final_demo.py` runs happily and prints the new value. Running `mypy final_demo.py` reports:

```
final_demo.py:7: error: Cannot assign to final name "TAX_RATE"  [misc]
final_demo.py:14: error: Cannot assign to final attribute "MAX_LINES"  [misc]
Found 2 errors in 1 file (checked 1 source file)
```

Note that `Final` guards against rebinding, not mutation of a mutable object; `Decimal` is immutable, which makes it a good fit for a tax rate.

## Protocol `Printable` (Task 5)

`Receipt` and `Employee` share no base class, yet both are accepted by `print_all(list[Printable])` because each has a `to_text() -> str` method. This is structural ("duck") typing checked statically.
