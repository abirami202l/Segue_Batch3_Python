"""Day 13 - Set 2: Invoice Text Formatter."""
from __future__ import annotations

import io
import random
import timeit
from dataclasses import dataclass, field
from decimal import Decimal
from typing import Final, Protocol

TAX_RATE: Final = Decimal("0.18")  # Task 4: constant GST rate, must never be reassigned
CURRENCY: Final = "₹"


def banner(title: str) -> None:
    print(f"\n{'=' * 66}\n{title}\n{'=' * 66}")


# --------------------------------------------------------------------------
# Domain classes - Task 3 (__str__ vs __repr__)
# --------------------------------------------------------------------------
@dataclass
class InvoiceLine:
    sku: str
    description: str
    qty: int
    unit_price: Decimal

    @property
    def amount(self) -> Decimal:
        return self.qty * self.unit_price

    def __repr__(self) -> str:
        return (f"InvoiceLine(sku={self.sku!r}, description={self.description!r}, "
                f"qty={self.qty}, unit_price=Decimal({str(self.unit_price)!r}))")

    def __str__(self) -> str:
        return (f"{self.sku:<8}{self.description:<24.24}{self.qty:>5}"
                f"  {CURRENCY}{self.unit_price:>10,.2f}  {CURRENCY}{self.amount:>12,.2f}")


# Task 2: triple-quoted template
INVOICE_TEMPLATE = """\
{title:^66}
{rule}
Invoice No : {number}
Customer   : {customer}
Date       : {date}
{rule}
{header}
{rule}
{body}
{rule}
{subtotal_label:<46}{subtotal:>20}
{tax_label:<46}{tax:>20}
{total_label:<46}{total:>20}
{rule}
"""


@dataclass
class Invoice:
    number: str
    customer: str
    date: str
    lines: list[InvoiceLine] = field(default_factory=list)

    @property
    def subtotal(self) -> Decimal:
        return sum((ln.amount for ln in self.lines), Decimal("0"))

    @property
    def tax(self) -> Decimal:
        return (self.subtotal * TAX_RATE).quantize(Decimal("0.01"))

    @property
    def total(self) -> Decimal:
        return self.subtotal + self.tax

    def __repr__(self) -> str:
        return (f"Invoice(number={self.number!r}, customer={self.customer!r}, "
                f"date={self.date!r}, lines=<{len(self.lines)} lines>)")

    def __str__(self) -> str:
        rule = "-" * 66
        header = f"{'SKU':<8}{'Description':<24}{'Qty':>5}{'Unit Price':>13}{'Amount':>15}"
        body = "\n".join(str(ln) for ln in self.lines)
        money = lambda d: f"{CURRENCY}{d:>,.2f}"  # noqa: E731
        return INVOICE_TEMPLATE.format(
            title=f"TAX INVOICE  #{self.number}",
            rule=rule, number=self.number, customer=self.customer, date=self.date,
            header=header, body=body,
            subtotal_label="Subtotal", subtotal=money(self.subtotal),
            tax_label=f"GST @ {TAX_RATE * 100:.0f}%", tax=money(self.tax),
            total_label="TOTAL", total=money(self.total),
        )


def make_lines(n: int, seed: int = 42) -> list[InvoiceLine]:
    rnd = random.Random(seed)
    return [
        InvoiceLine(f"SKU{i:04d}", f"Product item number {i}", rnd.randint(1, 20),
                    Decimal(rnd.randint(50, 250_000)) / 100)
        for i in range(1, n + 1)
    ]


# --------------------------------------------------------------------------
# Task 1 - += vs join vs StringIO
# --------------------------------------------------------------------------
def build_concat(lines: list[InvoiceLine]) -> str:
    out = ""
    for ln in lines:
        out += str(ln) + "\n"
    return out


def build_join(lines: list[InvoiceLine]) -> str:
    return "\n".join(str(ln) for ln in lines) + "\n"


def build_stringio(lines: list[InvoiceLine]) -> str:
    buf = io.StringIO()
    for ln in lines:
        buf.write(str(ln))
        buf.write("\n")
    return buf.getvalue()


