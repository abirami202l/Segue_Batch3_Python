# Set 2 – Utility Billing Calculator

**Concepts:** if-elif, match/case, arithmetic operators, operator precedence, for loop, while loop, f-strings, input validation.

## Structure

```
Set2_UtilityBilling/
├── main.py
└── screenshots/
```

## Run

```
python main.py
```

Prints the 12-month statement, then asks for readings until you enter `q`.

## Tariff

| Slab (units) | Rate per unit |
| ------------ | ------------- |
| 0–100 | Rs. 2 |
| 101–200 | Rs. 3 |
| 201–400 | Rs. 5 |
| Above 400 | Rs. 7 |

Fixed charge: domestic 50, commercial 150, industrial 300.
Late payment surcharge 5%, online payment rebate 2%.

## Boundary test cases

| Units | Slab | Expected energy charge |
| ----- | ---- | ---------------------- |
| 100 | 0–100 | 200 |
| 101 | 101–200 | 203 |
| 200 | 101–200 | 500 |
| 201 | 201–400 | 505 |
| 400 | 201–400 | 1500 |
| 401 | Above 400 | 1507 |

Example: 250 units, domestic, no surcharge/rebate → 750 + 50 = **Rs. 800.00**.

## Explanations

- **if-elif:** selects the consumption slab.
- **match/case:** selects the fixed charge by consumer category.
- **Operator precedence:** parentheses control the order of surcharge and rebate.
- **for loop:** prints the 12-month statement.
- **while loop:** accepts readings until the user enters `q`.
- **Exception handling:** `try-except` handles invalid numeric input.
- **F-strings:** `:<12`, `:>10.2f` control alignment and decimals.
