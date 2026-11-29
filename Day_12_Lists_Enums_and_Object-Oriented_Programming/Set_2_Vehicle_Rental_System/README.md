# Set 2 – Vehicle Rental System

## Overview
A Python-based vehicle rental management system for renting Cars, Bikes and Vans. Each vehicle category has different daily rental rates and late-fee calculations.

## Objectives
- Create a `VehicleType` enum.
- Implement an abstract `Vehicle` class.
- Create Car, Bike and Van subclasses.
- Apply encapsulation using private attributes and properties.
- Implement a Rental class using composition.
- Associate Vehicle and Customer objects with Rental.
- Maintain current rentals in a list.
- Calculate total revenue using runtime polymorphism.
- Refactor a God class into separate responsibility-based classes.

## Concepts Used
- Enumerations (`Enum`)
- Abstract Base Classes (`ABC`)
- Classes and Objects
- Encapsulation
- Inheritance
- Polymorphism
- Composition (HAS-A relationship)
- Single Responsibility Principle (SRP)

## Implementation
| Class | Responsibility |
|---|---|
| Vehicle | Abstract vehicle base class |
| Car | Car rental rates and late fees |
| Bike | Bike rental rates and late fees |
| Van | Van rental rates and late fees |
| Customer | Stores customer details |
| Rental | Manages rental details and amount |
| RentalService | Maintains rental records |
| Billing | Generates rental bills |
| ReceiptPrinter | Prints rental receipts |

### Rental Rates

| Vehicle | Daily Rate | Late Fee Per Day |
|---|---:|---:|
| Car | 2000 | 500 |
| Bike | 500 | 100 |
| Van | 3000 | 800 |

### Rental Amount
```text
Rental Amount = (Daily Rate × Rental Days) + Late Fee
```

## Sample Output
```text
VEHICLE RENTAL REPORT
Rental ID: 101
Customer: Arun
Vehicle: CAR
Registration: TN01AB1234
Rental Amount: 6500

Rental ID: 102
Customer: Bala
Vehicle: BIKE
Registration: TN02CD5678
Rental Amount: 1000

Rental ID: 103
Customer: Charan
Vehicle: VAN
Registration: TN03EF9012
Rental Amount: 13600

TOTAL REVENUE: 21100
```

## Composition vs Inheritance
Inheritance represents an IS-A relationship. For example, Car IS-A Vehicle.

Composition represents a HAS-A relationship. A Rental HAS-A Vehicle and HAS-A Customer.

Composition is appropriate because a rental combines independent Vehicle and Customer objects without creating an incorrect inheritance relationship.

## God Class Refactoring
The original responsibilities are separated into:
- RentalService – Rental management.
- Billing – Bill generation.
- ReceiptPrinter – Receipt printing.
- Rental – Rental information and amount calculation.

This follows the Single Responsibility Principle (SRP), making the system easier to maintain and extend.

## How to Run
```bash
python rental.py
```

## Technologies
- Python 3
- enum
- abc (Abstract Base Classes)