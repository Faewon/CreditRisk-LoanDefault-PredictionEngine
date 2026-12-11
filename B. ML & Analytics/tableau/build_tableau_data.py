"""
Tableau Public Data Pack Generator
==================================
Transforms the Silver/Gold Medallion datasets (2.83M HMDA mortgage applications,
92 monthly FRED macroeconomic observations 2019-2026, and 4 macro stress scenarios)
into a fast, Tableau-ready multi-sheet Excel workbook and companion CSVs.

Designed for WageIndicator-style public economic storytelling:
  "From COVID-19 to Rate Shocks: U.S. Housing Affordability & Credit Access"

Outputs:
  - B. ML & Analytics/tableau/CreditRisk_Tableau_DataPack.xlsx
  - B. ML & Analytics/tableau/data/*.csv
"""

from __future__ import annotations

from pathlib import Path
import numpy as np
import pandas as pd
from openpyxl.styles import Alignment, Font, PatternFill
from openpyxl.utils import get_column_letter


REPO_ROOT = Path(__file__).resolve().parents[2]
SILVER_DIR = REPO_ROOT / "A. Data Pipeline" / "Data" / "silver"
GOLD_DIR = REPO_ROOT / "A. Data Pipeline" / "Data" / "gold"
OUT_DIR = Path(__file__).resolve().parent
CSV_DIR = OUT_DIR / "data"
XLSX_PATH = OUT_DIR / "CreditRisk_Tableau_DataPack.xlsx"


# Official CFPB HMDA Code Mappings
STATE_NAMES = {
    "CA": "California",
    "TX": "Texas",
    "FL": "Florida",
}

STATE_FIPS_PREFIX = {
    "CA": "06",
    "FL": "12",
    "TX": "48",
}

LOAN_TYPE_MAP = {
    1: "Conventional",
    2: "FHA-Insured",
    3: "VA-Guaranteed",
    4: "USDA / Rural Housing",
}

LOAN_PURPOSE_MAP = {
    1: "Home Purchase",
    2: "Home Improvement",
    31: "Refinancing",
    32: "Cash-Out Refinancing",
    4: "Other Purpose",
    5: "Not Applicable",
}

OCCUPANCY_MAP = {
    1: "Principal Residence",
    2: "Second Residence",
    3: "Investment Property",
}

SEX_MAP = {
    1: "Male",
    2: "Female",
    3: "Not Provided",
    4: "Not Applicable",
    6: "Both Male & Female",
}

RACE_MAP = {
    1: "American Indian / Alaska Native",
    2: "Asian",
    21: "Asian",
    22: "Asian",
    23: "Asian",
    24: "Asian",
    25: "Asian",
    26: "Asian",
    27: "Asian",
    3: "Black or African American",
    4: "Native Hawaiian / Pacific Islander",
    41: "Native Hawaiian / Pacific Islander",
    42: "Native Hawaiian / Pacific Islander",
    43: "Native Hawaiian / Pacific Islander",
    44: "Native Hawaiian / Pacific Islander",
    5: "White",
    6: "Not Provided",
    7: "Not Applicable",
}

DENIAL_REASON_MAP = {
    1: "Debt-to-Income Ratio",
    2: "Employment History",
    3: "Credit History",
    4: "Collateral",
    5: "Insufficient Cash (Down Payment)",
    6: "Unverifiable Information",
    7: "Credit Application Incomplete",
    8: "Mortgage Insurance Denied",
    9: "Other",
    1111: "Exempt / Not Reported",
}

AGE_ORDER = ["<25", "25-34", "35-44", "45-54", "55-64", "65-74", ">74"]


def monthly_mortgage_payment(principal: float, annual_rate_pct: float, years: int = 30) -> float:
    """Standard fixed-rate monthly principal & interest mortgage payment."""
    if pd.isna(annual_rate_pct) or annual_rate_pct <= 0:
        return np.nan
    r = (annual_rate_pct / 100.0) / 12.0
    n = years * 12
    return principal * (r * (1 + r) ** n) / ((1 + r) ** n - 1)


