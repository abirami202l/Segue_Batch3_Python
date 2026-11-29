
from enum import Enum
from abc import ABC, abstractmethod


class VehicleType(Enum):
    CAR = 1
    BIKE = 2
    VAN = 3


class Vehicle(ABC):
    def __init__(self, reg_no, mileage, vehicle_type):
        self.registration_no = reg_no
        self.mileage = mileage
        self.vehicle_type = vehicle_type

    @property
    def registration_no(self):
        return self.__registration_no

    @registration_no.setter
    def registration_no(self, value):
        if not value or not value.strip():
            raise ValueError("Invalid registration number")
        self.__registration_no = value

    @property
    def mileage(self):
        return self.__mileage

    @mileage.setter
    def mileage(self, value):
        if value < 0:
            raise ValueError("Mileage cannot be negative")
        self.__mileage = value

    @abstractmethod
    def daily_rate(self):
        pass

    @abstractmethod
    def late_fee(self, days):
        pass


class Car(Vehicle):
    def daily_rate(self):
        return 2000

    def late_fee(self, days):
        return days * 500


class Bike(Vehicle):
    def daily_rate(self):
        return 500

    def late_fee(self, days):
        return days * 100


class Van(Vehicle):
    def daily_rate(self):
        return 3000

    def late_fee(self, days):
        return days * 800


class Customer:
    def __init__(self, customer_id, name):
        self.customer_id = customer_id
        self.name = name


class Rental:
    def __init__(self, rental_id, vehicle, customer, days, late_days=0):
        self.rental_id = rental_id
        self.vehicle = vehicle
        self.customer = customer
        self.days = days
        self.late_days = late_days

    def calculate_amount(self):
        return (self.vehicle.daily_rate() * self.days +
                self.vehicle.late_fee(self.late_days))


class Billing:
    def generate_bill(self, rental):
        return rental.calculate_amount()


class RentalService:
    def __init__(self):
        self.rentals = []

    def add_rental(self, rental):
        self.rentals.append(rental)


class ReceiptPrinter:
    def print_receipt(self, rental):
        print("Rental ID:", rental.rental_id)
        print("Customer:", rental.customer.name)
        print("Vehicle:", rental.vehicle.vehicle_type.name)
        print("Registration:", rental.vehicle.registration_no)
        print("Rental Amount:", rental.calculate_amount())
        print()


customer1 = Customer(1, "Arun")
customer2 = Customer(2, "Bala")
customer3 = Customer(3, "Charan")

car = Car("TN01AB1234", 15000, VehicleType.CAR)
bike = Bike("TN02CD5678", 8000, VehicleType.BIKE)
van = Van("TN03EF9012", 25000, VehicleType.VAN)

rental1 = Rental(101, car, customer1, 3, 1)
rental2 = Rental(102, bike, customer2, 2, 0)
rental3 = Rental(103, van, customer3, 4, 2)

service = RentalService()
service.add_rental(rental1)
service.add_rental(rental2)
service.add_rental(rental3)

printer = ReceiptPrinter()
billing = Billing()

print("VEHICLE RENTAL REPORT")

total_revenue = 0

for rental in service.rentals:
    printer.print_receipt(rental)
    total_revenue += billing.generate_bill(rental)

print("TOTAL REVENUE:", total_revenue)
