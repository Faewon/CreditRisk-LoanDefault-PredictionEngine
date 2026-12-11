# Business Problem & Business Questions — Credit Risk & Housing Affordability Tableau Suite

> **Project:** [CreditRisk-LoanDefault-PredictionEngine](https://github.com/Faewon/CreditRisk-LoanDefault-PredictionEngine)  
> **Deliverables:** `CreditRisk_Housing_Affordability_Dashboard.twbx` (6 tabs) · `Macro_Affordability_Squeeze_2019_2026.twbx` (3 tabs) · `CreditRisk_Tableau_DataPack.xlsx`  
> **Data Coverage:** `2,758,435` verified CFPB HMDA mortgage filings (`379` counties across CA, FL, TX) · `92` monthly Federal Reserve FRED macro observations (`Jan 2019 – Aug 2026`)

---

## 1. Executive Framing

- **Core Business Question:**  
  *Where, why, and for whom is the U.S. housing market becoming unaffordable—and how do rising mortgage rates, surging home prices, and strict underwriting rules lock working households out of credit while exposing lenders to recession default risk?*

- **Core Business Problem:**  
  Both **financial institutions** and **public labor/cost-of-living researchers** make high-stakes decisions using fragmented, noisy, or overly aggregated data. Headline national averages hide severe county-level affordability squeezes, fair-lending disparities, and tail-risk default exposure—while raw government datasets (`471 MB` CFPB HMDA filings + FRED macro feeds) contain silent unit mismatches and geographic imputation bugs that distort analysis if left unaudited.

---

## 2. Four Business Problems Solved

### Problem 1 — Blind Underwriting & Mispriced Macroeconomic Default Risk *(Banks & Lenders)*
- **The Pain Point:** Static underwriting cutoffs (such as a flat `>43%` Debt-to-Income rule) fail to separate borrowers who are structurally high-risk from households temporarily stretched by local housing costs. Meanwhile, historically low post-pandemic delinquencies create a false sense of security that causes lenders to under-reserve for recession shocks.
- **How This Suite Solves It:** Connects automated loan-level risk scoring (**XGBoost**, `~12 ms` latency, `0.9973 AUC`) with a transparent **Logistic Regression macroeconomic stress-testing framework** and interactive Tableau macro curves.
- **Quantified Proof:** Monthly mortgage payments jumped **`+110%` to `$3,179/mo`** since 2019, kept in check only by a tight labor market (**`4.1%` unemployment**). Under a 2008-style recession shock, modeled Expected Loss more than doubles (**`20.38% → 44.38%`**, `2.18×`), giving risk teams clear evidence to size capital buffers before defaults spike.

### Problem 2 — Hidden Fair-Lending & ECOA Compliance Exposure *(Risk & Compliance Teams)*
- **The Pain Point:** A seemingly routine portfolio headline (`25.3%` overall denial rate) masks sharp approval gaps across income brackets, collateral types, loan purposes, and applicant demographics—creating serious Equal Credit Opportunity Act (ECOA) and Fair Housing reputational and regulatory risk.
- **How This Suite Solves It:** Breaks down `2.76M` applications across strictly weighted, additive county cubes so compliance and fair-lending officers can audit rejection gaps across every filter combination without Simpson's-paradox aggregation errors.
- **Quantified Proof:**
  - **Income Barrier:** Households earning **`<$50K`** are denied at **`48.9%`** (`+23.7 pp` above the `25.3%` portfolio average).
  - **Underwriting Gatekeeper:** **Debt-to-Income (DTI)** is the single largest rejection driver, accounting for **`33.7%`** (1 in 3) of all denials.
  - **Dwelling & Gender Gaps:** **Manufactured homes** face a **`61.5%`** denial rate (`2.6×` site-built homes), discretionary loans (Home Improvement / Other) exceed **`45%`**, and **female applicants (`26.6%`)** experience higher rejection than **male applicants (`24.2%`)**.

### Problem 3 — Unreliable, Unusable Public Housing & Cost-of-Living Data *(Market Research & Advocacy Teams)*
- **The Pain Point:** Raw public datasets (CFPB HMDA, U.S. Census FIPS, Federal Reserve FRED) are too large, fragmented, and error-prone for research, living-wage, or journalism teams to use directly in public dashboards.
- **Real Upstream Traps Caught & Fixed in This Project:**
  1. **Unit Mismatch:** Raw HMDA reports borrower `income` in `$1,000s` (`$K`) while `property_value` and `loan_amount` are in `$USD`—which breaks Price-to-Income ratios by `1,000×` if uncorrected.
  2. **Silent FIPS Corruption:** Upstream median imputation assigned Florida county `FIPS 12071` (Lee County) to **`20,625` California and Texas rows** with missing county codes.
  3. **Duplicate County Names:** `20` county names repeat across CA, FL, and TX (e.g., *Orange County*, *Lake County*, *Jefferson County*), silently collapsing distinct counties if grouped by county name alone.
- **How This Suite Solves It:** Delivers an audited **`CreditRisk_Tableau_DataPack.xlsx`** (340 KB, 7 sheets) and two self-contained `.twbx` workbooks with **`379/379` verified counties**, composite `State + County` keys, and embedded methodology documentation ready for publication.

### Problem 4 — Disconnect Between Headline CPI Inflation & Real Household Housing Squeeze *(Cost-of-Living & Living-Wage Research)*
- **The Pain Point:** Headline Consumer Price Index (CPI) inflation understates the true shelter burden faced by working families, leading employers, policymakers, and living-wage researchers to misjudge local affordability gaps.
- **How This Suite Solves It:** Indexes home prices and CPI to a common `Jan 2019 = 100` baseline and pairs national macro pressure with county-level Price-to-Income multiples across 379 counties.
- **Quantified Proof:** From Jan 2019 to Aug 2026, **home prices (`+64.9%`) outpaced general CPI (`+31.8%`) more than 2-to-1**, while county affordability multiples diverge sharply by state (**California `5.6×`** vs. **Florida `3.8×`** and **Texas `3.3×`**).

---

## 3. Business Question Matrix (Workbook & Tab Mapping)

### Workbook 1: [`CreditRisk_Housing_Affordability_Dashboard.twbx`](CreditRisk_Housing_Affordability_Dashboard.twbx)
*Focus: Micro-level mortgage access, local affordability, and housing equity across 2,758,435 filings in 379 counties.*

| Tab | Business Question Solved | Data-Backed Answer | Decision / Action Enabled |
| :--- | :--- | :--- | :--- |
| **Overview** | Where are mortgage denials concentrated geographically across CA, FL, and TX? | **`25.3%`** overall denial rate across **`$1,088.3B`** in filings (**`4.5×`** Price-to-Income), with elevated hotspots in border, rural, and lower-income counties. | Prioritize county-level underwriting reviews, local housing outreach, and regional policy research. |
| **Income** | How sharply does household income determine approval—and what is the #1 rejection barrier? | **`<$50K`** households are denied at **`48.9%`** (`+23.7 pp` vs. average); **Debt-to-Income** drives **`33.7%`** of all denials. | Evaluate alternative DTI / residual-income underwriting criteria and target financial literacy or down-payment programs. |
| **Prices** | Which local markets are most stretched relative to local borrower incomes? | **California averages `5.6×`** Price-to-Income vs. **Florida (`3.8×`)** and **Texas (`3.3×`)**, separating high-price coastal markets from credit-barrier markets. | Differentiate regional housing-affordability interventions (supply/subsidy in coastal CA vs. credit access in lower-income counties). |
| **Equity** | Are there structural credit disparities by dwelling type, loan purpose, or applicant gender? | **Manufactured homes `61.5%`** (`2.6×` site-built), discretionary loans **`>45%`**, **Female `26.6%`** vs. **Male `24.2%`**. | Trigger Fair Lending / ECOA disparate-impact audits and review manufactured-housing financing policies. |
| **Data Table** | Which exact counties require immediate operational, lending, or policy intervention? | Ranks all **`379` counties** with exportable applications, denial rate, average income, property value, and Price-to-Income. | Export exact county shortlists directly to Excel/CSV for field teams, regulators, or journalists. |
| **Notes** | Can stakeholders trust these metrics for executive, regulatory, or public citation? | Full formula registry (`SUM(Denied)/SUM(Total)`), unit normalization (`$K → $USD`), and `20,625`-row FIPS cleanup disclosure. | Provide transparent audit lineage for peer review, compliance sign-off, and public publication. |

---

### Workbook 2: [`Macro_Affordability_Squeeze_2019_2026.twbx`](Macro_Affordability_Squeeze_2019_2026.twbx)
*Focus: Macro-level post-2019 inflation, rate transmission, payment shock, and recession default risk.*

| Tab | Business Question Solved | Data-Backed Answer | Decision / Action Enabled |
| :--- | :--- | :--- | :--- |
| **Inflation** | Did housing costs simply track general inflation after COVID-19, or structurally decouple? | **Home prices (`+64.9%`)** outpaced **general CPI (`+31.8%`)** more than **2-to-1** (`Jan 2019 – Aug 2026`). | Recalibrate living-wage, cost-of-living, and shelter-burden benchmarks beyond headline CPI. |
| **Payments** | Why haven't surging monthly mortgage costs caused mass defaults yet—and what happens if unemployment rises? | Price-adjusted monthly payments surged **`+110%` to `$3,179/mo`**, cushioned by **`4.1%` unemployment**; a 2008-style recession doubles Expected Loss (**`20.4% → 44.4%`**). | Size counter-cyclical loan-loss reserves (IFRS 9 / CECL) and monitor unemployment as the primary delinquency trigger. |
| **Notes** | How are 2019 base indices, monthly payment estimates, and LGD stress shocks calculated? | Documents FRED series IDs, `Jan 2019 = 100` re-indexing, and `LGD = 45%` stress-test assumptions. | Ensure full reproducibility and transparent assumptions for macro risk committees and public readers. |

---

## 4. Stakeholder Playbook

| Stakeholder | Primary Pain Point Addressed | Starting Tab(s) | Key Outcome |
| :--- | :--- | :--- | :--- |
| **Credit Risk & Portfolio Executives** | Under-reserved tail risk under rate & unemployment shocks | `Macro: Payments` → `HMDA: Overview` | Quantify capital buffer exposure (`20.4% → 44.4%` EL) and geographic concentration across `$1.09T` in filings. |
| **Fair-Lending & Compliance Officers** | Undetected ECOA / Fair Housing disparate impact | `HMDA: Equity` → `HMDA: Income` | Flag high-disparity segments (manufactured homes `61.5%`, `<$50K` `48.9%`, gender gap) with exact weighted math. |
| **Market & Living-Wage Researchers** | Headline CPI hiding local shelter & cost-of-living squeeze | `Macro: Inflation` → `HMDA: Prices` → `HMDA: Data Table` | Document the 2-to-1 housing-vs-CPI gap (`+64.9%` vs. `+31.8%`) and export verified 379-county affordability tables. |
| **Policy Analysts & Data Journalists** | Uncleaned, opaque public housing datasets | `HMDA: Notes` → `HMDA: Overview` | Publish transparent, fact-checked housing-access visuals backed by an audited Excel data pack and methodology log. |

---

## 5. Related Documentation

- **Metric Formulas & Data-Quality Audit:** [`METHODOLOGY_DATA_DICTIONARY.md`](METHODOLOGY_DATA_DICTIONARY.md)
- **Editorial Design & Tableau Public Publishing Guide:** [`TABLEAU_BUILD_GUIDE.md`](TABLEAU_BUILD_GUIDE.md)
- **Banking Business Requirements Document (BRD):** [`../../C. BA Artifacts/BRD_Credit_Appraisal.md`](../../C.%20BA%20Artifacts/BRD_Credit_Appraisal.md)