def classify_macro_era(dt: pd.Timestamp) -> str:
    if dt < pd.Timestamp("2020-03-01"):
        return "1. Pre-COVID Baseline (2019–Feb 2020)"
    if dt < pd.Timestamp("2020-09-01"):
        return "2. COVID-19 Labor Shock (Mar–Aug 2020)"
    if dt < pd.Timestamp("2022-03-01"):
        return "3. Ultra-Low Rate Housing Boom (Sep 2020–Feb 2022)"
    if dt < pd.Timestamp("2023-11-01"):
        return "4. Inflation & Fed Rate-Hike Squeeze (Mar 2022–Oct 2023)"
    return "5. High-Rate Affordability Lock-In (Nov 2023–2026)"


def build_macro_timeline() -> pd.DataFrame:
    df = pd.read_csv(SILVER_DIR / "macro_cleaned.csv")
    df["date"] = pd.to_datetime(df["date"])
    df = df.sort_values("date").reset_index(drop=True)

    base_cpi = df.loc[0, "cpiaucsl"]
    base_hpi = df.loc[0, "csushpinsa"]
    base_gdp = df.loc[0, "gdp"]

    df["Year"] = df["date"].dt.year
    df["Month"] = df["date"].dt.month
    df["Macro_Era"] = df["date"].apply(classify_macro_era)
    df["CPI_Indexed_Jan2019_100"] = (df["cpiaucsl"] / base_cpi * 100).round(2)
    df["HomePrice_Indexed_Jan2019_100"] = (df["csushpinsa"] / base_hpi * 100).round(2)
    df["GDP_Indexed_Jan2019_100"] = (df["gdp"] / base_gdp * 100).round(2)
    df["Est_Monthly_Payment_400K_USD"] = df["mortgage30us"].apply(
        lambda r: round(monthly_mortgage_payment(400_000, r), 2)
    )
    # Monthly payment adjusted for actual home-price growth since Jan 2019 (starts at $300K loan)
    df["Indexed_Loan_Amount_USD"] = (300_000 * (df["csushpinsa"] / base_hpi)).round(0)
    df["Est_Monthly_Payment_PriceAdjusted_USD"] = [
        round(monthly_mortgage_payment(p, r), 2)
        for p, r in zip(df["Indexed_Loan_Amount_USD"], df["mortgage30us"])
    ]

    # Rename for clean Tableau field names
    out = pd.DataFrame({
        "Date": df["date"].dt.strftime("%Y-%m-%d"),
        "Year": df["Year"],
        "Month": df["Month"],
        "Macro_Era": df["Macro_Era"],
        "Fed_Funds_Rate_Pct": df["fedfunds"].round(2),
        "Mortgage_30Y_Rate_Pct": df["mortgage30us"].round(2),
        "Treasury_10Y_Rate_Pct": df["dgs10"].round(2),
        "Mortgage_Spread_Pct": df["mortgage_spread"].round(2),
        "Unemployment_Rate_Pct": df["unrate"].round(2),
        "CPI_Level": df["cpiaucsl"].round(2),
        "CPI_YoY_Pct": df["cpi_yoy"].round(2),
        "CPI_Indexed_2019_100": df["CPI_Indexed_Jan2019_100"],
        "Home_Price_Index": df["csushpinsa"].round(2),
        "Home_Price_YoY_Pct": df["home_price_yoy"].round(2),
        "Home_Price_Indexed_2019_100": df["HomePrice_Indexed_Jan2019_100"],
        "Delinquency_All_Loans_Pct": df["dralacbs"].round(2),
        "Delinquency_Mortgage_Pct": df["drsfrmacbs"].round(2),
        "GDP_Billions_USD": df["gdp"].round(2),
        "Est_Monthly_Payment_400K_USD": df["Est_Monthly_Payment_400K_USD"],
        "Est_Monthly_Payment_PriceAdjusted_USD": df["Est_Monthly_Payment_PriceAdjusted_USD"],
    })
    return out


