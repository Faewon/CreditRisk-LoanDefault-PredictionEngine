# Methodology & Data Dictionary — CreditRisk Tableau Suite

> **Dashboard Suite:** `CreditRisk-LoanDefault-PredictionEngine` (Tableau Senior Production Suite)  
> **Data As-Of / Freshness:** CFPB HMDA 2022 Release · Federal Reserve FRED (Jan 2019 – Aug 2026)  
> **Grain & Coverage:** `2,759,167` verified-county mortgage applications across `379` U.S. counties (CA: 58, FL: 67, TX: 254) + `92` monthly macro observations

---

## 1. Data Sources & Lineage

| Mart / Workbook | Source | Grain | Row Count | Release / Freshness |
| :--- | :--- | :--- | :---: | :--- |
| `tableau_credit_access_v3.csv` | CFPB HMDA (2022) + U.S. Census FIPS | State × County × Income × Purpose × Dwelling × Gender × Denial Reason | `129,622` | 2022 HMDA Release |
| `tableau_macro_timeline_v2.csv` | Federal Reserve (FRED) | Monthly U.S. National Macro Series | `92` | Jan 2019 – Aug 2026 |
| `06_Stress_Scenarios.csv` | Logistic Regression Stress Engine | Macro Shock Scenario (LGD = 45%) | `4` | Internal Model Run |

## 2. Official Metric & KPI Definitions

| Metric Name | Tableau Formula | Format | Business Definition |
| :--- | :--- | :--- | :--- |
| `Denial Rate` | `SUM([Denied Applications]) / SUM([Total Applications])` | `0.0%` | Strictly weighted rejection share across any filter combination |
| `High DTI Share` | `SUM([High DTI Applications]) / SUM([Total Applications])` | `0.0%` | Share of applicants with Debt-to-Income strictly above 43% |
| `Avg Applicant Income` | `IF SUM([Valid Income Count]) > 0 THEN SUM([Sum Income USD]) / SUM([Valid Income Count]) END` | `$#,##0` | Weighted mean annual borrower income in USD (excluding missing/extreme outliers) |
| `Avg Property Value` | `IF SUM([Valid Property Count]) > 0 THEN SUM([Sum Property Value USD]) / SUM([Valid Property Count]) END` | `$#,##0` | Weighted mean collateral property value in USD |
| `Price-to-Income` | `Avg Property Value / Avg Applicant Income` | `0.0"x"` | Housing affordability multiple (higher = tighter household stretch) |
| `Home Price Gain Since 2019` | `SUM(IF [Is Latest Month] = 1 THEN ([Home Price Index 2019 Base] - 100) / 100 END)` | `+0.0%` | Honest August 2026 actual vs. January 2019 baseline (`+64.9%`) |
| `CPI Gain Since 2019` | `SUM(IF [Is Latest Month] = 1 THEN ([CPI Index 2019 Base] - 100) / 100 END)` | `+0.0%` | Honest August 2026 actual vs. January 2019 baseline (`+31.8%`) |

## 3. Upstream Data-Quality Audit & Known Caveats

- **HMDA Income Unit Normalization:** HMDA reports borrower `income` in thousands of dollars (`$K`), whereas `loan_amount` and `property_value` are in `$USD`. All incomes were scaled by `1,000` before calculating Loan-to-Income and Price-to-Income ratios.
- **Geographic FIPS Integrity (`379/379` Verified):** Upstream Silver median imputation assigned Florida FIPS `12071` (Lee County) to `20,625` California and Texas rows with missing county codes. Those cross-state artifacts were excluded prior to county aggregation so `100%` of mapped rows match official State FIPS prefixes (`CA: 06`, `FL: 12`, `TX: 48`).
- **Composite Geographic Keys:** `20` county names repeat across CA, FL, and TX (e.g., *Orange County*, *Lake County*, *Jefferson County*). All county counts and tooltips use composite `State Name + County Name` pairs (`379` total).
- **Automated Verification:** Both datasets passed `audit_dataset.py` (`0 failures, 0 warnings`) and both packaged `.twbx` workbooks passed `verify_twbx.py` (`0 failures`, `0` calculated-field issues, `0` broken navigation buttons).
