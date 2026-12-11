"""Unit tests for the Medallion Data Pipeline (Bronze -> Silver -> Gold)."""

import sys
import unittest
from pathlib import Path

import numpy as np
import pandas as pd

REPO_ROOT = Path(__file__).resolve().parents[1]
PIPELINE_DIR = REPO_ROOT / "A. Data Pipeline"
if str(PIPELINE_DIR) not in sys.path:
    sys.path.insert(0, str(PIPELINE_DIR))

from src.cleaning import clean_fred_macro, clean_hmda_loans, join_loans_macro
from src.feature_engineering import (
    build_gold_feature_store,
    create_interaction_features,
    create_risk_features,
    encode_categoricals,
)


class TestCleaningPipeline(unittest.TestCase):
    def _sample_hmda(self) -> pd.DataFrame:
        return pd.DataFrame(
            {
                "action_taken": [1, 3, 2, 1, 3],  # row with 2 must be filtered out
                "loan_amount": [300000, "250000", 100000, 400000, "Exempt"],
                "loan_to_value_ratio": [80.0, 95.0, 70.0, 75.0, 90.0],
                "interest_rate": [6.5, "Exempt", 6.0, 6.25, 7.1],
                "loan_term": [360, 360, 360, 180, 360],
                "loan_type": [1, 2, 1, 3, 1],
                "loan_purpose": [1, 31, 1, 1, 2],
                "income": [120.0, 45.0, 90.0, 180.0, 60.0],
                "debt_to_income_ratio": [32.0, 48.0, 30.0, 28.0, 52.0],
                "property_value": [375000, 265000, 150000, 530000, 280000],
                "occupancy_type": [1, 1, 1, 2, 1],
                "state_code": ["CA", "FL", "TX", "CA", "FL"],
                "county_code": [6037, 12086, 48201, 6073, 12011],
                "activity_year": [2022, 2022, 2022, 2022, 2022],
                "denial_reason-1": [10, 1, 10, 10, 3],
                "derived_dwelling_category": [
                    "Single Family (1-4 Units):Site-Built",
                    "Single Family (1-4 Units):Manufactured",
                    "Single Family (1-4 Units):Site-Built",
                    "Single Family (1-4 Units):Site-Built",
                    "Multifamily:Site-Built",
                ],
                "sparse_col": [np.nan, np.nan, np.nan, np.nan, "only_one"],
            }
        )

    def test_clean_hmda_filters_and_creates_target(self):
        cleaned = clean_hmda_loans(self._sample_hmda())
        self.assertEqual(len(cleaned), 4)
        self.assertEqual(cleaned["is_denied"].tolist(), [0, 1, 0, 1])
        self.assertNotIn("sparse_col", cleaned.columns)
        self.assertEqual(cleaned["high_dti"].tolist(), [0, 1, 0, 1])
        self.assertFalse(cleaned["loan_amount"].isna().any())
        self.assertFalse(cleaned["interest_rate"].isna().any())
        # HMDA income is in $K (120.0 = $120K), so $300K / $120K = 2.5x LTI
        self.assertAlmostEqual(cleaned["loan_to_income"].iloc[0], 2.5, places=6)

    def test_clean_fred_macro_resamples_and_derives_spread(self):
        dates = pd.date_range("2021-01-01", periods=15, freq="MS")
        df_raw = pd.DataFrame(
            {
                "date": dates,
                "fedfunds": np.linspace(0.1, 4.5, len(dates)),
                "mortgage30us": np.linspace(3.0, 6.5, len(dates)),
                "dgs10": np.linspace(1.1, 4.2, len(dates)),
                "unrate": np.linspace(6.0, 3.8, len(dates)),
                "cpiaucsl": np.linspace(260.0, 295.0, len(dates)),
                "csushpinsa": np.linspace(240.0, 300.0, len(dates)),
            }
        )
        cleaned = clean_fred_macro(df_raw)
        self.assertEqual(len(cleaned), 15)
        self.assertIn("mortgage_spread", cleaned.columns)
        self.assertIn("cpi_yoy", cleaned.columns)
        self.assertIn("home_price_yoy", cleaned.columns)
        self.assertIn("activity_year", cleaned.columns)
        self.assertAlmostEqual(
            cleaned["mortgage_spread"].iloc[-1],
            cleaned["mortgage30us"].iloc[-1] - cleaned["dgs10"].iloc[-1],
            places=6,
        )

    def test_join_loans_macro_preserves_loan_row_count(self):
        loans = clean_hmda_loans(self._sample_hmda())
        macro = pd.DataFrame(
            {
                "date": pd.to_datetime(["2022-01-31", "2022-06-30"]),
                "activity_year": [2022, 2022],
                "mortgage30us": [4.0, 6.0],
                "unrate": [4.0, 3.6],
            }
        )
        joined = join_loans_macro(loans, macro)
        self.assertEqual(len(joined), len(loans))
        self.assertTrue(np.allclose(joined["mortgage30us"], 5.0))
        self.assertTrue(np.allclose(joined["unrate"], 3.8))


