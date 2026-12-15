"""Day 14 - Set 2: Retail Inventory Manager."""
from __future__ import annotations

from collections import deque
from dataclasses import dataclass, field
from functools import total_ordering
from typing import Callable, Generic, Iterator, TypeVar


def banner(title: str) -> None:
    print(f"\n{'=' * 70}\n{title}\n{'=' * 70}")


# --------------------------------------------------------------------------
# Domain classes
# --------------------------------------------------------------------------
@total_ordering
@dataclass(eq=False)
class Product:
    """Natural order = category, then stock DESCENDING, then name (Task 2).
    Only __eq__ and __lt__ are written; @total_ordering fills <=, >, >=."""
    sku: str
    name: str
    category: str
    quantity: int
    reorder_level: int = 10

    def _sort_key(self) -> tuple[str, int, str]:
        return (self.category, -self.quantity, self.name)

    def __eq__(self, other: object) -> bool:
        if not isinstance(other, Product):
            return NotImplemented
        return self._sort_key() == other._sort_key()

    def __lt__(self, other: object) -> bool:
        if not isinstance(other, Product):
            return NotImplemented
        return self._sort_key() < other._sort_key()

    __hash__ = None  # type: ignore[assignment]  # mutable + custom __eq__ -> unhashable

    def __str__(self) -> str:
        return f"{self.sku:<7}{self.name:<21}{self.category:<12}qty={self.quantity:<4} reorder<={self.reorder_level}"


@dataclass
class Supplier:
    supplier_id: str
    name: str
    city: str


# --------------------------------------------------------------------------
# Task 4 - Generic Repository[T]
# --------------------------------------------------------------------------
T = TypeVar("T")


class Repository(Generic[T]):
    """Type-safe in-memory store: Repository[Product] only accepts Products."""

    def __init__(self, id_of: Callable[[T], str]) -> None:
        self._items: dict[str, T] = {}
        self._id_of = id_of

    def add(self, item: T) -> None:
        key = self._id_of(item)
        if key in self._items:
            raise KeyError(f"duplicate id {key!r}")
        self._items[key] = item

    def get(self, key: str) -> T:
        return self._items[key]

    def remove(self, key: str) -> T:
        return self._items.pop(key)

    def all(self) -> list[T]:
        return list(self._items.values())

    def __len__(self) -> int:
        return len(self._items)

    def __iter__(self) -> Iterator[T]:
        return iter(self._items.values())


# --------------------------------------------------------------------------
# Task 1 + 3 - Inventory (dict keyed by SKU) with a deque activity log
# --------------------------------------------------------------------------
class Inventory:
    def __init__(self) -> None:
        self._stock: dict[str, Product] = {}                # O(1) look-up by SKU
        self.activity: deque[str] = deque(maxlen=10)         # last 10 movements only
        self._tick = 0

    def _log(self, text: str) -> None:
        self._tick += 1
        self.activity.append(f"{self._tick:>2}. {text}")

    def add(self, p: Product) -> None:
        if p.sku in self._stock:
            raise KeyError(f"SKU {p.sku} already exists; use update()")
        self._stock[p.sku] = p
        self._log(f"ADD    {p.sku} {p.name} qty={p.quantity}")

    def update(self, sku: str, delta: int) -> Product:
        p = self._stock[sku]
        if p.quantity + delta < 0:
            raise ValueError(f"{sku}: cannot remove {-delta}, only {p.quantity} in stock")
        p.quantity += delta
        self._log(f"UPDATE {sku} {delta:+d} -> {p.quantity}")
        return p

    def remove(self, sku: str) -> Product:
        p = self._stock.pop(sku)
        self._log(f"REMOVE {sku} {p.name}")
        return p

    def low_stock(self) -> list[Product]:
        return sorted((p for p in self._stock.values() if p.quantity <= p.reorder_level),
                      key=lambda p: (p.quantity - p.reorder_level, p.sku))

    def products(self) -> list[Product]:
        return list(self._stock.values())

    def __len__(self) -> int:
        return len(self._stock)


