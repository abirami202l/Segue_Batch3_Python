# Set 2 – Retail Inventory Manager: Notes

## Collection chosen for each requirement

| Requirement | Collection | Why |
|---|---|---|
| Stock by SKU with fast look-up, add, update, remove | `dict[str, Product]` | Average O(1) access, insert and delete by key; SKU is naturally unique and duplicate adds are caught by a key check |
| Low-stock listing | list built from the dict values, sorted by shortfall | A new, ordered view for reporting; the dict itself stays unordered by meaning |
| Ordering by category, stock descending, name | `sorted()` with a tuple key `(category, -qty, name)` | Tuples compare element by element; negating quantity gives descending order in one pass |
| Natural ordering of `Product` | `functools.total_ordering` | Write only `__eq__` and `__lt__`; `<=`, `>`, `>=` are generated, so `sorted()`, `min()` and `max()` work directly |
| Last 10 stock movements | `deque(maxlen=10)` | Appending to a full deque silently discards the oldest entry in O(1); a list would need manual `pop(0)` (O(n)) |
| Products and suppliers in one reusable store | `Repository[T]` (`Generic[T]` + `TypeVar`) | One implementation, type-safe per entity; backed by a dict internally |

## Generics

`Repository(Generic[T])` is written once and specialised as `Repository[Product]` and `Repository[Supplier]`. The type parameter only exists for the type checker; at runtime both are plain `Repository` objects. `typecheck_demo.py` shows the benefit: mypy rejects adding a `Supplier` to a `Repository[Product]` (output saved in `typecheck_mypy_output.txt`).

## total_ordering detail

The `Product.__eq__`/`__lt__` pair uses the same sort key `(category, -quantity, name)`, so equality means "sorts identically". Because the class defines `__eq__` and is mutable, `__hash__` is set to `None` and products are not hashable; the inventory dict therefore keys on the SKU string, not on the product.

## Integer caching: `is` vs `==`

CPython pre-allocates the small integers -5 to 256, so `100 is 100` is `True`. Values outside that range created at runtime (`int("257")`) are separate objects, so `is` returns `False` even though `==` is `True`. This is an implementation detail, not a language rule, so use `==` to compare values and keep `is` for `None`, `True` and `False`. The demo uses `int("...")` to build the numbers at runtime, because two identical literals in the same code block may be folded into a single constant, which would hide the difference.