class TestFeatureEngineering(unittest.TestCase):
    def _sample_silver(self) -> pd.DataFrame:
        return pd.DataFrame(
            {
                "is_denied": [0, 1, 0, 1],
                "loan_amount": [300000.0, 220000.0, 450000.0, 180000.0],
                "income": [120.0, 50.0, 160.0, 45.0],
                "debt_to_income_ratio": [28.0, 49.0, 34.0, 55.0],
                "loan_to_income": [2.5, 4.4, 2.8, 4.0],
                "interest_rate": [6.2, 7.0, 5.9, 7.2],
                "mortgage30us": [6.0, 6.0, 6.0, 6.0],
                "unrate": [3.8, 3.8, 3.8, 3.8],
                "state_code": ["CA", "FL", "CA", "FL"],
                "loan_type": [1, 2, 3, 4],
                "loan_purpose": [1, 2, 31, 32],
                "occupancy_type": [1, 1, 2, 3],
                "lei": ["A", "B", "C", "D"],
                "county_code": [6037, 12086, 6073, 12011],
                "activity_year": [2022, 2022, 2022, 2022],
                "denial_reason-1": [10, 1, 10, 3],
            }
        )

    def test_risk_and_interaction_features(self):
        df = create_risk_features(self._sample_silver())
        df = create_interaction_features(df)
        self.assertIn("dti_bucket", df.columns)
        self.assertIn("lti_bucket", df.columns)
        self.assertAlmostEqual(df.loc[df["state_code"] == "CA", "state_denial_rate"].iloc[0], 0.0)
        self.assertAlmostEqual(df.loc[df["state_code"] == "FL", "state_denial_rate"].iloc[0], 1.0)
        self.assertAlmostEqual(df["rate_vs_market"].iloc[0], 0.2, places=6)
        self.assertAlmostEqual(df["rate_x_dti"].iloc[0], 6.2 * 28.0, places=6)
        self.assertAlmostEqual(df["income_x_unrate"].iloc[0], 120.0 * 3.8, places=6)

    def test_encode_and_build_gold_feature_store(self):
        encoded = encode_categoricals(self._sample_silver())
        self.assertIn("loan_type_name_FHA", encoded.columns)
        self.assertIn("loan_purpose_name_Purchase", encoded.columns)

        gold = build_gold_feature_store(self._sample_silver(), drop_non_modeling=True)
        self.assertEqual(len(gold), 4)
        self.assertEqual(int(gold.isna().sum().sum()), 0)
        for dropped in ["lei", "county_code", "state_code", "denial_reason-1", "dti_bucket", "lti_bucket"]:
            self.assertNotIn(dropped, gold.columns)


if __name__ == "__main__":
    unittest.main()