def load_clean_loans() -> pd.DataFrame:
    cols = [
        "is_denied", "loan_amount", "loan_to_value_ratio", "interest_rate",
        "loan_type", "loan_purpose", "income", "debt_to_income_ratio",
        "applicant_age", "applicant_sex", "applicant_race-1",
        "derived_dwelling_category", "occupancy_type", "property_value",
        "state_code", "county_code", "activity_year", "denial_reason-1", "high_dti",
    ]
    df = pd.read_csv(SILVER_DIR / "loans_cleaned.csv", usecols=cols, low_memory=False)

    # HMDA income is reported in thousands of dollars ($K)
    df["income_usd"] = np.where(
        (df["income"] > 0) & (df["income"] <= 5000),
        df["income"] * 1000.0,
        np.nan,
    )
    df["property_value_clean"] = np.where(
        (df["property_value"] >= 10_000) & (df["property_value"] <= 50_000_000),
        df["property_value"],
        np.nan,
    )
    df["ltv_clean"] = np.where(
        (df["loan_to_value_ratio"] > 0) & (df["loan_to_value_ratio"] <= 200),
        df["loan_to_value_ratio"],
        np.nan,
    )
    df["rate_clean"] = np.where(
        (df["interest_rate"] > 0) & (df["interest_rate"] <= 20),
        df["interest_rate"],
        np.nan,
    )
    # True Loan-to-Income ratio: Loan ($) / Annual Income ($)
    df["lti_ratio"] = np.where(
        df["income_usd"].notna() & (df["income_usd"] > 0),
        df["loan_amount"] / df["income_usd"],
        np.nan,
    )
    df["lti_ratio"] = np.where(df["lti_ratio"] <= 30, df["lti_ratio"], np.nan)

    # Price-to-Income ratio: Property Value ($) / Annual Income ($)
    df["pti_ratio"] = np.where(
        df["income_usd"].notna() & df["property_value_clean"].notna(),
        df["property_value_clean"] / df["income_usd"],
        np.nan,
    )
    df["pti_ratio"] = np.where(df["pti_ratio"] <= 40, df["pti_ratio"], np.nan)

    # Clean labels
    df["State_Name"] = df["state_code"].map(STATE_NAMES).fillna(df["state_code"])
    df["Loan_Type"] = df["loan_type"].map(LOAN_TYPE_MAP).fillna("Other")
    df["Loan_Purpose"] = df["loan_purpose"].map(LOAN_PURPOSE_MAP).fillna("Other Purpose")
    df["Occupancy"] = df["occupancy_type"].map(OCCUPANCY_MAP).fillna("Other")
    df["Gender"] = df["applicant_sex"].map(SEX_MAP).fillna("Not Provided")
    df["Race_Group"] = df["applicant_race-1"].map(RACE_MAP).fillna("Not Provided")
    df["Age_Group"] = np.where(df["applicant_age"].isin(AGE_ORDER), df["applicant_age"], "Not Reported")
    df["Dwelling_Type"] = df["derived_dwelling_category"].replace({
        "Single Family (1-4 Units):Site-Built": "Single Family (Site-Built)",
        "Single Family (1-4 Units):Manufactured": "Manufactured Home",
        "Multifamily:Site-Built": "Multifamily (Site-Built)",
        "Multifamily:Manufactured": "Multifamily (Manufactured)",
    })
    df["Denial_Reason"] = df["denial_reason-1"].map(DENIAL_REASON_MAP).fillna("Not Applicable")

    # Household Income Brackets (USD)
    df["Income_Bracket"] = pd.cut(
        df["income_usd"],
        bins=[0, 50_000, 75_000, 100_000, 150_000, 250_000, 10_000_000],
        labels=[
            "1. Under $50K",
            "2. $50K–$75K",
            "3. $75K–$100K",
            "4. $100K–$150K",
            "5. $150K–$250K",
            "6. Over $250K",
        ],
    ).astype(str).replace("nan", "7. Income Not Reported")

    # Affordability / LTI Buckets
    df["LTI_Affordability_Tier"] = pd.cut(
        df["lti_ratio"],
        bins=[0, 2.0, 3.5, 5.0, 30.0],
        labels=[
            "1. Comfortable (<2x Income)",
            "2. Standard (2x–3.5x Income)",
            "3. Stretched (3.5x–5x Income)",
            "4. Severely Stretched (>5x Income)",
        ],
    ).astype(str).replace("nan", "5. Not Reported")

    # Loan Ticket Size Buckets
    df["Loan_Size_Bracket"] = pd.cut(
        df["loan_amount"],
        bins=[0, 100_000, 250_000, 500_000, 1_000_000, 1e12],
        labels=[
            "1. Micro-Loan (<$100K)",
            "2. Entry ($100K–$250K)",
            "3. Mid-Market ($250K–$500K)",
            "4. Upper ($500K–$1M)",
            "5. Jumbo (>$1M)",
        ],
    ).astype(str)

    # Zero-padded 5-digit County FIPS
    df["County_FIPS"] = (
        df["county_code"]
        .dropna()
        .astype(int)
        .astype(str)
        .str.zfill(5)
        .reindex(df.index)
    )
    return df


