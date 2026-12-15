"""Day 13 - Set 1: Customer Master De-duplication."""
from __future__ import annotations

import sys
from dataclasses import dataclass
from typing import NamedTuple, Protocol, runtime_checkable


def banner(title: str) -> None:
    print(f"\n{'=' * 62}\n{title}\n{'=' * 62}")


# --------------------------------------------------------------------------
# Task 1 (+ Task 5) - Customer class: __eq__, __hash__, __repr__, __str__
# --------------------------------------------------------------------------
class Customer:
    """Identity of a customer = normalised email (strip + lower-case)."""

    def __init__(self, name: str, email: str, phone: str = "") -> None:
        self.name = name
        self.email = email
        self.phone = phone

    # ---- Task 5: alternative constructor + validation helper --------------
    @staticmethod
    def is_valid_email(email: str) -> bool:
        email = email.strip()
        local, sep, domain = email.partition("@")
        return bool(local) and sep == "@" and "." in domain and " " not in email

    @classmethod
    def from_csv_line(cls, line: str) -> "Customer":
        """Build a Customer from 'name,email,phone' (phone optional)."""
        parts = [p.strip() for p in line.split(",")]
        if len(parts) < 2:
            raise ValueError(f"Expected at least name,email: {line!r}")
        name, email = parts[0], parts[1]
        phone = parts[2] if len(parts) > 2 else ""
        if not cls.is_valid_email(email):
            raise ValueError(f"Invalid email: {email!r}")
        return cls(name, email, phone)

    # ---- normalisation ---------------------------------------------------
    @property
    def key(self) -> str:
        return self.email.strip().lower()

    # ---- dunder methods --------------------------------------------------
    def __eq__(self, other: object) -> bool:
        if not isinstance(other, Customer):
            return NotImplemented
        return self.key == other.key

    def __hash__(self) -> int:
        return hash(self.key)  # MUST use exactly the fields used by __eq__

    def __repr__(self) -> str:  # developer-facing, unambiguous
        return f"Customer(name={self.name!r}, email={self.email!r}, phone={self.phone!r})"

    def __str__(self) -> str:  # user-facing, readable
        return f"{self.name} <{self.key}>"


def demo_task1() -> None:
    banner("TASK 1 - Customer with __eq__/__hash__/__repr__/__str__")
    # Records arriving from three channels (web form, call centre, mobile app)
    channel_web = [
        Customer("Asha Rao", "asha.rao@example.com", "9876543210"),
        Customer("Vikram Singh", "Vikram@Example.com"),
    ]
    channel_call = [
        Customer("Asha  Rao", "  ASHA.RAO@example.com ", "98765 43210"),
        Customer("Meena Iyer", "meena@example.com"),
    ]
    channel_app = [
        Customer("A. Rao", "Asha.Rao@Example.COM"),
        Customer("V. Singh", "vikram@example.com"),
        Customer("Karthik N", "karthik@example.com"),
    ]
    all_records = channel_web + channel_call + channel_app
    unique = set(all_records)

    print(f"Total records received : {len(all_records)}")
    print(f"Unique customers (set) : {len(unique)}")
    print(f"Duplicates removed     : {len(all_records) - len(unique)}")
    print("\nSurviving customers (str):")
    for c in sorted(unique, key=lambda c: c.key):
        print("  ", c)
    print("\nrepr of one record:", repr(channel_call[0]))
    print("\nasha == ASHA (differently typed)?",
          channel_web[0] == channel_app[0])
    print("hash equal?", hash(channel_web[0]) == hash(channel_app[0]))


# --------------------------------------------------------------------------
# Task 2 - frozen dataclass vs NamedTuple
# --------------------------------------------------------------------------
@dataclass(frozen=True)
class CustomerDC:
    name: str
    email: str
    phone: str = ""


@dataclass(frozen=True, slots=True)
class CustomerDCSlots:
    name: str
    email: str
    phone: str = ""


class CustomerNT(NamedTuple):
    name: str
    email: str
    phone: str = ""