def timing_table(n: int, repeat: int = 7, number: int = 20) -> str:
    lines = make_lines(n)
    for fn in (build_concat, build_join, build_stringio):  # sanity: identical output
        assert fn(lines) == build_concat(lines)
    rows = []
    for fn in (build_concat, build_join, build_stringio):
        best = min(timeit.repeat(lambda: fn(lines), repeat=repeat, number=number)) / number
        rows.append((fn.__name__, best * 1000))
    base = rows[0][1]
    out = [f"{n:,} line items (best of {repeat} runs x {number} loops)",
           f"{'Method':<18}{'Time (ms)':>12}{'Relative to +=':>18}",
           "-" * 48]
    for name, ms in rows:
        out.append(f"{name:<18}{ms:>12.3f}{base / ms:>17.2f}x")
    return "\n".join(out)


# --------------------------------------------------------------------------
# Task 5 - Protocol Printable, two unrelated classes
# --------------------------------------------------------------------------
class Printable(Protocol):
    def to_text(self) -> str: ...


class Receipt:
    def __init__(self, shop: str, amount: Decimal) -> None:
        self.shop, self.amount = shop, amount

    def to_text(self) -> str:
        return f"Receipt from {self.shop}: {CURRENCY}{self.amount:,.2f}"


class Employee:  # completely unrelated to Receipt
    def __init__(self, name: str, grade: str) -> None:
        self.name, self.grade = name, grade

    def to_text(self) -> str:
        return f"Employee {self.name} (Grade {self.grade})"


def print_all(items: list[Printable]) -> None:
    for item in items:
        print("  ", item.to_text())


# --------------------------------------------------------------------------
if __name__ == "__main__":
    # Task 1
    banner("TASK 1 - Timing table: += vs ''.join() vs io.StringIO")
    print(timing_table(1_000))
    print()
    print(timing_table(100_000, repeat=3, number=1))
    print("\nNote: CPython often optimises `s += t` in place when the string has a single")
    print("reference, so += can look as fast as join here. That is an implementation detail,")
    print("not a language guarantee: on PyPy/Jython, or when another reference to the string")
    print("exists, += copies the whole string each time (O(n^2)). join()/StringIO are the")
    print("portable, predictable choice. Always measure on your own interpreter.")

    # Task 2 + 3
    inv = Invoice("INV-2026-0142", "Asha Rao Pvt Ltd", "2026-10-14", [
        InvoiceLine("SKU0001", "Mechanical keyboard", 3, Decimal("4599.00")),
        InvoiceLine("SKU0002", "27-inch monitor", 2, Decimal("18750.50")),
        InvoiceLine("SKU0003", "USB-C docking station with extra long cable", 1, Decimal("9999.99")),
        InvoiceLine("SKU0004", "Laptop stand", 10, Decimal("1250.00")),
    ])
    banner("TASKS 2 & 3 - Sample invoice (f-strings, template, __str__)")
    print(inv)

    banner("TASK 3 - Where __str__ and __repr__ are used")
    print("print(inv)      -> __str__  (see above)")
    print("repr(inv)       ->", repr(inv))
    print("f'{inv.lines[0]}'   (f-string / format / str()) ->", f"{inv.lines[0]}")
    print("f'{inv.lines[0]!r}' (explicit !r)                ->", f"{inv.lines[0]!r}")
    print("[inv.lines[0]]  (list display uses __repr__ of items) ->", [inv.lines[0]])
    print("{'k': inv}      (dict display uses __repr__)          ->", {"k": inv})

    # Task 4 (runtime side; static side is in final_demo.py)
    banner("TASK 4 - typing.Final")
    print("TAX_RATE =", TAX_RATE, "(declared Final). Runtime does NOT stop reassignment;")
    print("the type checker does. Run:  mypy final_demo.py   (see final_demo_mypy_output.txt)")

    # Task 5
    banner("TASK 5 - Protocol Printable with two unrelated classes")
    print("Receipt and Employee share no base class:", Receipt.__mro__, Employee.__mro__)
    print_all([Receipt("Chennai Mart", Decimal("1234567.5")), Employee("Asha Rao", "A2")])