def build_county_summary(df: pd.DataFrame) -> pd.DataFrame:
    valid = df.dropna(subset=["County_FIPS"]).copy()
    # Exclude median-imputed cross-state FIPS artifacts (e.g. 12071 imputed into CA/TX)
    valid = valid[
        valid["County_FIPS"].str[:2] == valid["state_code"].map(STATE_FIPS_PREFIX)
    ].copy()

    grp = valid.groupby(["state_code", "State_Name", "County_FIPS"], as_index=False).agg(
        Total_Applications=("is_denied", "size"),
        Denied_Applications=("is_denied", "sum"),
        Total_Exposure_USD=("loan_amount", "sum"),
        Denied_Exposure_USD=("loan_amount", lambda s: s[valid.loc[s.index, "is_denied"] == 1].sum()),
        Median_Income_USD=("income_usd", "median"),
        Median_Loan_USD=("loan_amount", "median"),
        Median_Property_Value_USD=("property_value_clean", "median"),
        Median_LTI_Ratio=("lti_ratio", "median"),
        Median_Price_to_Income=("pti_ratio", "median"),
        Median_Interest_Rate_Pct=("rate_clean", "median"),
        Median_DTI_Pct=("debt_to_income_ratio", "median"),
        High_DTI_Count=("high_dti", "sum"),
    )
    grp["Approved_Applications"] = grp["Total_Applications"] - grp["Denied_Applications"]
    grp["Denial_Rate_Pct"] = (grp["Denied_Applications"] / grp["Total_Applications"] * 100).round(2)
    grp["High_DTI_Share_Pct"] = (grp["High_DTI_Count"] / grp["Total_Applications"] * 100).round(2)
    grp["Country"] = "United States"

    # Attach official U.S. Census county names for clean Tableau mapping & tooltips
    lookup_path = CSV_DIR / "county_fips_lookup.csv"
    if lookup_path.exists():
        fips_lookup = pd.read_csv(lookup_path, dtype={"County_FIPS": str})
        grp = grp.merge(
            fips_lookup[["County_FIPS", "County_Name"]],
            on="County_FIPS",
            how="left",
        )
    else:
        grp["County_Name"] = grp["County_FIPS"]

    for c in ["Median_Income_USD", "Median_Loan_USD", "Median_Property_Value_USD", "Total_Exposure_USD", "Denied_Exposure_USD"]:
        grp[c] = grp[c].round(0)
    for c in ["Median_LTI_Ratio", "Median_Price_to_Income", "Median_Interest_Rate_Pct", "Median_DTI_Pct"]:
        grp[c] = grp[c].round(2)

    cols_order = [
        "Country", "state_code", "State_Name", "County_FIPS", "County_Name",
        "Total_Applications", "Approved_Applications", "Denied_Applications", "Denial_Rate_Pct",
        "Total_Exposure_USD", "Denied_Exposure_USD",
        "Median_Income_USD", "Median_Loan_USD", "Median_Property_Value_USD",
        "Median_LTI_Ratio", "Median_Price_to_Income",
        "Median_Interest_Rate_Pct", "Median_DTI_Pct", "High_DTI_Count", "High_DTI_Share_Pct",
    ]
    return grp[cols_order].rename(columns={"state_code": "State_Code"}).sort_values(
        ["State_Code", "Total_Applications"], ascending=[True, False]
    )


def build_affordability_segments(df: pd.DataFrame) -> pd.DataFrame:
    grp = df.groupby(
        ["state_code", "State_Name", "Income_Bracket", "LTI_Affordability_Tier", "Loan_Purpose", "Loan_Type", "Loan_Size_Bracket"],
        as_index=False,
    ).agg(
        Total_Applications=("is_denied", "size"),
        Denied_Applications=("is_denied", "sum"),
        Total_Loan_Amount_USD=("loan_amount", "sum"),
        Sum_Income_USD=("income_usd", "sum"),
        Valid_Income_Count=("income_usd", "count"),
        High_DTI_Count=("high_dti", "sum"),
        Median_Loan_USD=("loan_amount", "median"),
        Median_Interest_Rate_Pct=("rate_clean", "median"),
    )
    grp["Approved_Applications"] = grp["Total_Applications"] - grp["Denied_Applications"]
    grp["Denial_Rate_Pct"] = (grp["Denied_Applications"] / grp["Total_Applications"] * 100).round(2)
    grp["Avg_Loan_USD"] = (grp["Total_Loan_Amount_USD"] / grp["Total_Applications"]).round(0)
    grp["Avg_Income_USD"] = np.where(
        grp["Valid_Income_Count"] > 0,
        (grp["Sum_Income_USD"] / grp["Valid_Income_Count"]).round(0),
        np.nan,
    )
    grp["Median_Interest_Rate_Pct"] = grp["Median_Interest_Rate_Pct"].round(2)
    grp["Total_Loan_Amount_USD"] = grp["Total_Loan_Amount_USD"].round(0)
    grp["Sum_Income_USD"] = grp["Sum_Income_USD"].round(0)

    return grp.rename(columns={"state_code": "State_Code"}).sort_values(
        "Total_Applications", ascending=False
    )