def build_inventory() -> Inventory:
    inv = Inventory()
    for p in [
        Product("SKU001", "USB-C Cable", "Accessories", 120, 30),
        Product("SKU002", "Wireless Mouse", "Accessories", 8, 15),
        Product("SKU003", "Mechanical Keyboard", "Accessories", 25, 10),
        Product("SKU004", "27-inch Monitor", "Displays", 6, 8),
        Product("SKU005", "Laptop Stand", "Furniture", 40, 10),
        Product("SKU006", "Office Chair", "Furniture", 4, 5),
        Product("SKU007", "Webcam HD", "Accessories", 25, 12),
        Product("SKU008", "Portable SSD 1TB", "Storage", 14, 15),
    ]:
        inv.add(p)
    return inv


if __name__ == "__main__":
    inv = build_inventory()

    banner("TASK 1 - Dict keyed by SKU: add / update / remove / low-stock")
    print("Look-up by SKU is O(1):", inv._stock["SKU004"])
    inv.update("SKU002", +30)
    inv.update("SKU001", -95)
    inv.add(Product("SKU009", "HDMI Cable", "Accessories", 3, 10))
    removed = inv.remove("SKU006")
    print("Removed:", removed.name)
    try:
        inv.add(Product("SKU001", "Duplicate", "Accessories", 1))
    except KeyError as exc:
        print("Duplicate add ->", f"KeyError: {exc}")
    try:
        inv.update("SKU004", -50)
    except ValueError as exc:
        print("Over-removal  ->", f"ValueError: {exc}")
    print("\nLow-stock list (qty <= reorder level):")
    for p in inv.low_stock():
        print("  ", p, f" <-- short by {p.reorder_level - p.quantity}" if p.quantity < p.reorder_level else " <-- at level")

    banner("TASK 2 - Sort: category, stock DESC, name (tuple key)")
    ordered = sorted(inv.products(), key=lambda p: (p.category, -p.quantity, p.name))
    for p in ordered:
        print("  ", p)
    print("\nNote: SKU001, SKU003 and SKU007 all have qty 25 -> tie broken by name (Mechanical < USB-C < Webcam).")

    banner("TASK 2 - functools.total_ordering on Product")
    a, b = inv._stock["SKU003"], inv._stock["SKU007"]
    print(f"a = {a.name}, b = {b.name}")
    print("a < b :", a < b, "(written by hand: __lt__)")
    print("a <= b:", a <= b, "(generated by total_ordering)")
    print("a > b :", a > b, "(generated)")
    print("a >= b:", a >= b, "(generated)")
    print("sorted(products) == tuple-key sort:", sorted(inv.products()) == ordered)
    print("max(products) ->", max(inv.products()).name, "| min(products) ->", min(inv.products()).name)

    banner("TASK 3 - deque(maxlen=10) recent-activity log")
    for i in range(1, 8):
        inv.update("SKU005", +i)
    print(f"Total movements so far: {inv._tick}; log keeps only the last {inv.activity.maxlen}:")
    for entry in inv.activity:
        print("  ", entry)

    banner("TASK 4 - Generic Repository[T] for Product and Supplier")
    products: Repository[Product] = Repository(lambda p: p.sku)
    suppliers: Repository[Supplier] = Repository(lambda s: s.supplier_id)
    for p in inv.products()[:3]:
        products.add(p)
    suppliers.add(Supplier("S1", "TechSource India", "Chennai"))
    suppliers.add(Supplier("S2", "OfficeWorld", "Bengaluru"))
    print("Repository[Product] :", [p.name for p in products])
    print("Repository[Supplier]:", [s.name for s in suppliers])
    print("Get supplier S2     :", suppliers.get("S2"))
    print("Type of repos       :", type(products).__name__, "(erased at runtime; checked statically by mypy)")
    print("Static check: products.add(Supplier(...)) is rejected by mypy - see typecheck_demo.py and typecheck_mypy_output.txt")

    banner("TASK 5 - Integer caching: is vs ==")
    a1, b1 = 100, 100
    print("a1 = 100; b1 = 100       -> a1 is b1:", a1 is b1, "| a1 == b1:", a1 == b1)
    c1, d1 = int("1000"), int("1000")  # built at runtime, so not folded into one constant
    print("c1 = int('1000'); d1 = int('1000') -> c1 is d1:", c1 is d1, "| c1 == d1:", c1 == d1)
    e1, f1 = int("256"), int("256")
    g1, h1 = int("257"), int("257")
    print("256 ->", e1 is f1, "(cached)   257 ->", g1 is h1, "(new objects)")
    print("CPython caches ints from -5 to 256; `is` on numbers is an implementation detail.")
    print("Always use == for values; use `is` only for None/True/False.")
