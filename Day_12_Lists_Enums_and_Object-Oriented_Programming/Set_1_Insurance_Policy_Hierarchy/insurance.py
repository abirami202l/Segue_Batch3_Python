from enum import Enum
from abc import ABC, abstractmethod

class PolicyStatus(Enum):
    DRAFT = 1
    ACTIVE = 2
    LAPSED = 3
    CANCELLED = 4


class Policy(ABC):
    def __init__(self, policy_no, holder, status):
        self.policy_no = policy_no
        self.holder = holder
        self.status = status

    @property
    def policy_no(self):
        return self.__policy_no

    @policy_no.setter
    def policy_no(self, value):
        if not value or not value.strip():
            raise ValueError("Invalid policy number")
        self.__policy_no = value

    @abstractmethod
    def calculate_premium(self):
        pass


class MotorPolicy(Policy):
    def __init__(self, policy_no, holder, status, vehicle_value):
        super().__init__(policy_no, holder, status)
        self.vehicle_value = vehicle_value

    def calculate_premium(self):
        return self.vehicle_value * 0.05


class HealthPolicy(Policy):
    def __init__(self, policy_no, holder, status, age):
        super().__init__(policy_no, holder, status)
        self.age = age

    def calculate_premium(self):
        return 5000 + self.age * 100


class TravelPolicy(Policy):
    def __init__(self, policy_no, holder, status, days):
        super().__init__(policy_no, holder, status)
        self.days = days

    def calculate_premium(self):
        return self.days * 200


class HomePolicy(Policy):
    def __init__(self, policy_no, holder, status, property_value):
        super().__init__(policy_no, holder, status)
        self.property_value = property_value

    def calculate_premium(self):
        return self.property_value * 0.02


policies = [
    MotorPolicy("M101", "Arun", PolicyStatus.ACTIVE, 500000),
    HealthPolicy("H102", "Bala", PolicyStatus.ACTIVE, 30),
    TravelPolicy("T103", "Charan", PolicyStatus.ACTIVE, 10),
    MotorPolicy("M104", "Deepa", PolicyStatus.ACTIVE, 800000),
    HealthPolicy("H105", "Ezhil", PolicyStatus.ACTIVE, 40),
    TravelPolicy("T106", "Farhan", PolicyStatus.ACTIVE, 15),
    MotorPolicy("M107", "Gokul", PolicyStatus.ACTIVE, 600000),
    HealthPolicy("H108", "Hari", PolicyStatus.ACTIVE, 25)
]

print("INSURANCE POLICY REPORT")
for policy in policies:
    print(policy.policy_no, policy.holder,
          policy.status.name, policy.calculate_premium())


monthly_collections = [
    [10000, 12000, 15000],
    [8000, 9000, 11000],
    [15000, 14000, 16000]
]

print("\nREGION-WISE TOTALS")
for i, region in enumerate(monthly_collections):
    print("Region", i + 1, ":", sum(region))

print("\nMONTH-WISE TOTALS")
for month in range(3):
    total = sum(region[month] for region in monthly_collections)
    print("Month", month + 1, ":", total)

print("\nAdding Home Policy")
home = HomePolicy("HM109", "Ishan", PolicyStatus.ACTIVE, 1000000)
print(home.policy_no, home.calculate_premium())
