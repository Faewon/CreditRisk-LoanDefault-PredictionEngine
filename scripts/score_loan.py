"""
CLI Credit Risk Underwriting & Affordability Calculator
=======================================================
Evaluates a single mortgage application against the project's 3-tier STP policy
thresholds (DTI, LTV, Price-to-Income, state benchmark) and simulates monthly
payment & recession shock sensitivity.

Example:
    python scripts/score_loan.py --income 110000 --loan-amount 360000 --property-value 450000 --dti 34 --rate 6.66 --state CA
"""

from __future__ import annotations

import argparse
import json
from dataclasses import asdict, dataclass

STATE_BENCHMARKS = {
    "CA": {"name": "California", "avg_price_to_income": 5.6, "state_denial_rate": 0.229},
    "FL": {"name": "Florida", "avg_price_to_income": 3.8, "state_denial_rate": 0.284},
    "TX": {"name": "Texas", "avg_price_to_income": 3.3, "state_denial_rate": 0.254},
}


@dataclass
class UnderwritingResult:
    state: str
    monthly_payment_usd: float
    ltv_pct: float
    dti_pct: float
    loan_to_income: float
    price_to_income: float
    state_benchmark_pti: float
    policy_tier: str
    risk_flags: list[str]
    recession_dti_mild_pct: float
    recession_dti_severe_pct: float


def monthly_mortgage_payment(principal: float, annual_rate_pct: float, term_years: int = 30) -> float:
    """Compute standard fixed-rate monthly principal & interest payment in USD."""
    n = term_years * 12
    r = (annual_rate_pct / 100.0) / 12.0
    if r <= 0:
        return round(principal / n, 2)
    payment = principal * (r * (1 + r) ** n) / ((1 + r) ** n - 1)
    return round(payment, 2)


def evaluate_application(
    income_usd: float,
    loan_amount_usd: float,
    property_value_usd: float,
    dti_pct: float,
    rate_pct: float = 6.66,
    state: str = "CA",
    term_years: int = 30,
) -> UnderwritingResult:
    """Apply policy rules aligned with the BRD 3-Tier STP Gateway and stress scenarios."""
    if income_usd <= 0 or loan_amount_usd <= 0 or property_value_usd <= 0:
        raise ValueError("income_usd, loan_amount_usd, and property_value_usd must be positive.")
    if dti_pct < 0 or rate_pct < 0 or term_years <= 0:
        raise ValueError("dti_pct and rate_pct must be non-negative, and term_years must be positive.")

    state_key = state.upper()
    bench = STATE_BENCHMARKS.get(
        state_key,
        {"name": state_key, "avg_price_to_income": 4.5, "state_denial_rate": 0.253},
    )

    ltv = (loan_amount_usd / property_value_usd) * 100.0
    lti = loan_amount_usd / income_usd
    pti = property_value_usd / income_usd
    payment = monthly_mortgage_payment(loan_amount_usd, rate_pct, term_years)

    flags: list[str] = []
    if dti_pct > 43.0:
        flags.append("HIGH_DTI_OVER_43PCT")
    if ltv > 90.0:
        flags.append("HIGH_LTV_OVER_90PCT")
    if income_usd < 50_000:
        flags.append("LOW_INCOME_TIER_UNDER_50K")
    if loan_amount_usd < 100_000:
        flags.append("MICRO_LOAN_RISK_UNDER_100K")
    if pti > bench["avg_price_to_income"] * 1.25:
        flags.append("STRETCHED_PRICE_TO_INCOME")

    if dti_pct <= 36.0 and ltv <= 80.0 and not flags:
        tier = "Tier 1 — Auto-Approve (STP)"
    elif dti_pct > 50.0 or ltv > 95.0 or len(flags) >= 3:
        tier = "Tier 3 — High-Risk Decline"
    else:
        tier = "Tier 2 — Manual Underwriting Review"

    return UnderwritingResult(
        state=state_key,
        monthly_payment_usd=payment,
        ltv_pct=round(ltv, 2),
        dti_pct=round(dti_pct, 2),
        loan_to_income=round(lti, 2),
        price_to_income=round(pti, 2),
        state_benchmark_pti=bench["avg_price_to_income"],
        policy_tier=tier,
        risk_flags=flags,
        recession_dti_mild_pct=round(dti_pct * 1.15, 2),
        recession_dti_severe_pct=round(dti_pct * 1.35, 2),
    )


def main() -> None:
    parser = argparse.ArgumentParser(description="Score a mortgage application using CreditRisk policy rules.")
    parser.add_argument("--income", type=float, required=True, help="Annual applicant income in USD")
    parser.add_argument("--loan-amount", type=float, required=True, help="Requested loan amount in USD")
    parser.add_argument("--property-value", type=float, required=True, help="Collateral property value in USD")
    parser.add_argument("--dti", type=float, required=True, help="Debt-to-Income ratio in percent (e.g. 34)")
    parser.add_argument("--rate", type=float, default=6.66, help="Annual 30Y mortgage interest rate (%%)")
    parser.add_argument("--state", type=str, default="CA", help="2-letter U.S. state code (CA, FL, TX)")
    parser.add_argument("--term", type=int, default=30, help="Loan term in years (default: 30)")
    parser.add_argument("--json", action="store_true", help="Output result as formatted JSON")
    args = parser.parse_args()

    res = evaluate_application(
        income_usd=args.income,
        loan_amount_usd=args.loan_amount,
        property_value_usd=args.property_value,
        dti_pct=args.dti,
        rate_pct=args.rate,
        state=args.state,
        term_years=args.term,
    )

    if args.json:
        print(json.dumps(asdict(res), indent=2))
        return

    print(f"Policy Decision        : {res.policy_tier}")
    print(f"Est. Monthly P&I       : ${res.monthly_payment_usd:,.2f}/mo")
    print(f"LTV / DTI              : {res.ltv_pct:.1f}% / {res.dti_pct:.1f}%")
    print(f"Price-to-Income        : {res.price_to_income:.2f}x (State avg: {res.state_benchmark_pti:.1f}x)")
    print(f"Stress DTI (Mild/Sev.) : {res.recession_dti_mild_pct:.1f}% / {res.recession_dti_severe_pct:.1f}%")
    print(f"Risk Flags             : {', '.join(res.risk_flags) if res.risk_flags else 'None'}")


if __name__ == "__main__":
    main()
