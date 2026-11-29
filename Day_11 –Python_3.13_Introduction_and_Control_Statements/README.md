# Day 11 – Python 3.13: Introduction and Control Statements

Hexaware Day 11 practical assessment. Three independent sets, each in its own folder
with source code, README and a `screenshots/` folder for console-output screenshots.

| Set | Folder | Concepts |
| --- | ------ | -------- |
| 1 | `Set1_LoanEligibility/` | Data types, type hints, if-elif, nested conditions, match/case, for, break, continue, loop-else |
| 2 | `Set2_UtilityBilling/` | if-elif, match/case, operators and precedence, for, while, f-strings, input validation |
| 3 | `Set3_InsurancePremium/` | Type conversion, nested if, match/case guards, logical expressions, for, break, loop-else |

## Run (Windows)

```
py -3.13 -m venv venv
venv\Scripts\activate
cd Set1_LoanEligibility && python driver.py
cd ..\Set2_UtilityBilling && python main.py
cd ..\Set3_InsurancePremium && python main.py
```

## Quick revision

| Topic | Syntax |
| ----- | ------ |
| Type hints | `age: int = 25` |
| F-strings | `f"Age: {age}"` |
| If-elif | `if / elif / else` |
| Nested conditions | `if` inside `if` |
| Match/case | `match value: case ...` |
| Match guards | `case x if condition:` |
| For loop | `for item in items:` |
| While loop | `while condition:` |
| Break | Terminates loop |
| Continue | Skips current iteration |
| Loop else | Runs when loop finishes without break |
| Type conversion | `int()`, `float()`, `str()` |
| Exception handling | `try / except` |
