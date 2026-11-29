# Set 3 – Hospital Billing Model

## Overview
A Python-based hospital billing system that manages Outpatient, Inpatient and Emergency visits. Each visit category follows a different billing formula while providing a common billing interface.

## Objectives
- Create a `VisitType` enum.
- Implement an abstract `Visit` base class.
- Create OutPatientVisit, InPatientVisit and EmergencyVisit subclasses.
- Apply encapsulation using a read-only patient identifier property.
- Create Patient and Doctor classes.
- Associate Patient and Doctor objects with Visit using composition.
- Store visits in a list.
- Generate bills using a single polymorphic loop.
- Use nested lists for department-wise monthly billing totals.

## Concepts Used
- Lists and Nested Lists
- Enumerations (`Enum`)
- Classes and Objects
- Encapsulation
- Read-only Properties
- Inheritance
- Polymorphism
- Abstract Base Classes (`ABC`)
- Composition (HAS-A relationship)

## Implementation
| Class | Responsibility |
|---|---|
| Visit | Abstract base class |
| OutPatientVisit | Calculates outpatient bill |
| InPatientVisit | Calculates inpatient bill |
| EmergencyVisit | Calculates emergency bill |
| Patient | Stores patient details |
| Doctor | Stores doctor and department details |
| VisitType | Defines visit categories |

### Billing Rules
| Visit Type | Calculation |
|---|---|
| Outpatient | Fixed charge of 500 |
| Inpatient | Number of days × 3000 |
| Emergency | Treatment charge + 2000 surcharge |

## Sample Output
```text
HOSPITAL BILL SUMMARY
Patient ID: 101
Patient Name: Arun
Doctor: Dr. Ravi
Visit Type: OUTPATIENT
Bill Amount: 500

Patient ID: 102
Patient Name: Bala
Doctor: Dr. Kumar
Visit Type: INPATIENT
Bill Amount: 9000

Patient ID: 103
Patient Name: Charan
Doctor: Dr. Priya
Visit Type: EMERGENCY
Bill Amount: 7000

Patient ID: 104
Patient Name: Deepa
Doctor: Dr. Meena
Visit Type: OUTPATIENT
Bill Amount: 500

TOTAL HOSPITAL BILL: 17000

DEPARTMENT-WISE MONTHLY TOTALS
Cardiology Total: 5500
Neurology Total: 11500
Emergency Total: 8500

MONTH-WISE TOTALS
Month 1 : 3000
Month 2 : 13500
Month 3 : 9000
```

## Inheritance vs Composition
An incorrect design would make Doctor inherit from Patient because a Doctor is not a type of Patient.

Instead, Visit uses composition to associate Patient and Doctor objects.

```python
class Visit:
    def __init__(self, patient, doctor):
        self.patient = patient
        self.doctor = doctor
```

This correctly represents the HAS-A relationship.

## How to Run
```bash
python hospital.py
```

## Technologies
- Python 3
- enum
- abc (Abstract Base Classes)