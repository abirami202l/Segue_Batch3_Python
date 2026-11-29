# Set 1 – Loan Eligibility Engine

**Concepts:** data types, type hints, if-elif, nested conditions, match/case, for loops, break, continue, loop-else.

## Structure

```
Set1_LoanEligibility/
├── main.py          # check_eligibility(), process_applicants()
├── driver.py        # applicant data + report
└── screenshots/
```

## Run

```
python driver.py
```

## Rules

- Invalid (age < 0, income <= 0, emi < 0, score outside 300–900, loans < 0) → `INVALID` (skipped with `continue`)
- Age outside 21–60 → rejected
- EMI/income ratio > 0.50 → rejected
- Credit score: >= 750 HIGH (8.5%, Premium), >= 650 MEDIUM (10.5%, Standard), else LOW (13.5%, Secured)
- Salaried: max 2 existing loans. Self-employed: max 1.
- Processing stops after 3 approvals (`break`). The loop's `else` runs only if the limit is never reached.

## Expected output

```
Approval limit of 3 reached. Processing stopped.

LOAN ELIGIBILITY REPORT
NAME        DECISION    RATE      PRODUCT
------------------------------------------------------
Arun        APPROVED    8.50      Premium Loan
Bala        APPROVED    10.50     Standard Loan
Charan      APPROVED    13.50     Secured Loan
```

## Test cases

| Applicant | Age | Income | Credit score | Expected |
| --------- | --- | ------ | ------------ | -------- |
| Arun      | 25  | 50000  | 780          | Approved |
| Bala      | 30  | 60000  | 700          | Approved |
| Charan    | 45  | 80000  | 620          | Approved (Secured) |
| Deepa     | 19  | 40000  | 800          | Rejected (age) |
| Ezhil     | 35  | 0      | 750          | Invalid |
| Farhan    | 40  | 70000  | 720          | Rejected (EMI ratio) |
| Gokul     | 55  | 90000  | 810          | Approved |
| Hari      | 28  | 45000  | 550          | Approved (Secured) |
| Jai       | -5  | 50000  | 700          | Invalid |

Note: with the limit of 3, the loop stops before Deepa, so only Arun, Bala and Charan appear in the report.
To see every decision, call `process_applicants(applicants, approval_limit=100)`.