def build_demographic_equity(df: pd.DataFrame) -> pd.DataFrame:
    dims = [
        ("Age Group", "Age_Group"),
        ("Gender", "Gender"),
        ("Race / Ethnicity", "Race_Group"),
        ("Dwelling Type", "Dwelling_Type"),
        ("Occupancy Type", "Occupancy"),
    ]
    frames = []
    for dim_label, col in dims:
        g = df.groupby(["state_code", "State_Name", "Loan_Purpose", col], as_index=False).agg(
            Total_Applications=("is_denied", "size"),
            Denied_Applications=("is_denied", "sum"),
            Total_Exposure_USD=("loan_amount", "sum"),
            Median_Income_USD=("income_usd", "median"),
            Median_Loan_USD=("loan_amount", "median"),
            Median_LTI_Ratio=("lti_ratio", "median"),
            High_DTI_Count=("high_dti", "sum"),
        )
        g.insert(2, "Demographic_Dimension", dim_label)
        g = g.rename(columns={col: "Group_Label", "state_code": "State_Code"})
        g["Approved_Applications"] = g["Total_Applications"] - g["Denied_Applications"]
        g["Denial_Rate_Pct"] = (g["Denied_Applications"] / g["Total_Applications"] * 100).round(2)
        g["High_DTI_Share_Pct"] = (g["High_DTI_Count"] / g["Total_Applications"] * 100).round(2)
        for c in ["Total_Exposure_USD", "Median_Income_USD", "Median_Loan_USD"]:
            g[c] = g[c].round(0)
        g["Median_LTI_Ratio"] = g["Median_LTI_Ratio"].round(2)
        frames.append(g)
    return pd.concat(frames, ignore_index=True)


def build_denial_reasons(df: pd.DataFrame) -> pd.DataFrame:
    denied = df[(df["is_denied"] == 1) & (df["Denial_Reason"] != "Not Applicable")].copy()
    g = denied.groupby(
        ["state_code", "State_Name", "Income_Bracket", "Loan_Purpose", "Denial_Reason"],
        as_index=False,
    ).agg(
        Denied_Applications=("is_denied", "size"),
        Denied_Exposure_USD=("loan_amount", "sum"),
        Median_Income_USD=("income_usd", "median"),
        Median_Loan_USD=("loan_amount", "median"),
        Median_DTI_Pct=("debt_to_income_ratio", "median"),
    )
    g["Denied_Exposure_USD"] = g["Denied_Exposure_USD"].round(0)
    g["Median_Income_USD"] = g["Median_Income_USD"].round(0)
    g["Median_Loan_USD"] = g["Median_Loan_USD"].round(0)
    g["Median_DTI_Pct"] = g["Median_DTI_Pct"].round(2)
    return g.rename(columns={"state_code": "State_Code"}).sort_values(
        "Denied_Applications", ascending=False
    )


