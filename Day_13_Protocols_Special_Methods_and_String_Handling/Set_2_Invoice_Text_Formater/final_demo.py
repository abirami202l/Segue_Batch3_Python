"""Demonstrates typing.Final: run `mypy final_demo.py` to see the type-checker errors."""
from decimal import Decimal
from typing import Final

TAX_RATE: Final = Decimal("0.18")

TAX_RATE = Decimal("0.28")  # mypy: Cannot assign to final name "TAX_RATE"


class Billing:
    MAX_LINES: Final = 1000

    def change(self) -> None:
        self.MAX_LINES = 5  # mypy: Cannot assign to final attribute "MAX_LINES"


if __name__ == "__main__":
    # At runtime Python does NOT enforce Final - only the type checker does.
    print("TAX_RATE is now:", TAX_RATE)
