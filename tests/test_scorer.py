"""Unit tests for scripts/score_loan.py underwriting & stress calculator."""

import sys
import unittest
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[1]
SCRIPTS_DIR = REPO_ROOT / "scripts"
if str(SCRIPTS_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPTS_DIR))

from score_loan import evaluate_application, monthly_mortgage_payment


class TestLoanScorer(unittest.TestCase):
    def test_monthly_payment_formula(self):
        # Standard $400K 30Y fixed at 6.66% ~= $2,570.66
        pmt = monthly_mortgage_payment(400_000, 6.66, 30)
        self.assertGreater(pmt, 2500)
        self.assertLess(pmt, 2650)

    def test_tier1_auto_approve(self):
        res = evaluate_application(
            income_usd=150_000,
            loan_amount_usd=360_000,
            property_value_usd=480_000,
            dti_pct=30.0,
            rate_pct=6.66,
            state="CA",
        )
        self.assertIn("Tier 1", res.policy_tier)
        self.assertEqual(res.risk_flags, [])

    def test_tier3_high_risk_decline(self):
        res = evaluate_application(
            income_usd=42_000,
            loan_amount_usd=90_000,
            property_value_usd=95_000,
            dti_pct=54.0,
            rate_pct=7.25,
            state="FL",
        )
        self.assertIn("Tier 3", res.policy_tier)
        self.assertIn("HIGH_DTI_OVER_43PCT", res.risk_flags)
        self.assertIn("LOW_INCOME_TIER_UNDER_50K", res.risk_flags)

    def test_invalid_inputs_raise(self):
        with self.assertRaises(ValueError):
            evaluate_application(0, 200_000, 300_000, 35.0)


if __name__ == "__main__":
    unittest.main()
