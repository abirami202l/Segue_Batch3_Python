# Set 3 – Insurance Premium Bands

**Concepts:** type conversion, nested if, match/case guards, operators, logical expressions, for loop, break, loop-else.

## Structure

```
Set3_InsurancePremium/
├── main.py
└── screenshots/
```

## Run

```
python main.py
```

## Rules

BMI = weight(kg) / height(m)²

| BMI | Category | Loading |
| --- | -------- | ------- |
| Below 18.5 | Underweight | 2% |
| 18.5–24.9 | Normal | 0% |
| 25–29.9 | Overweight | 10% |
| 30 and above | Obese | 20% |

| Age | Base premium |
| --- | ------------ |
| 18–30 | ₹5,000 |
| 31–45 | ₹7,000 |
| 46–60 | ₹10,000 |
| Other | Ineligible |

- Policy term 10–19 years: +₹1,000. Term 20+ years: +₹2,000.
- Smoker loading: +25%.
- `premium = (base + term charge) * (1 + loading)`
- `eligible = age >= 18 and age <= 60 and term <= 30`

## Expected output (current data)

```
INSURANCE PREMIUM REPORT
NAME        BMI       CATEGORY       STATUS              PREMIUM
----------------------------------------------------------------
Arun        22.49     NORMAL         ELIGIBLE            6000.00
Bala        26.12     OVERWEIGHT     ELIGIBLE            9900.00
Charan      31.14     OBESE          ELIGIBLE           14400.00
Deepa       19.53     NORMAL         ELIGIBLE            6000.00
Ezhil       34.89     OBESE          ELIGIBLE           17400.00
Farhan      25.95     OVERWEIGHT     INELIGIBLE             0.00
Gokul       26.23     OVERWEIGHT     ELIGIBLE            8800.00
Hari        22.86     NORMAL         ELIGIBLE            8750.00

All applicant records processed.

TYPE CONVERSION TESTS
String to integer conversion failed.
Empty string conversion failed.
Successful conversion: 25
```

## Type conversion

| Input | Conversion | Result |
| ----- | ---------- | ------ |
| `"25"` | `int("25")` | 25 |
| `"twenty"` | `int("twenty")` | ValueError |
| `""` | `int("")` | ValueError |

## Batch validation (early stop)

Set `STOP_ON_INELIGIBLE = True` at the top of `main.py`. The loop then prints
"Batch stopped: Ineligible applicant found." and `break`s at the first ineligible
applicant. The loop's `else` runs only when the loop completes without `break`.
