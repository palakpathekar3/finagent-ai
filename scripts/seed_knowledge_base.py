from pathlib import Path

BASE_DIR = Path(__file__).resolve().parents[1]
KNOWLEDGE_DIR = BASE_DIR / "data" / "knowledge_base"

DISCLAIMER = """
---
Document type: Synthetic educational knowledge base
Organization: FinAgent AI Demo
These documents are not official lender policies.
Actual requirements vary by lender and jurisdiction.
"""

DOCUMENTS = {
    "personal_loan.md": """
# Personal Loan

## Overview
A personal loan is generally an unsecured loan
used for personal financial requirements.

Common purposes include education, medical expenses,
home renovation and debt consolidation.

## General Requirements
- Valid identity and address proof.
- Evidence of regular income.
- Recent bank statements.
- Lender-specific eligibility assessment.

## Repayment
Borrowers generally repay the principal and interest
through scheduled monthly installments.

Interest rates, processing fees and repayment periods
depend on the lender and applicant profile.

Loan approval is never guaranteed.
""",

    "home_loan.md": """
# Home Loan

## Overview
A home loan provides financing for purchasing,
constructing or renovating residential property.

The property generally serves as collateral.

## Required Documents
- Identity and address proof.
- Income proof and recent salary slips.
- Recent bank statements.
- Property title and ownership documents.
- Property purchase agreement.
- Tax returns where applicable.

## Application Process
1. Submit an application.
2. Provide supporting documents.
3. Complete income and property verification.
4. Receive a lender decision.
5. Review the agreement before accepting.

Final approval requires lender assessment.
""",

    "business_loan.md": """
# Business Loan

## Overview
Business loans help organizations finance working
capital, equipment, expansion and operational expenses.

## Common Loan Categories
- Working capital loans.
- Equipment financing.
- Term loans.
- Business credit facilities.

## General Documentation
- Business registration documents.
- Business and owner identity proof.
- Business bank statements.
- Financial statements and tax returns.
- Business plan where required.

## Assessment
Lenders may assess revenue, cash flow, existing debt
and repayment capacity.

FinAgent AI does not make lending decisions.
""",

    "credit_card.md": """
# Credit Card

## Overview
A credit card provides access to a revolving
credit facility up to an approved limit.

## Important Terms
Credit limit: Maximum approved borrowing limit.

Billing cycle: Period during which transactions
are recorded for a statement.

Due date: Date by which payment is required.

Minimum payment: Minimum amount required under
the card agreement. Paying only this amount
may result in substantial interest charges.

## Responsible Usage
- Review statements regularly.
- Pay the full statement balance when possible.
- Avoid unnecessary borrowing.
- Report unauthorized transactions promptly.

Never disclose your PIN, CVV or OTP.
""",

    "eligibility.md": """
# General Loan Eligibility

## Common Assessment Factors
Financial institutions may evaluate:
- Applicant age and legal eligibility.
- Employment or business stability.
- Income and repayment capacity.
- Existing financial obligations.
- Credit history.
- Completeness of documentation.

## Important Limitations
Eligibility requirements vary by product,
lender and jurisdiction.

FinAgent AI cannot determine whether an individual
will receive loan approval.

Customer enquiries requiring eligibility decisions
must be referred to a qualified human representative.

Lead priority represents follow-up urgency,
not creditworthiness.
""",

    "required_documents.md": """
# Financial Product Documentation

## Identity Verification
Examples may include government-issued identity
documents and valid address proof.

## Income Verification
Salaried applicants may need:
- Recent salary slips.
- Employment confirmation.
- Bank statements.
- Relevant tax documents.

Self-employed applicants may need:
- Business registration documents.
- Financial statements.
- Business bank statements.
- Tax returns.

## Secured Loan Documents
Property or asset ownership documents may be required
for loans involving collateral.

## Privacy
Documents must only be submitted through authorized,
secure lender channels.

Do not upload real customer financial documents
to the FinAgent AI demo application.
""",

    "interest_and_emi.md": """
# Interest and EMI

## Principal
The original amount borrowed from a lender.

## Interest
The cost charged for borrowing money.

## EMI
Equated Monthly Installment is a scheduled monthly
payment that generally includes principal and interest.

## Standard EMI Formula
For a fixed-rate amortizing loan:

EMI = P * r * (1 + r)^n / ((1 + r)^n - 1)

P = Principal amount
r = Monthly interest rate in decimal form
n = Number of monthly installments

For zero interest, EMI = P / n.

## Important Considerations
Actual payments may differ because of fees,
variable interest rates or lender-specific terms.

FinAgent AI must not invent current interest rates
or processing fees.
""",

    "application_process.md": """
# Loan Application Process

## Stage 1: Customer Enquiry
The customer requests information about a product.

## Stage 2: Lead Registration
A customer support representative records the enquiry
and creates a follow-up lead when appropriate.

## Stage 3: Documentation
The customer receives general documentation guidance.

## Stage 4: Verification
An authorized lender verifies submitted information.

## Stage 5: Human Decision
The lender evaluates the application and communicates
its decision.

## Stage 6: Agreement and Disbursement
If approved, the customer reviews the terms and
completes the required formalities.

FinAgent AI supports enquiries and follow-up workflows.
It does not approve or reject loan applications.
""",

    "financial_security.md": """
# Financial Security and Privacy

## Sensitive Information
Never request or disclose:
- Banking passwords.
- One-time passwords (OTP).
- ATM or card PIN.
- Card CVV.
- Banking login credentials.

## Fraud Prevention
Be cautious of unsolicited calls, suspicious links
and requests for advance payments.

Verify communications using official lender channels.

## Suspected Fraud
Contact the financial institution through an official
channel and report unauthorized activity promptly.

## Demo Data Policy
FinAgent AI uses synthetic customer information.
Real personal and financial records must not be
uploaded to this demonstration system.
""",

    "customer_support.md": """
# Customer Support and Escalation

## Supported Enquiries
- Personal loans.
- Home loans.
- Business loans.
- Credit cards.
- General financial terminology.

## Human Escalation
Refer customers to a qualified representative when:
- The customer requests a loan approval decision.
- Exact lender rates or policies are unavailable.
- A complaint or suspected fraud is reported.
- Personalized financial advice is requested.
- The available information is insufficient.

## Response Standards
Provide clear, professional and relevant answers.
Acknowledge uncertainty.
Never fabricate financial policies.
Never guarantee approval.

Human review is required for consequential decisions.
""",
}


def seed_knowledge_base() -> None:
    KNOWLEDGE_DIR.mkdir(parents=True, exist_ok=True)

    for filename, content in DOCUMENTS.items():
        path = KNOWLEDGE_DIR / filename

        if path.exists():
            print(f"Skipped existing: {filename}")
            continue

        path.write_text(
            content.strip() + "\n" + DISCLAIMER,
            encoding="utf-8",
        )

        print(f"Created: {filename}")

    print("\nKnowledge base generation complete.")
    print(f"Directory: {KNOWLEDGE_DIR}")
    print(f"Markdown documents: {len(list(KNOWLEDGE_DIR.glob('*.md')))}")


if __name__ == "__main__":
    seed_knowledge_base()
