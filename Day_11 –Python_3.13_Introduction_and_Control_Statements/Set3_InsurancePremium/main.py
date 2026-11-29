# Set STOP_ON_INELIGIBLE = True to enable the early-stop validation mode.
STOP_ON_INELIGIBLE: bool = False


def calculate_premium(age: int, weight: float, height: float,
                      smoker: bool, term: int) -> dict:
    bmi: float = weight / (height ** 2)

    # match/case with guards: BMI category and loading
    match bmi:
        case b if b < 18.5:
            bmi_band, bmi_loading = "UNDERWEIGHT", 0.02
        case b if b < 25:
            bmi_band, bmi_loading = "NORMAL", 0.0
        case b if b < 30:
            bmi_band, bmi_loading = "OVERWEIGHT", 0.10
        case _:
            bmi_band, bmi_loading = "OBESE", 0.20

    # Logical expression
    eligible: bool = age >= 18 and age <= 60 and term <= 30

    if not eligible:
        return {"bmi": bmi, "bmi_band": bmi_band,
                "status": "INELIGIBLE", "premium": 0.0}

    # Nested if: base premium by age
    if age <= 30:
        base: float = 5000
    else:
        if age <= 45:
            base = 7000
        else:
            base = 10000

    # Policy-term charge
    if term >= 20:
        base += 2000
    elif term >= 10:
        base += 1000

    # Loadings
    loading: float = bmi_loading
    if smoker:
        loading += 0.25

    premium: float = base * (1 + loading)

    return {"bmi": bmi, "bmi_band": bmi_band,
            "status": "ELIGIBLE", "premium": premium}


applicants = [
    {"name": "Arun", "age": 25, "weight": 65, "height": 1.70, "smoker": False, "term": 15},
    {"name": "Bala", "age": 35, "weight": 80, "height": 1.75, "smoker": False, "term": 20},
    {"name": "Charan", "age": 50, "weight": 90, "height": 1.70, "smoker": False, "term": 20},
    {"name": "Deepa", "age": 25, "weight": 50, "height": 1.60, "smoker": False, "term": 10},
    {"name": "Ezhil", "age": 55, "weight": 95, "height": 1.65, "smoker": True, "term": 25},
    {"name": "Farhan", "age": 65, "weight": 75, "height": 1.70, "smoker": False, "term": 10},
    {"name": "Gokul", "age": 40, "weight": 85, "height": 1.80, "smoker": False, "term": 15},
    {"name": "Hari", "age": 30, "weight": 70, "height": 1.75, "smoker": True, "term": 20},
]

print("INSURANCE PREMIUM REPORT")
print(f"{'NAME':<12}{'BMI':<10}{'CATEGORY':<15}{'STATUS':<15}{'PREMIUM':>12}")
print("-" * 64)

for applicant in applicants:
    result = calculate_premium(
        applicant["age"],
        applicant["weight"],
        applicant["height"],
        applicant["smoker"],
        applicant["term"]
    )
    print(
        f"{applicant['name']:<12}"
        f"{result['bmi']:<10.2f}"
        f"{result.get('bmi_band', 'N/A'):<15}"
        f"{result['status']:<15}"
        f"{result['premium']:>12.2f}"
    )
    if STOP_ON_INELIGIBLE and result["status"] == "INELIGIBLE":
        print("Batch stopped: Ineligible applicant found.")
        break
else:
    print("\nAll applicant records processed.")

print("\nTYPE CONVERSION TESTS")
try:
    age = int("twenty")
except ValueError:
    print("String to integer conversion failed.")

try:
    age = int("")
except ValueError:
    print("Empty string conversion failed.")

age = int("25")
print(f"Successful conversion: {age}")