def build_stress_scenarios() -> pd.DataFrame:
    df = pd.read_csv(GOLD_DIR / "stress_test_results.csv")
    meta = pd.DataFrame({
        "Scenario": [
            "Baseline (Current)",
            "Mild Recession",
            "Severe Recession",
            "2008-like Housing Crisis",
        ],
        "Scenario_Order": [1, 2, 3, 4],
        "Macro_Shock_Assumptions": [
            "Current Economy (No Shock)",
            "Household Income -10%, DTI +15%",
            "Household Income -25%, DTI +35%, Loan +10%",
            "Household Income -40%, DTI +60%, Home Price -30%, Loan +20%",
        ],
        "LGD_Assumption_Pct": [45.0, 45.0, 45.0, 45.0],
        "Portfolio_Exposure_Billions_USD": [1108.54, 1108.54, 1108.54, 1108.54],
    })
    out = meta.merge(df, on="Scenario", how="left")
    out = out.rename(columns={
        "Mean PD (%)": "Mean_PD_Pct",
        "Median PD (%)": "Median_PD_Pct",
        "PD > 50% (%)": "High_Risk_Share_PD_Over_50_Pct",
        "Expected Loss (LGD=45%)": "Expected_Loss_Pct",
    })
    base_el = out.loc[0, "Expected_Loss_Pct"]
    out["EL_Multiplier_vs_Baseline"] = (out["Expected_Loss_Pct"] / base_el).round(2)
    out["Estimated_Expected_Loss_Billions_USD"] = (
        out["Portfolio_Exposure_Billions_USD"] * out["Expected_Loss_Pct"] / 100.0
    ).round(2)
    return out


def style_workbook(writer: pd.ExcelWriter) -> None:
    header_fill = PatternFill(start_color="1B365D", end_color="1B365D", fill_type="solid")
    header_font = Font(name="Calibri", size=11, bold=True, color="FFFFFF")
    for ws in writer.book.worksheets:
        ws.freeze_panes = "A2"
        ws.auto_filter.ref = ws.dimensions
        for cell in ws[1]:
            cell.fill = header_fill
            cell.font = header_font
            cell.alignment = Alignment(horizontal="center", vertical="center")
        for col_idx, col_cells in enumerate(ws.columns, start=1):
            max_len = max(len(str(c.value or "")) for c in list(col_cells)[:200])
            ws.column_dimensions[get_column_letter(col_idx)].width = min(max(max_len + 3, 12), 42)