def demo_task2() -> None:
    banner("TASK 2 - frozen dataclass vs NamedTuple")
    dc = CustomerDC("Asha", "asha@example.com", "9876543210")
    dcs = CustomerDCSlots("Asha", "asha@example.com", "9876543210")
    nt = CustomerNT("Asha", "asha@example.com", "9876543210")

    print("repr (dataclass) :", dc)
    print("repr (NamedTuple):", nt)

    # Mutability
    for label, obj in (("dataclass", dc), ("NamedTuple", nt)):
        try:
            obj.name = "Changed"  # type: ignore[misc]
        except Exception as exc:
            print(f"Assigning to {label}.name -> {type(exc).__name__}: {exc}")

    # Defaults
    print("\nDefault behaviour:")
    print("  dataclass eq vs same data :", dc == CustomerDC("Asha", "asha@example.com", "9876543210"))
    print("  dataclass hashable        :", hash(dc) is not None)
    print("  NamedTuple eq vs same data:", nt == CustomerNT("Asha", "asha@example.com", "9876543210"))
    print("  NamedTuple == plain tuple :", nt == ("Asha", "asha@example.com", "9876543210"),
          "(tuple semantics!)")
    print("  dataclass == plain tuple  :", dc == ("Asha", "asha@example.com", "9876543210"))
    print("  NamedTuple unpacking      :", *nt)
    print("  NamedTuple indexing nt[1] :", nt[1])
    print("  dataclass iterable?       :", hasattr(dc, "__iter__"))

    # Memory
    print("\nMemory (sys.getsizeof, shallow, bytes):")
    print("  frozen dataclass (dict-based):", sys.getsizeof(dc), "+ __dict__", sys.getsizeof(dc.__dict__))
    print("  frozen dataclass (slots=True):", sys.getsizeof(dcs))
    print("  NamedTuple                   :", sys.getsizeof(nt))
    print("  has __dict__? dc:", hasattr(dc, "__dict__"),
          "| slots dc:", hasattr(dcs, "__dict__"), "| NamedTuple:", hasattr(nt, "__dict__"))


# --------------------------------------------------------------------------
# Task 3 - string cleaning, immutability and interning
# --------------------------------------------------------------------------
class StringCleaner:
    @staticmethod
    def clean_whitespace(s: str) -> str:
        return " ".join(s.split())  # strip + collapse inner spaces

    @staticmethod
    def normalise_case(s: str) -> str:
        return s.casefold()

    @staticmethod
    def normalise_email(s: str) -> str:
        return s.strip().lower()

    @staticmethod
    def split_full_name(full: str) -> tuple[str, str, str]:
        """Return (first, middle, last)."""
        parts = StringCleaner.clean_whitespace(full).title().split(" ")
        if len(parts) == 1:
            return parts[0], "", ""
        if len(parts) == 2:
            return parts[0], "", parts[1]
        return parts[0], " ".join(parts[1:-1]), parts[-1]

    @staticmethod
    def mask_phone(phone: str) -> str:
        digits = "".join(ch for ch in phone if ch.isdigit())
        if len(digits) < 4:
            return "*" * len(digits)
        return "*" * (len(digits) - 4) + digits[-4:]


def demo_task3() -> None:
    banner("TASK 3 - String cleaning, immutability, interning")
    sc = StringCleaner
    raw_name = "   asHA   kumari   RAO  "
    print("raw name          :", repr(raw_name))
    print("strip()           :", repr(raw_name.strip()))
    print("clean_whitespace  :", repr(sc.clean_whitespace(raw_name)))
    print("normalise_case    :", repr(sc.normalise_case(raw_name.strip())))
    print("normalise_email   :", repr(sc.normalise_email("  Asha.Rao@Example.COM ")))
    print("split_full_name   :", sc.split_full_name(raw_name))
    print("split_full_name   :", sc.split_full_name("vikram singh"))
    print("mask_phone        :", sc.mask_phone("+91 98765-43210"))

    print("\n-- String immutability --")
    s = "  hello  "
    before = id(s)
    t = s.strip()
    print("s.strip() returns a NEW object; original unchanged:", repr(s), "->", repr(t))
    print("id(s) unchanged after strip()? ", id(s) == before, "| id(t) == id(s)?", id(t) == id(s))
    try:
        s[0] = "X"  # type: ignore[index]
    except TypeError as exc:
        print("Item assignment ->", f"TypeError: {exc}")
    u = s
    u += "!"  # rebinding, not mutation
    print("u = s; u += '!'  -> s is still", repr(s), "and u is", repr(u), "| same id?", id(u) == id(s))

    print("\n-- Interning with id() --")
    a = "customer"
    b = "customer"
    print("a = 'customer'; b = 'customer'  -> a is b:", a is b, "(compile-time identifier-like literals are interned)")
    c = "hello world"
    d = "hello world"
    print("'hello world' literals           -> c is d:", c is d, "(same code object constants are shared)")
    e = "".join(["cust", "omer"])
    print("e = ''.join(['cust','omer'])     -> e == a:", e == a, "| e is a:", e is a, "(built at runtime = new object)")
    f = sys.intern(e)
    print("f = sys.intern(e)                -> f is a:", f is a, "(intern returns the canonical object)")
    print("ids:", id(a), id(b), id(e), id(f))
    print("Rule: use == for value comparison; `is` only for None/singletons.")


