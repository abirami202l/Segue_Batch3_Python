
from dataclasses import dataclass
from datetime import date
from functools import reduce, partial
from typing import Callable, TypeVar, Generic


@dataclass
class Order:
    order_id: str
    amount: float
    pincode: str
    in_stock: bool
    coupon_expiry: date | None
    payment_mode: str


# Validation rules
ALLOWED_PAYMENTS = {"UPI", "CARD", "NETBANKING"}

is_amount_valid = lambda o: o.amount > 0
is_pincode_valid = lambda o: len(o.pincode) == 6 and o.pincode.isdigit()
is_stock_available = lambda o: o.in_stock
is_coupon_valid = lambda o: o.coupon_expiry is None or o.coupon_expiry >= date.today()
is_payment_valid = lambda o: o.payment_mode in ALLOWED_PAYMENTS


# Combine validation rules
def and_(*rules):
    return lambda o: all(rule(o) for rule in rules)


def or_(*rules):
    return lambda o: any(rule(o) for rule in rules)


def negate(rule):
    return lambda o: not rule(o)


# Sample orders
orders = [
    Order("O001", 1500, "600001", True, date(2099, 12, 31), "UPI"),
    Order("O002", 0, "600002", True, None, "CARD"),
    Order("O003", 3200, "56001", True, None, "UPI"),
    Order("O004", 850, "400001", False, None, "CARD"),
    Order("O005", 2400, "110001", True, date(2024, 1, 1), "UPI"),
    Order("O006", 4500, "500001", True, None, "CRYPTO"),
    Order("O007", 5000, "600096", True, date(2099, 6, 30), "NETBANKING"),
    Order("O008", 1200, "700001", True, None, "CARD"),
    Order("O009", -250, "682001", True, None, "UPI"),
    Order("O010", 2800, "380001", True, date(2099, 1, 15), "UPI"),
]


# Apply all validation rules
standard_rule = and_(
    is_amount_valid,
    is_pincode_valid,
    is_stock_available,
    is_coupon_valid,
    is_payment_valid
)

valid_orders = list(filter(standard_rule, orders))
invalid_orders = list(filter(negate(standard_rule), orders))

# High-value or UPI orders among valid orders
priority_rule = or_(
    lambda o: o.amount >= 3000,
    lambda o: o.payment_mode == "UPI"
)

priority_orders = list(filter(and_(standard_rule, priority_rule), orders))


# map() extracts amounts
amounts = list(map(lambda o: o.amount, valid_orders))

# reduce() calculates total and highest amount
total = reduce(lambda a, b: a + b, amounts, 0.0)
highest = reduce(lambda a, b: max(a, b), amounts, 0.0)


# partial() for different tax rates
def calculate_tax(amount, rate, cess=0):
    return round(amount * (rate + cess), 2)


tn_tax = partial(calculate_tax, rate=0.18)
mh_tax = partial(calculate_tax, rate=0.18, cess=0.01)
ka_tax = partial(calculate_tax, rate=0.12)


# Before: returns None without explaining the error
def apply_discount_before(order, percent):
    if order.amount > 0 and 0 <= percent <= 50:
        return round(order.amount * (1 - percent / 100), 2)
    return None


# Generic Result class
T = TypeVar("T")


@dataclass
class Result(Generic[T]):
    ok: bool
    value: T | None = None
    error: str | None = None


# After: returns a clear error message
def apply_discount_after(order, percent) -> Result[float]:
    if order.amount <= 0:
        return Result(False, error="Order amount must be positive")

    if not 0 <= percent <= 50:
        return Result(False, error="Discount must be between 0 and 50")

    return Result(True, round(order.amount * (1 - percent / 100), 2))


# Find order using next()
def find_order(order_list, order_id):
    return next((o for o in order_list if o.order_id == order_id), None)


if __name__ == "__main__":

    assert [o.order_id for o in valid_orders] == ["O001", "O007", "O008", "O010"]
    assert len(invalid_orders) == 6
    assert [o.order_id for o in priority_orders] == ["O001", "O007", "O010"]

    assert total == 10500
    assert highest == 5000

    assert tn_tax(1000) == 180
    assert mh_tax(1000) == 190
    assert ka_tax(1000) == 120

    assert apply_discount_before(orders[1], 10) is None

    bad = apply_discount_after(orders[1], 10)
    assert not bad.ok

    good = apply_discount_after(orders[0], 10)
    assert good.ok and good.value == 1350

    for order_id in ("O007", "O999"):
        if (found := find_order(orders, order_id)) is not None:
            print("Found:", found.order_id, found.amount)
        else:
            print("Order not found:", order_id)

    print("Valid orders:", [o.order_id for o in valid_orders])
    print("Invalid orders:", [o.order_id for o in invalid_orders])
    print("Priority orders:", [o.order_id for o in priority_orders])
    print("Total:", total)
    print("Highest:", highest)
    print("Set 1: All tests passed!")
