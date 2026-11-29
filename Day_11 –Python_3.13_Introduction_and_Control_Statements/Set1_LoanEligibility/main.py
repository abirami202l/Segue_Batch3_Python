from typing import TypedDict


class Applicant(TypedDict):
    name: str
    age: int
    income: float
    emi: float
    credit_score: int
    employment: str
    existing_loans: int


def check_eligibility(applicant: Applicant) -> dict:
    age: int = applicant["age"]
    income: float = applicant["income"]
    emi: float = applicant["emi"]
    score: int = applicant["credit_score"]
    employment: str = applicant["employment"]
    loans: int = applicant["existing_loans"]

    # Input validation
    if age < 0 or income <= 0 or emi < 0 or score < 300 or score > 900 or loans < 0:
        return {"decision": "INVALID", "rate": 0.0, "product": "N/A"}

    # Age rule
    if age < 21 or age > 60:
        return {"decision": "REJECTED", "rate": 0.0, "product": "N/A"}

    # EMI-to-income ratio rule
    ratio: float = emi / income
    if ratio > 0.50:
        return {"decision": "REJECTED", "rate": 0.0, "product": "N/A"}

    # Credit score band
    if score >= 750:
        band: str = "HIGH"
    elif score >= 650:
        band = "MEDIUM"
    else:
        band = "LOW"

    # Interest rate and product by band
    match band:
        case "HIGH":
            rate: float = 8.5
            product: str = "Premium Loan"
        case "MEDIUM":
            rate = 10.5
            product = "Standard Loan"
        case "LOW":
            rate = 13.5
            product = "Secured Loan"

    # Nested conditions on employment type and existing loans
    if employment not in ["SALARIED", "SELF_EMPLOYED"]:
        return {"decision": "REJECTED", "rate": 0.0, "product": "N/A"}

    if employment == "SALARIED":
        if loans > 2:
            return {"decision": "REJECTED", "rate": 0.0, "product": "N/A"}
    elif employment == "SELF_EMPLOYED":
        if loans > 1:
            return {"decision": "REJECTED", "rate": 0.0, "product": "N/A"}

    return {"decision": "APPROVED", "rate": rate, "product": product}


def process_applicants(
    applicants: list[Applicant], approval_limit: int = 3
) -> list[tuple[str, str, float, str]]:
    """Process applicants until `approval_limit` approvals are reached.

    - continue : skips invalid records (they are not added to the report)
    - break    : stops once the approval limit is reached
    - for-else : runs only when the loop finishes without break
    """
    results: list[tuple[str, str, float, str]] = []
    approved_count: int = 0

    for applicant in applicants:
        # Check the limit BEFORE processing the next applicant
        if approved_count >= approval_limit:
            print(f"Approval limit of {approval_limit} reached. Processing stopped.")
            break

        outcome = check_eligibility(applicant)

        if outcome["decision"] == "INVALID":
            continue

        results.append(
            (applicant["name"], outcome["decision"], outcome["rate"], outcome["product"])
        )

        if outcome["decision"] == "APPROVED":
            approved_count += 1
    else:
        print("All applicants processed without reaching the approval limit.")

    return results
