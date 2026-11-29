# Set 1 – Insurance Policy Hierarchy

## Overview
A Python-based insurance policy management system that handles Motor, Health, Travel and Home insurance policies. Each policy has a different premium calculation formula while following a common interface.

## Objectives
- Create a `PolicyStatus` enum with DRAFT, ACTIVE, LAPSED and CANCELLED.
- Implement an abstract `Policy` base class.
- Create MotorPolicy, HealthPolicy and TravelPolicy subclasses.
- Apply encapsulation using private attributes and `@property` validation.
- Demonstrate runtime polymorphism using a common reporting loop.
- Use nested lists to calculate regional and monthly premium collection totals.
- Add a HomePolicy subclass without modifying existing policy classes.

## Concepts Used
- Lists and Nested Lists
- Enumerations (`Enum`)
- Classes and Objects
- Encapsulation and Properties
- Inheritance
- Polymorphism
- Abstract Base Classes (`ABC`)
- Open/Closed Principle (OCP)

## Implementation
| Class | Responsibility |
|---|---|
| Policy | Abstract base class |
| MotorPolicy | Calculates motor insurance premium |
| HealthPolicy | Calculates health insurance premium |
| TravelPolicy | Calculates travel insurance premium |
| HomePolicy | Calculates home insurance premium |
| PolicyStatus | Defines policy statuses |

### Premium Calculation
- Motor Policy: 5% of vehicle value
- Health Policy: 5000 + (Age × 100)
- Travel Policy: Number of days × 200
- Home Policy: 2% of property value

## Sample Output
```text
INSURANCE POLICY REPORT
M101 Arun ACTIVE 25000.0
H102 Bala ACTIVE 8000
T103 Charan ACTIVE 2000
M104 Deepa ACTIVE 40000.0
H105 Ezhil ACTIVE 9000
T106 Farhan ACTIVE 3000
M107 Gokul ACTIVE 30000.0
H108 Hari ACTIVE 7500

REGION-WISE TOTALS
Region 1 : 37000
Region 2 : 28000
Region 3 : 45000

MONTH-WISE TOTALS
Month 1 : 33000
Month 2 : 35000
Month 3 : 42000

Adding Home Policy
HM109 20000.0
```

## Open/Closed Principle
The system supports extension through new policy subclasses. HomePolicy is introduced without modifying the existing MotorPolicy, HealthPolicy or TravelPolicy implementations.

## How to Run
```bash
python insurance.py
```

## Technologies
- Python 3
- enum
- abc (Abstract Base Classes)