# --------------------------------------------------------------------------
# Task 4 - typing.Protocol Notifier (structural typing, no inheritance)
# --------------------------------------------------------------------------
@runtime_checkable
class Notifier(Protocol):
    def send(self, recipient: str, message: str) -> str: ...


class EmailNotifier:  # note: does NOT inherit from Notifier
    def send(self, recipient: str, message: str) -> str:
        return f"[EMAIL -> {recipient}] {message}"


class SmsNotifier:  # note: does NOT inherit from Notifier
    def send(self, recipient: str, message: str) -> str:
        return f"[SMS   -> {StringCleaner.mask_phone(recipient)}] {message}"


class PigeonNotifier:  # satisfies the protocol too, defined independently
    def send(self, recipient: str, message: str) -> str:
        return f"[PIGEON -> {recipient}] {message}"


class NotANotifier:
    def ping(self) -> None: ...


def notify_all(notifiers: list[Notifier], recipient: str, message: str) -> None:
    for n in notifiers:
        print("  ", n.send(recipient, message))


def demo_task4() -> None:
    banner("TASK 4 - typing.Protocol: Notifier")
    print("Subclass of Notifier?  EmailNotifier:", Notifier in EmailNotifier.__mro__,
          "| SmsNotifier:", Notifier in SmsNotifier.__mro__)
    print("isinstance(EmailNotifier(), Notifier):", isinstance(EmailNotifier(), Notifier))
    print("isinstance(NotANotifier(), Notifier) :", isinstance(NotANotifier(), Notifier))
    print("\nUsing them polymorphically:")
    notify_all([EmailNotifier(), SmsNotifier(), PigeonNotifier()], "9876543210",
               "Your account has been updated.")


# --------------------------------------------------------------------------
# Task 5 - classmethod / staticmethod demo
# --------------------------------------------------------------------------
def demo_task5() -> None:
    banner("TASK 5 - @classmethod from_csv_line and @staticmethod validator")
    lines = [
        "Asha Rao, asha.rao@example.com, 9876543210",
        "Vikram Singh,VIKRAM@example.com",
        "Bad Row, not-an-email, 123",
        "OnlyName",
    ]
    for line in lines:
        try:
            c = Customer.from_csv_line(line)
            print(f"  OK   {line!r:48} -> {c!r}")
        except ValueError as exc:
            print(f"  FAIL {line!r:48} -> ValueError: {exc}")
    print("\nCustomer.is_valid_email('a@b.co') :", Customer.is_valid_email("a@b.co"))
    print("Customer.is_valid_email('a@b')    :", Customer.is_valid_email("a@b"))


def demo_dedup_pipeline() -> None:
    banner("END-TO-END: CSV lines from 3 channels -> de-duplicated master")
    channels = {
        "web": ["Asha Rao,asha.rao@example.com,9876543210", "Vikram Singh,vikram@example.com"],
        "call": ["Asha R,  ASHA.RAO@EXAMPLE.COM ,98765 43210", "Meena Iyer,meena@example.com"],
        "app": ["A Rao,Asha.Rao@example.com", "V Singh,Vikram@Example.com", "Karthik N,karthik@example.com"],
    }
    master: dict[Customer, str] = {}
    for channel, rows in channels.items():
        for row in rows:
            c = Customer.from_csv_line(row)
            if c in master:
                print(f"  duplicate from {channel:<4}: {c.key:<24} (first seen via {master[c]})")
            else:
                master[c] = channel
    print(f"\nMaster list size: {len(master)}")
    for c, ch in master.items():
        print(f"  {c.key:<24} first seen via {ch}")


if __name__ == "__main__":
    demo_task1()
    demo_task2()
    demo_task3()
    demo_task4()
    demo_task5()
    demo_dedup_pipeline()
