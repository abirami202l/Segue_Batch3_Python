from main import process_applicants

applicants = [
    {"name": "Arun", "age": 25, "income": 50000, "emi": 10000,
     "credit_score": 780, "employment": "SALARIED", "existing_loans": 1},
    {"name": "Bala", "age": 30, "income": 60000, "emi": 15000,
     "credit_score": 700, "employment": "SALARIED", "existing_loans": 1},
    {"name": "Charan", "age": 45, "income": 80000, "emi": 20000,
     "credit_score": 620, "employment": "SELF_EMPLOYED", "existing_loans": 1},
    {"name": "Deepa", "age": 19, "income": 40000, "emi": 5000,
     "credit_score": 800, "employment": "SALARIED", "existing_loans": 0},
    {"name": "Ezhil", "age": 35, "income": 0, "emi": 5000,
     "credit_score": 750, "employment": "SALARIED", "existing_loans": 0},
    {"name": "Farhan", "age": 40, "income": 70000, "emi": 45000,
     "credit_score": 720, "employment": "SALARIED", "existing_loans": 1},
    {"name": "Gokul", "age": 55, "income": 90000, "emi": 20000,
     "credit_score": 810, "employment": "SELF_EMPLOYED", "existing_loans": 1},
    {"name": "Hari", "age": 28, "income": 45000, "emi": 10000,
     "credit_score": 550, "employment": "SALARIED", "existing_loans": 1},
    {"name": "Ishan", "age": 32, "income": 55000, "emi": 10000,
     "credit_score": 760, "employment": "SALARIED", "existing_loans": 0},
    {"name": "Jai", "age": -5, "income": 50000, "emi": 5000,
     "credit_score": 700, "employment": "SALARIED", "existing_loans": 0},
]

results = process_applicants(applicants)

print("\nLOAN ELIGIBILITY REPORT")
print(f"{'NAME':<12}{'DECISION':<12}{'RATE':<10}{'PRODUCT':<20}")
print("-" * 54)
for name, decision, rate, product in results:
    print(f"{name:<12}{decision:<12}{rate:<10.2f}{product:<20}")
