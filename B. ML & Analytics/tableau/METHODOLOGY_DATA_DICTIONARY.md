# Methodology & Data Dictionary — CreditRisk Tableau Suite

> **Dashboard Suite:** `CreditRisk-LoanDefault-PredictionEngine` (Tableau Senior Production Suite)  
> **Data As-Of / Freshness:** CFPB HMDA 2022 Release · Federal Reserve FRED (Jan 2019 – Aug 2026)  
> **Grain & Coverage:** `2,758,435` verified-county mortgage applications across `379` U.S. counties (CA: 58, FL: 67, TX: 254) + `92` monthly macro observations  
> **Related:** [`BUSINESS_PROBLEM_AND_QUESTIONS.md`](BUSINESS_PROBLEM_AND_QUESTIONS.md) · [`TABLEAU_BUILD_GUIDE.md`](TABLEAU_BUILD_GUIDE.md)

---

## 1. Data Sources & Lineage

| Deliverable / Mart | Source | Grain | Row Count | Release / Freshness |
| :--- | :--- | :--- | :---: | :--- |
| `CreditRisk_Housing_Affordability_Dashboard.twbx` *(embedded HMDA cube)* | CFPB HMDA (2022) + U.S. Census FIPS | State × County × Income × Purpose (5 clean purposes) × Dwelling × Gender × Denial Reason | `2,758,435` filings (`379` counties) | 2022 HMDA Release |
| `Macro_Affordability_Squeeze_2019_2026.twbx` *(embedded from `01_Macro_Timeline.csv`)* | Federal Reserve (FRED) | Monthly U.S. National Macro Series (`MONTHTRUNC(Date)`) | `92` months | Jan 2019 – Aug 2026 |
| `02_County_Access.csv` | CFPB HMDA (2022) + U.S. Census FIPS | Composite `State Name + County Name` | `379` | 2022 HMDA Release |
| `03_Affordability_Cube.csv` | CFPB HMDA (2022) | State × Income Tier × Purpose × Dwelling × Gender | `3,504` | 2022 HMDA Release |
| `06_Stress_Scenarios.csv` | Logistic Regression Stress Engine | Macro Shock Scenario (`LGD = 45%`) | `4` | Internal Model Run |

---

## 2. Official Metric & KPI Definitions

| Metric Name | Tableau Formula | Format | Business Definition |
| :--- | :--- | :---: | :--- |
| `Denial Rate` | `IF SUM([Total Applications]) > 0 THEN SUM([Denied Applications]) / SUM([Total Applications]) END` | `0.0%` | Strictly weighted rejection share across any filter combination |
| `Portfolio Avg Denial Rate` | `TOTAL(SUM([Denied Applications])) / TOTAL(SUM([Total Applications]))` | `0.0%` | True volume-weighted portfolio reference benchmark (`25.3%`) |
| `High DTI Share` | `IF SUM([Total Applications]) > 0 THEN SUM([High DTI Applications]) / SUM([Total Applications]) END` | `0.0%` | Share of applicants with Debt-to-Income strictly above 43% |
| `Avg Applicant Income` | `IF SUM([Valid Income Count]) > 0 THEN SUM([Sum Income USD]) / SUM([Valid Income Count]) END` | `$#,##0` | Weighted mean annual borrower income in USD (excluding missing/extreme outliers) |
| `Avg Property Value` | `IF SUM([Valid Property Count]) > 0 THEN SUM([Sum Property Value USD]) / SUM([Valid Property Count]) END` | `$#,##0` | Weighted mean collateral property value in USD |
| `Price-to-Income` | `[Avg Property Value] / [Avg Applicant Income]` | `0.0"x"` | Housing affordability multiple (higher = tighter household stretch) |
| `Home Price Gain Since 2019` | `SUM(IF [Is Latest Flag] = 1 THEN ([Home Price Index 2019 Base] - 100) / 100 END)` | `+0.0%` | Honest August 2026 actual vs. January 2019 baseline (`+64.9%`) |
| `CPI Gain Since 2019` | `SUM(IF [Is Latest Flag] = 1 THEN ([CPI Index 2019 Base] - 100) / 100 END)` | `+0.0%` | Honest August 2026 actual vs. January 2019 baseline (`+31.8%`) |
| `Est Payment USD` | Price-adjusted 30Y fixed monthly P&I estimate (`$3,179/mo` in Aug 2026) | `$#,##0` | Monthly payment shock combining 30Y mortgage rate and home price appreciation (`+110%` vs. Jan 2019) |

---

## 3. Upstream Data-Quality Audit & Known Caveats

- **HMDA Income Unit Normalization:** HMDA reports borrower `income` in thousands of dollars (`$K`), whereas `loan_amount` and `property_value` are in `$USD`. All incomes were scaled by `1,000` before calculating Loan-to-Income and Price-to-Income ratios.
- **Geographic FIPS Integrity (`379/379` Verified):** Upstream Silver median imputation assigned Florida FIPS `12071` (Lee County) to `20,625` California and Texas rows with missing county codes. Those cross-state artifacts were excluded prior to county aggregation so `100%` of mapped rows match official State FIPS prefixes (`CA: 06`, `FL: 12`, `TX: 48`).
- **Composite Geographic Keys:** `20` county names repeat across CA, FL, and TX (e.g., *Orange County*, *Lake County*, *Jefferson County*). All county counts and tooltips use composite `State Name + County Name` pairs (`379` total).
- **Clean 5-Purpose HMDA Scope:** Sparse/unclassified `Not Applicable` loan-purpose rows (`732` filings) were excluded from the interactive Tableau cube (`2,758,435` clean filings) so the `Purpose` filter cleanly presents the 5 substantive mortgage purposes (`Home Purchase`, `Refinancing`, `Cash-Out Refinancing`, `Home Improvement`, `Other Purpose`).
- **Automated Verification:** Both packaged `.twbx` workbooks passed XSD/XML validation (`0` calculated-field issues, `72/72` valid navigation buttons, `9/9` mobile phone layouts) and pixel-level Tableau Desktop 2026.3 QA.
