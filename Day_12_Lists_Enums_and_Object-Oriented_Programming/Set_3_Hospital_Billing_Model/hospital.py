
from enum import Enum
from abc import ABC, abstractmethod


class VisitType(Enum):
    OUTPATIENT = 1
    INPATIENT = 2
    EMERGENCY = 3


class Patient:
    def __init__(self, patient_id, name):
        self.patient_id = patient_id
        self.name = name


class Doctor:
    def __init__(self, doctor_id, name, department):
        self.doctor_id = doctor_id
        self.name = name
        self.department = department


class Visit(ABC):
    def __init__(self, patient, doctor, visit_type):
        self.patient = patient
        self.doctor = doctor
        self.visit_type = visit_type

    @property
    def patient_id(self):
        return self.patient.patient_id

    @abstractmethod
    def calculate_bill(self):
        pass


class OutPatientVisit(Visit):
    def calculate_bill(self):
        return 500


class InPatientVisit(Visit):
    def __init__(self, patient, doctor, days):
        super().__init__(patient, doctor, VisitType.INPATIENT)
        self.days = days

    def calculate_bill(self):
        return self.days * 3000


class EmergencyVisit(Visit):
    def __init__(self, patient, doctor, treatment_charge):
        super().__init__(patient, doctor, VisitType.EMERGENCY)
        self.treatment_charge = treatment_charge

    def calculate_bill(self):
        return self.treatment_charge + 2000


patients = [
    Patient(101, "Arun"),
    Patient(102, "Bala"),
    Patient(103, "Charan"),
    Patient(104, "Deepa")
]

doctors = [
    Doctor(1, "Dr. Ravi", "Cardiology"),
    Doctor(2, "Dr. Kumar", "Neurology"),
    Doctor(3, "Dr. Priya", "Emergency"),
    Doctor(4, "Dr. Meena", "Cardiology")
]


visits = [
    OutPatientVisit(patients[0], doctors[0], VisitType.OUTPATIENT),
    InPatientVisit(patients[1], doctors[1], 3),
    EmergencyVisit(patients[2], doctors[2], 5000),
    OutPatientVisit(patients[3], doctors[3], VisitType.OUTPATIENT)
]


print("HOSPITAL BILL SUMMARY")

total = 0

for visit in visits:
    bill = visit.calculate_bill()
    print("Patient ID:", visit.patient_id)
    print("Patient Name:", visit.patient.name)
    print("Doctor:", visit.doctor.name)
    print("Visit Type:", visit.visit_type.name)
    print("Bill Amount:", bill)
    print()
    total += bill

print("TOTAL HOSPITAL BILL:", total)


monthly_totals = [
    [500, 3000, 2000],
    [1500, 6000, 4000],
    [1000, 4500, 3000]
]

departments = ["Cardiology", "Neurology", "Emergency"]

print("\nDEPARTMENT-WISE MONTHLY TOTALS")

for i, department in enumerate(departments):
    print(department, "Total:", sum(monthly_totals[i]))

print("\nMONTH-WISE TOTALS")

for month in range(3):
    total = sum(row[month] for row in monthly_totals)
    print("Month", month + 1, ":", total)
