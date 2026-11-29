from typing import Literal

Category = Literal["domestic", "commercial", "industrial"]


def calculate_bill(units: float, category: str,
                   late_payment: bool, online_payment: bool) -> float:
    if units < 0:
        raise ValueError("Units cannot be negative")

    # if-elif: slab-based energy charge
    if units <= 100:
        energy_charge = units * 2
    elif units <= 200:
        energy_charge = 100 * 2 + (units - 100) * 3
    elif units <= 400:
        energy_charge = 100 * 2 + 100 * 3 + (units - 200) * 5
    else:
        energy_charge = 100 * 2 + 100 * 3 + 200 * 5 + (units - 400) * 7

    # match/case: fixed charge by consumer category
    match category.lower():
        case "domestic":
            fixed_charge = 50
        case "commercial":
            fixed_charge = 150
        case "industrial":
            fixed_charge = 300
        case _:
            raise ValueError("Invalid consumer category")

    subtotal = energy_charge + fixed_charge
    surcharge = subtotal * 0.05 if late_payment else 0
    rebate = subtotal * 0.02 if online_payment else 0

    # Parentheses ensure surcharge is added before rebate is subtracted.
    total = (subtotal + surcharge) - rebate
    return round(total, 2)


def print_statement(monthly_units: list[float]) -> None:
    print("12-MONTH CONSUMPTION STATEMENT")
    print(f"{'MONTH':<12}{'UNITS':>10}")
    for month, units in enumerate(monthly_units, start=1):
        print(f"{month:<12}{units:>10.2f}")


def ask_yes_no(prompt: str) -> bool:
    return input(prompt).strip().lower() in ("y", "yes")


def main() -> None:
    monthly_units = [80, 120, 180, 220, 250, 300, 350, 400, 420, 450, 100, 200]
    print_statement(monthly_units)

    # while loop: accept readings until the user enters 'q'
    while True:
        raw = input("\nEnter units consumed (or 'q' to quit): ").strip()
        if raw.lower() == "q":
            break

        try:
            units = float(raw)
        except ValueError:
            print("Invalid number. Please enter numeric units or 'q'.")
            continue

        category = input("Category (domestic/commercial/industrial): ").strip()
        late = ask_yes_no("Late payment? (y/n): ")
        online = ask_yes_no("Online payment? (y/n): ")

        try:
            total = calculate_bill(units, category, late, online)
        except ValueError as error:
            print(f"Error: {error}")
            continue

        print("\nELECTRICITY BILL")
        print(f"{'Units:':<12}{units:>10.2f}")
        print(f"{'Category:':<12}{category.lower():>10}")
        print(f"Total Bill: Rs.{total:>10.2f}")

    print("\nThank you.")


if __name__ == "__main__":
    main()
