
from dataclasses import dataclass
from functools import reduce
from typing import Callable


# Callable class for discounts
class DiscountRule:

    def __init__(self, name, mode, value):
        if mode not in ("percent", "flat"):
            raise ValueError("Invalid discount mode")

        self.name = name
        self.mode = mode
        self.value = value

    def __call__(self, fee):
        if self.mode == "percent":
            result = fee * (1 - self.value / 100)
        else:
            result = fee - self.value

        return round(max(0, result), 2)


# Create discount objects
early_bird = DiscountRule("Early Bird", "percent", 10)
sibling = DiscountRule("Sibling", "flat", 2000)
scholarship = DiscountRule("Scholarship", "percent", 25)


# Apply discounts one after another using reduce()
def apply_discount_chain(fee, rules):
    trace = []

    def apply(current_fee, rule):
        new_fee = rule(current_fee)
        trace.append(f"{rule.name}: {current_fee} -> {new_fee}")
        return new_fee

    final_fee = reduce(apply, rules, fee)
    return final_fee, trace


# Procedural approach
def compute_fees_procedural(students, discount):
    results = []

    for student in students:
        if student["eligible"] and student["base_fee"] > 0:
            fee = student["base_fee"] * (1 - discount / 100)
            results.append((student["name"], round(fee, 2)))

    return results


# Functional approach
def compute_fees_functional(students, discount):
    return [
        (s["name"], round(s["base_fee"] * (1 - discount / 100), 2))
        for s in students
        if s["eligible"] and s["base_fee"] > 0
    ]


# Dataclass for student fees
@dataclass
class FeeAccount:
    student_name: str
    fee: float


# Bound method for currency formatting
class CurrencyFormatter:

    def __init__(self, symbol):
        self.symbol = symbol

    def format_amount(self, amount):
        return f"{self.symbol}{amount:,.2f}"


# Bound method for sorting
class FeeRanker:

    def __init__(self, descending=True):
        self.factor = -1 if descending else 1

    def sort_key(self, account):
        return self.factor * account.fee


# Constructor reference with map()
names = ["Aarav", "Diya", "Kabir"]
fees = [45000, 32000, 50000]

accounts = list(map(FeeAccount, names, fees))


# Bound method with map()
formatter = CurrencyFormatter("Rs.")
formatted_fees = list(map(formatter.format_amount, fees))


# Bound method with sorted()
ranker = FeeRanker()
sorted_accounts = sorted(accounts, key=ranker.sort_key)


# Dictionary dispatch table
DISCOUNT_DISPATCH: dict[str, Callable[[float], float]] = {
    "EARLY": early_bird,
    "SIBLING": sibling,
    "SCHOLAR": scholarship,
    "NONE": lambda fee: fee
}


# Late-binding problem
def build_buggy_discounts(rates):
    functions = []

    for rate in rates:
        functions.append(lambda fee: round(fee * (1 - rate / 100), 2))

    return functions


# Fix using default argument
def build_fixed_discounts(rates):
    functions = []

    for rate in rates:
        functions.append(
            lambda fee, r=rate: round(fee * (1 - r / 100), 2)
        )

    return functions


if __name__ == "__main__":

    # Test discount chaining
    fee_a, trace_a = apply_discount_chain(
        50000, [early_bird, sibling, scholarship]
    )

    fee_b, trace_b = apply_discount_chain(
        50000, [sibling, early_bird, scholarship]
    )

    assert fee_a == 32250
    assert fee_b == 32400
    assert fee_a != fee_b

    # Test procedural and functional approaches
    students = [
        {"name": "Aarav", "base_fee": 40000, "eligible": True},
        {"name": "Meera", "base_fee": 35000, "eligible": False},
        {"name": "Rohan", "base_fee": 0, "eligible": True},
        {"name": "Ananya", "base_fee": 50000, "eligible": True}
    ]

    proc = compute_fees_procedural(students, 10)
    func = compute_fees_functional(students, 10)

    assert proc == func
    assert proc == [("Aarav", 36000), ("Ananya", 45000)]

    # Test constructor, formatter and sorting
    assert [a.student_name for a in accounts] == [
        "Aarav", "Diya", "Kabir"
    ]

    assert formatted_fees == [
        "Rs.45,000.00", "Rs.32,000.00", "Rs.50,000.00"
    ]

    assert [a.student_name for a in sorted_accounts] == [
        "Kabir", "Aarav", "Diya"
    ]

    # Test dispatch table
    assert DISCOUNT_DISPATCH["SCHOLAR"](40000) == 30000

    # Test late binding
    buggy = build_buggy_discounts([5, 10, 15])
    fixed = build_fixed_discounts([5, 10, 15])

    assert [f(1000) for f in buggy] == [850, 850, 850]
    assert [f(1000) for f in fixed] == [950, 900, 850]

    print("Order A:", trace_a)
    print("Order B:", trace_b)
    print("Final Fee A:", fee_a)
    print("Final Fee B:", fee_b)
    print("Procedural Output:", proc)
    print("Functional Output:", func)
    print("Formatted Fees:", formatted_fees)
    print("Sorted Students:", [a.student_name for a in sorted_accounts])
    print("Set 2: All tests passed!")