def main() -> None:
    CSV_DIR.mkdir(parents=True, exist_ok=True)
    print("1/6 Building Macro Affordability Timeline (2019-2026)...")
    t_macro = build_macro_timeline()

    print("2/6 Loading & cleaning 2.83M HMDA loan records...")
    loans = load_clean_loans()

    print("3/6 Aggregating County Credit Access (CA, TX, FL)...")
    t_county = build_county_summary(loans)

    print("4/6 Aggregating Affordability & Income Segments...")
    t_segments = build_affordability_segments(loans)

    print("5/6 Aggregating Demographic & Housing Equity...")
    t_demo = build_demographic_equity(loans)

    print("6/6 Aggregating Denial Reasons & Stress Test Scenarios...")
    t_denial = build_denial_reasons(loans)
    t_stress = build_stress_scenarios()

    sheets = {
        "01_Macro_Timeline": t_macro,
        "02_County_Access": t_county,
        "03_Affordability_Cube": t_segments,
        "04_Demographic_Equity": t_demo,
        "05_Denial_Reasons": t_denial,
        "06_Stress_Scenarios": t_stress,
    }

    dictionary = pd.DataFrame([
        ("01_Macro_Timeline", len(t_macro), "FRED (Federal Reserve)", "Monthly U.S. macro & affordability series (Jan 2019 – Aug 2026): CPI, Home Prices, Unemployment, 30Y Mortgage Rate, & price-adjusted monthly payment."),
        ("02_County_Access", len(t_county), "CFPB HMDA (2022) + US Census FIPS", "All 379 counties across California (58), Florida (67), and Texas (254) with denial rates, median income, property value, and Price-to-Income ratios."),
        ("03_Affordability_Cube", len(t_segments), "CFPB HMDA (2022)", "Pre-aggregated cube by State × Income Bracket × LTI Tier × Loan Purpose × Loan Type × Ticket Size for instant Tableau slicing."),
        ("04_Demographic_Equity", len(t_demo), "CFPB HMDA (2022)", "Fair-lending & equity breakdown across Age Group, Gender, Race/Ethnicity, Dwelling Type (Site-Built vs Manufactured), and Occupancy."),
        ("05_Denial_Reasons", len(t_denial), "CFPB HMDA (2022)", "Primary mortgage denial reasons (DTI, Credit History, Collateral, Down Payment, etc.) by State, Income Bracket, and Loan Purpose."),
        ("06_Stress_Scenarios", len(t_stress), "XGBoost / Logistic Stress Engine", "Four macro stress scenarios (Baseline → 2008-like Housing Crisis) with PD migration, Expected Loss (LGD=45%), and capital impact."),
    ], columns=["Sheet_Name", "Row_Count", "Source", "Description"])

    for name, df in sheets.items():
        csv_path = CSV_DIR / f"{name}.csv"
        df.to_csv(csv_path, index=False)
        print(f"  Saved {csv_path.name}: {len(df):,} rows x {len(df.columns)} cols")

    with pd.ExcelWriter(XLSX_PATH, engine="openpyxl") as writer:
        dictionary.to_excel(writer, sheet_name="00_Data_Dictionary", index=False)
        for name, df in sheets.items():
            df.to_excel(writer, sheet_name=name, index=False)
        style_workbook(writer)

    print(f"\nExcel Data Pack saved -> {XLSX_PATH} ({XLSX_PATH.stat().st_size / 1024:.1f} KB)")

    # Print verified storytelling insights for the Tableau guide
    print("\n================ FACT-CHECKED STORYTELLING INSIGHTS ================")
    print(f"Total HMDA records (2022 CA/TX/FL): {len(loans):,} | Denied: {loans['is_denied'].sum():,} ({loans['is_denied'].mean()*100:.2f}%)")
    print("\nBy State:")
    st = loans.groupby("State_Name").agg(
        apps=("is_denied", "size"),
        denial_pct=("is_denied", lambda s: round(s.mean()*100, 2)),
        med_inc=("income_usd", "median"),
        med_prop=("property_value_clean", "median"),
        med_pti=("pti_ratio", "median"),
    )
    print(st.to_string())

    print("\nBy Income Bracket:")
    inc = loans.groupby("Income_Bracket").agg(
        apps=("is_denied", "size"),
        denial_pct=("is_denied", lambda s: round(s.mean()*100, 2)),
        med_lti=("lti_ratio", "median"),
    )
    print(inc.to_string())

    print("\nTop 6 Denial Reasons:")
    dr = loans[(loans["is_denied"] == 1) & (loans["Denial_Reason"] != "Not Applicable")]["Denial_Reason"].value_counts()
    dr_pct = (dr / dr.sum() * 100).round(2)
    print(pd.DataFrame({"count": dr, "share_pct": dr_pct}).head(6).to_string())

    print("\nBy Age Group:")
    ag = loans[loans["Age_Group"].isin(AGE_ORDER)].groupby("Age_Group").agg(
        apps=("is_denied", "size"),
        denial_pct=("is_denied", lambda s: round(s.mean()*100, 2)),
        med_inc=("income_usd", "median"),
    ).reindex(AGE_ORDER)
    print(ag.to_string())

    print("\nBy Race (Top 5 Reported):")
    rc = loans[~loans["Race_Group"].isin(["Not Provided", "Not Applicable"])].groupby("Race_Group").agg(
        apps=("is_denied", "size"),
        denial_pct=("is_denied", lambda s: round(s.mean()*100, 2)),
        med_inc=("income_usd", "median"),
    ).sort_values("apps", ascending=False)
    print(rc.to_string())

    print("\nBy Gender (Male vs Female):")
    gn = loans[loans["Gender"].isin(["Male", "Female"])].groupby("Gender").agg(
        apps=("is_denied", "size"),
        denial_pct=("is_denied", lambda s: round(s.mean()*100, 2)),
        med_inc=("income_usd", "median"),
    )
    print(gn.to_string())

    print("\nBy Dwelling Type:")
    dw = loans.groupby("Dwelling_Type").agg(
        apps=("is_denied", "size"),
        denial_pct=("is_denied", lambda s: round(s.mean()*100, 2)),
        med_inc=("income_usd", "median"),
    ).sort_values("apps", ascending=False)
    print(dw.to_string())

    print("\nMacro Highlights (Jan 2019 vs Peak vs Aug 2026):")
    print(t_macro.loc[
        t_macro["Date"].isin(["2019-01-31", "2020-04-30", "2021-01-31", "2022-07-31", "2023-10-31", "2026-08-31"]),
        ["Date", "Unemployment_Rate_Pct", "CPI_Indexed_2019_100", "Home_Price_Indexed_2019_100", "Mortgage_30Y_Rate_Pct", "Est_Monthly_Payment_PriceAdjusted_USD"]
    ].to_string(index=False))


if __name__ == "__main__":
    main()
