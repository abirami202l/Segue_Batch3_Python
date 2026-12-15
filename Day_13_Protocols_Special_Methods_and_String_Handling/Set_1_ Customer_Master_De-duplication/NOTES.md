# Set 1 – Customer Master De-duplication: Notes

## `__eq__` / `__hash__` consistency

Python's contract is simple: if `a == b`, then `hash(a) == hash(b)`. Sets and dicts first use the hash to pick a bucket and only then call `__eq__` to confirm a match, so two objects that compare equal but hash differently can both land in the same set, and de-duplication silently fails.

In `Customer`, both methods are built from the same single value, the normalised email (`strip().lower()`). `__eq__` compares `self.key` with `other.key`, and `__hash__` returns `hash(self.key)`. Because the two methods read exactly the same field, the contract holds by construction. In the demo, 7 raw records from three channels collapse to 4 unique customers, and `Asha.Rao@Example.COM` equals `  ASHA.RAO@example.com ` with an identical hash.

Three things to remember. First, defining `__eq__` without `__hash__` makes the class unhashable (Python sets `__hash__ = None`), so it cannot go in a set at all. Second, only fields that are never mutated should feed the hash; if the email changed after the object was placed in a set, the object would be "lost" in the wrong bucket. Third, returning `NotImplemented` for foreign types (instead of `False`) lets Python try the reflected comparison.

## Frozen dataclass vs NamedTuple

| Aspect | `@dataclass(frozen=True)` | `NamedTuple` |
|---|---|---|
| Mutability | Immutable; assignment raises `FrozenInstanceError` | Immutable; assignment raises `AttributeError` |
| Is a tuple? | No | Yes: indexing, unpacking, iteration all work |
| `== plain tuple` | `False` | `True` (tuple semantics, can surprise you) |
| Hashable | Yes (generated from fields) | Yes |
| Memory (shallow) | 48 B + 288 B `__dict__`; 56 B with `slots=True` | 64 B, no `__dict__` |
| Best for | Richer value objects, methods, validation in `__post_init__` | Lightweight records that must behave like tuples |

## String immutability and interning

`str` objects cannot be changed in place; `strip()`, `lower()` and `+=` always create new objects, which is why `id(s)` stays the same while `id(s.strip())` differs. Identifier-like literals and constants in one code object are interned, so `a is b` can be `True`, but strings built at runtime (for example `''.join(...)`) are separate objects until `sys.intern()` is applied. Interning is an optimisation, not a promise, so always compare strings with `==` and reserve `is` for `None` and other singletons.

## Protocol, classmethod, staticmethod

`Notifier` is a `typing.Protocol`: `EmailNotifier` and `SmsNotifier` never inherit from it, they simply provide a matching `send()` method (structural typing). `from_csv_line` is a `@classmethod` because it needs `cls` to build an instance (and works for subclasses), while `is_valid_email` is a `@staticmethod` because it needs neither the instance nor the class.
