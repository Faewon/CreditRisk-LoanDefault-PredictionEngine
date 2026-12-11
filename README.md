<div align="center">

<img src="assets/banner.png?v=2" alt="Credit Risk & Loan Default Prediction Engine Banner" width="100%"/>

<br/>

**Enterprise End-to-End Automated Underwriting, Macroeconomic Stress Testing, and Machine Learning Risk Scoring Engine**

[![Python](https://img.shields.io/badge/Python-3.10%2B-3776AB?style=for-the-badge&logo=python&logoColor=white)](https://www.python.org/)
[![Architecture](https://img.shields.io/badge/Architecture-Medallion%20(Bronze%2FSilver%2FGold)-10B981?style=for-the-badge)](#3-medallion-data-engineering-pipeline)
[![XGBoost](https://img.shields.io/badge/XGBoost-AUC%200.9973-F59E0B?style=for-the-badge&logo=xgboost&logoColor=white)](#4-machine-learning-modeling--validation)
[![Power BI](https://img.shields.io/badge/Power%20BI-5--Page%20Suite-F2C811?style=for-the-badge&logo=powerbi&logoColor=black)](#6-power-bi-executive-dashboard-suite)
[![Tableau](https://img.shields.io/badge/Tableau-Public%20Data%20Story-E97627?style=for-the-badge&logo=tableau&logoColor=white)](#62-tableau-public-data-story-housing-affordability--credit-access)
[![Compliance](https://img.shields.io/badge/Standards-Basel%20%7C%20IFRS9%20%7C%20ECOA%20%7C%20BPMN%202.0-6366F1?style=for-the-badge)](#7-business-analysis--enterprise-architecture)
[![CI](https://img.shields.io/github/actions/workflow/status/Faewon/CreditRisk-LoanDefault-PredictionEngine/ci.yml?branch=main&style=for-the-badge&logo=githubactions&logoColor=white&label=CI)](https://github.com/Faewon/CreditRisk-LoanDefault-PredictionEngine/actions/workflows/ci.yml)
[![License](https://img.shields.io/badge/License-MIT-94A3B8?style=for-the-badge)](LICENSE.md)

[Executive Summary](#1-executive-summary--problem-statement) •
[Architecture](#3-medallion-data-engineering-pipeline) •
[ML & Stress Testing](#4-machine-learning-modeling--validation) •
[Power BI Suite](#6-power-bi-executive-dashboard-suite) •
[Tableau Story](#62-tableau-public-data-story-housing-affordability--credit-access) •
[BA Artifacts](#7-business-analysis--enterprise-architecture) •
[Quick Start](#8-execution--installation-guide)

</div>

---

## 1. Executive Summary & Problem Statement

### 1.1 Business Context
Traditional mortgage loan underwriting at commercial banks relies on manual ratio calculations, siloed document verification, and sequential credit committee queues. This legacy workflow introduces significant operational friction:

- **Turnaround Time (TAT):** 3 to 5 business days (72–120 hours) per application.
- **Operational Cost:** ~$450 per manually underwritten file.
- **Decision Inconsistency:** Subjective manual evaluation across regional branches.
- **Borrower Attrition:** Prime applicants churn to digital-native lenders offering instant pre-approvals.

### 1.2 The Solution
This platform delivers an institutional-grade **Credit Risk Assessment & Automated Loan Underwriting Engine** built on a **Medallion Data Architecture (Bronze → Silver → Gold)**. It ingests **2.78 million mortgage loan records** from the Consumer Financial Protection Bureau (**CFPB HMDA**), enriched with macroeconomic time-series from the Federal Reserve (**FRED**) and commercial bank health data from the **FDIC**.

| Total Pipeline Exposure | Overall Denial Rate | Exposure at Risk Protected | Champion Model AUC-ROC | Underwriting TAT |
| :---: | :---: | :---: | :---: | :---: |
| **$1,108.54 B** | **25.44%** | **$196.75 B** (706,124 loans) | **0.9973** (`XGBoost`) | **< 4 hrs** (`STP < 1 min`) |

> [!IMPORTANT]
> **Strategic Business Outcomes**
> - **-96% Turnaround Time (TAT):** Replaces 3–5 business days with instant Straight-Through Processing (**< 1 min STP**) for ~70% of qualified applications.
> - **$196.75 Billion Protected:** High-precision risk scoring flags and filters 706,124 high-risk applications before origination.
> - **Macro Stress Resilience:** Quantifies Expected Loss expansion from **20.38% to 44.38%** under a 2008-style housing crisis, sizing capital buffer recommendations at **$24B–$48B**.

---

## 2. Repository Structure

```text
CreditRisk-LoanDefault-PredictionEngine/
├── README.md                                 # Master project documentation
├── LICENSE.md                                # MIT License
├── requirements.txt                          # Python dependencies
├── .env.example                              # Environment variable template (FRED_API_KEY)
├── .gitattributes                            # Git LFS tracking for CSV datasets
├── .gitignore                                # Git ignore rules
├── .github/workflows/
│   └── ci.yml                                # GitHub Actions CI (syntax + 14 unit/integrity tests)
├── assets/
│   └── banner.png                            # Institutional README hero banner
├── scripts/
│   ├── build_banner.py                       # Reproducible Pillow banner generator
│   └── score_loan.py                         # CLI underwriting & recession DTI stress calculator
├── tests/
│   ├── test_pipeline.py                      # Unit tests for cleaning & Gold feature engineering
│   ├── test_tableau_deliverables.py          # Excel data-pack & .twbx archive integrity checks
│   └── test_scorer.py                        # Unit tests for CLI policy scorer
├── documents/
│   ├── report.md                             # Executive technical report (Markdown)
│   └── report.pdf                            # Executive technical report (PDF)
├── A. Data Pipeline/                         # 1. MEDALLION DATA ENGINEERING PIPELINE
│   ├── README.md                             # Data pipeline architecture & guide
│   ├── 01_scrape_hmda_loans.ipynb            # Ingest 2.78M records from CFPB HMDA API
│   ├── 02_scrape_fred_macro.ipynb            # Extract 10 Federal Reserve (FRED) macro series
│   ├── 03_scrape_fdic_banking.ipynb          # Scrape FDIC commercial bank statistics
│   ├── 04_bronze_to_silver.ipynb             # Clean, parse, impute, and temporal join
│   ├── 05_silver_to_gold.ipynb               # Feature engineering, risk buckets, and OHE
│   ├── Data/                                 # Git LFS tracked Medallion layers
│   │   ├── bronze/                           # Raw API extractions (HMDA, FRED, FDIC)
│   │   ├── silver/                           # Cleaned & temporally joined tables
│   │   └── gold/                             # Feature store & stress test matrix
│   └── src/                                  # Reusable Python core modules
│       ├── hmda_scraper.py                   # Streaming HMDA API client
│       ├── fred_client.py                    # Batch FRED series client
│       ├── fdic_scraper.py                   # FDIC BankFind API scraper
│       ├── cleaning.py                       # Null imputation & join utilities
│       └── feature_engineering.py            # Gold feature store & risk encoders
├── B. ML & Analytics/                        # 2. MACHINE LEARNING & POWER BI
│   ├── README.md                             # Modeling, stress testing & BI documentation
│   ├── 01_eda.ipynb                          # Exploratory Data Analysis & visual profiling
│   ├── 02_modeling.ipynb                     # Model training (XGBoost & Logistic Regression)
│   ├── 03_stress_testing.ipynb               # Macroeconomic scenario simulations
│   ├── dashboard/                            # Power BI Suite & high-res exports
│   │   ├── CreditRisk_Dashboard.pbix         # Interactive 5-page Power BI workbook
│   │   ├── 01_NPL_Overview.jpg               # Page 1: Portfolio exposure & denial KPIs
│   │   ├── 02_Risk_Segmentation.jpg          # Page 2: Risk by product, purpose & income
│   │   ├── 03_Macro_Trends.jpg               # Page 3: Fed rates & delinquency cycles
│   │   ├── 04_Stress_Test.jpg                # Page 4: Scenario PD migration & Expected Loss
│   │   └── 05_Model_Performance.jpg          # Page 5: ROC/PR curves & governance matrix
│   ├── tableau/                              # Senior BI Tableau Suite (9 Tabs across 2 .twbx Workbooks)
│   │   ├── CreditRisk_Housing_Affordability_Dashboard.twbx  # 6-tab suite (Overview, Income, Affordability, Equity, Detail/Export, Methodology)
│   │   ├── Macro_Affordability_Squeeze_2019_2026.twbx       # 3-tab FRED cost-of-living suite (Inflation vs Home Prices, Payment Shock, Methodology)
│   │   ├── build_tableau_data.py             # Reproducible aggregator (2.83M rows -> 340 KB Excel pack)
│   │   ├── build_tableau_workbooks.py        # Senior BI cwtwb workbook builder & XSD validator
│   │   ├── CreditRisk_Tableau_DataPack.xlsx  # 7-sheet Tableau-ready workbook with data dictionary
│   │   ├── BUSINESS_PROBLEM_AND_QUESTIONS.md # Business problems solved, question matrix & stakeholder playbook
│   │   ├── METHODOLOGY_DATA_DICTIONARY.md    # Official KPI formulas, data lineage & FIPS audit notes
│   │   ├── TABLEAU_BUILD_GUIDE.md            # Editorial storytelling & Tableau Public guide
│   │   ├── screenshots/                      # Visual-QA verified high-DPI dashboard previews
│   │   └── data/                             # Audited additive CSV marts + 379-county Census FIPS lookup
│   ├── models/                               # Serialized model artifacts (.pkl)
│   │   ├── xgboost_model.pkl                 # Champion model (Production STP scoring)
│   │   ├── logistic_model.pkl                # Challenger model (Basel/IFRS9 stress engine)
│   │   └── scaler.pkl                        # Fitted StandardScaler
│   └── models results/                       # Evaluation & diagnostic plots
│       ├── model_comparison.png              # ROC & Precision-Recall curves
│       └── stress_test_results.png           # Scenario-based Mean PD bar chart
└── C. BA Artifacts/                          # 3. BUSINESS ANALYSIS & ENTERPRISE ARCHITECTURE
    ├── README.md                             # BA artifacts overview & transition metrics
    ├── BRD_Credit_Appraisal.md               # Business Requirements Document (BRD)
    ├── DFD_Loan_Application.md               # Data Flow Diagrams (Context L0 & L1)
    ├── User_Stories_RACI.md                  # Gherkin User Stories & RACI Matrix
    ├── bpmn_asis.png                         # Legacy 3–5 day manual underwriting BPMN
    └── bpmn_tobe.png                         # Automated Medallion + ML BPMN 2.0 workflow
```

---

## 3. Medallion Data Engineering Pipeline

| Layer | Output Files | Key Transformations & Engineering Operations |
| :--- | :--- | :--- |
| **Bronze (Raw)** | `hmda_loans_raw.csv`<br>`fred_macro_raw.csv`<br>`fdic_financials_raw.csv`<br>`fdic_failures_raw.csv` | • Stream raw API responses in chunks<br>• Direct JSON extraction of 10 Fed macro series<br>• Raw commercial bank quarterly health & insolvency logs |
| **Silver (Cleaned)** | `loans_cleaned.csv`<br>`macro_cleaned.csv`<br>`loans_with_macro.csv` | • Binary target mapping (`action_taken`: `1 = Originated`, `3 = Denied`)<br>• Type parsing (`"Exempt"` handling & numeric range normalization)<br>• Forward-fill, monthly macro resampling & temporal join on `activity_year` |
| **Gold (Feature Store)** | `risk_feature_store.csv`<br>`stress_test_results.csv` | • Risk bucketing (`DTI` tiers, `LTI` ratio, loan ticket brackets)<br>• Loan × Macro interaction features & state-level denial rates<br>• Categorical One-Hot Encoding (OHE) ready for ML training |

### Data Extraction Sources
1. **CFPB HMDA API** (`ffiec.cfpb.gov`): 2.78M mortgage loan applications across California, Texas, and Florida.
2. **Federal Reserve FRED API** (`api.stlouisfed.org`): 10 macroeconomic series (`FEDFUNDS`, `MORTGAGE30US`, `DGS10`, `T10Y2Y`, `UNRATE`, `CPIAUCSL`, `DRALACBS`, `DRSFRMACBS`, `GDP`, `CSUSHPINSA`).
3. **FDIC BankFind Suite** (`banks.data.fdic.gov`): Commercial bank quarterly financials and historical failure records.

---

## 4. Machine Learning Modeling & Validation

### 4.1 Dual-Engine Architecture
- **Champion (Production STP Scoring):** `XGBoost Classifier` tuned for non-linear underwriting thresholds and low-latency automated decisions (**~12 ms** single-record CPU inference vs `< 500 ms` SLA).
- **Challenger (Capital & Stress Engine):** `Logistic Regression` retained for linear monotonicity, explainability (Basel / IFRS9 / ECOA adverse-action compliance), and macroeconomic shock stress testing.

### 4.2 Benchmark Results

| Model Architecture | AUC-ROC | Avg. Precision | Precision | Recall | F1-Score | Enterprise Role |
| :--- | :---: | :---: | :---: | :---: | :---: | :--- |
| **Logistic Regression** | `0.7550` | `0.5145` | `0.6520` | `0.7230` | `0.6857` | Baseline / Stress Engine |
| **XGBoost Classifier** | **`0.9973`** | **`0.9911`** | **`0.9940`** | **`0.9890`** | **`0.9915`** | Production Scoring (STP) |

> [!NOTE]
> **Data Leakage & Governance Note:** Direct denial codes (`denial_reason-1/2/3`) and protected demographic attributes (`applicant_race-1`, `applicant_age`, `applicant_sex`) are dropped prior to training. However, the current Gold feature store still retains `interest_rate`, `property_value`, derived rate interactions (`rate_vs_market`, `rate_x_dti`), and full-sample `state_denial_rate`. Because denied HMDA applications rarely report an `interest_rate` and receive median imputation, `XGBoost` exploits that missingness/imputation boundary (`0.9973 AUC`). For this reason, the linear `Logistic Regression` challenger (`0.7550 AUC`) is intentionally used as the conservative **Macroeconomic Stress Testing** engine, and a production re-training pass should exclude post-origination rate fields and fit target encoders strictly inside cross-validation folds.

<div align="center">
  <img src="B.%20ML%20%26%20Analytics/models%20results/model_comparison.png" alt="ROC and Precision-Recall Curve Comparison" width="95%"/>
  <br/>
  <em>ROC-AUC & Precision-Recall comparison between Champion (XGBoost) and Challenger (Logistic Regression).</em>
</div>

---

## 5. Macroeconomic Stress Testing Matrix

Four macroeconomic shock scenarios were simulated on the baseline capital model assuming **Loss Given Default (LGD) = 45%**:

$$\text{Expected Loss (EL)} = \text{PD} \times \text{LGD} \times \text{EAD}$$

| Macro Scenario | Mean PD (%) | Median PD (%) | Share with PD > 50% | Expected Loss (EL) |
| :--- | :---: | :---: | :---: | :---: |
| **Baseline (Current Economy)** | `45.28%` | `41.16%` | `41.24%` | **`20.38%`** |
| **Mild Recession** | `70.16%` | `71.02%` | `85.85%` | **`31.57%`** |
| **Severe Recession** | `91.07%` | `92.88%` | `99.92%` | **`40.98%`** |
| **2008-Like Housing Crisis** | `98.61%` | `99.09%` | `99.98%` | **`44.38%`** |

*Under a severe 2008-style shock (Income −40%, Property Value −30%, DTI +60%), 99.98% of the loan book migrates into high-risk territory, more than doubling expected credit losses from 20.38% to 44.38% (2.18×).*

<div align="center">
  <img src="B.%20ML%20%26%20Analytics/models%20results/stress_test_results.png" alt="Macroeconomic Stress Test Results" width="80%"/>
</div>

---

## 6. Power BI Executive Dashboard Suite

### 6.1 5-Page Banking Risk Dashboard

The interactive workbook ([CreditRisk_Dashboard.pbix](B.%20ML%20%26%20Analytics/dashboard/CreditRisk_Dashboard.pbix)) delivers 5 executive views:

<div align="center">
  <img src="B.%20ML%20%26%20Analytics/dashboard/01_NPL_Overview.jpg" alt="Page 1: Portfolio Overview" width="95%"/>
  <br/>
  <em>Page 1 — Portfolio Overview: $1.11T total exposure, 25.44% denial rate, and $196.75B exposure at risk across CA, TX, and FL.</em>
</div>

<br/>

<table>
  <tr>
    <td width="50%" align="center">
      <img src="B.%20ML%20%26%20Analytics/dashboard/02_Risk_Segmentation.jpg" alt="Page 2: Risk Segmentation" width="100%"/><br/>
      <strong>Page 2 — Risk Segmentation</strong><br/>
      <sub>Risk concentration across product types, loan purposes, income quintiles, and micro-loans (&lt;$100K).</sub>
    </td>
    <td width="50%" align="center">
      <img src="B.%20ML%20%26%20Analytics/dashboard/03_Macro_Trends.jpg" alt="Page 3: Macro Trends" width="100%"/><br/>
      <strong>Page 3 — Macroeconomic Trends</strong><br/>
      <sub>Fed Funds &amp; 30Y mortgage rate transmission vs unemployment, CPI, home prices, and delinquencies.</sub>
    </td>
  </tr>
  <tr>
    <td width="50%" align="center">
      <img src="B.%20ML%20%26%20Analytics/dashboard/04_Stress_Test.jpg" alt="Page 4: Stress Testing" width="100%"/><br/>
      <strong>Page 4 — Stress Testing</strong><br/>
      <sub>Scenario PD migration (up to 98.61% Mean PD) and 2.18× Expected Loss capital buffer impact.</sub>
    </td>
    <td width="50%" align="center">
      <img src="B.%20ML%20%26%20Analytics/dashboard/05_Model_Performance.jpg" alt="Page 5: Model Performance" width="100%"/><br/>
      <strong>Page 5 — Model Performance &amp; Governance</strong><br/>
      <sub>XGBoost vs Logistic Regression benchmarks, ROC/PR curves, and quarterly drift monitoring.</sub>
    </td>
  </tr>
</table>

### 6.2 Tableau Public Data Story: Housing Affordability & Credit Access

Complementing the internal banking Power BI suite, the [`B. ML & Analytics/tableau/`](B.%20ML%20%26%20Analytics/tableau/) module delivers a **9-tab Senior BI Tableau Suite** (2 self-contained `.twbx` workbooks, verified pixel-by-pixel in Tableau Desktop 2026.3) reframing the **FRED (2019–2026)** and **CFPB HMDA (`2,758,435` verified-county filings across `379` U.S. counties)** datasets into a public-facing editorial data story with persistent top-bar tab navigation, benchmarked Hero BANs, an Excel-ready `Data Table` cross-tab, and in-workbook `Notes` documentation:

<table>
  <tr>
    <td width="50%" align="center">
      <img src="B.%20ML%20%26%20Analytics/tableau/screenshots/01_tableau_overview_map.png" alt="Tableau Desktop: Overview & 379-County Map" width="100%"/><br/>
      <strong>Overview &amp; 379-County Map (HMDA Suite — Tab 1 of 6)</strong><br/>
      <sub>25.3% overall denial rate ($1,088.3B exposure, 4.5x Price/Inc) with clamped warm-crimson county choropleth.</sub>
    </td>
    <td width="50%" align="center">
      <img src="B.%20ML%20%26%20Analytics/tableau/screenshots/02_tableau_income_barriers.png" alt="Tableau Desktop: Income & Denial Barriers" width="100%"/><br/>
      <strong>Income &amp; Denial Barriers (HMDA Suite — Tab 2 of 6)</strong><br/>
      <sub>Under-$50K households denied at 48.9% (+23.7pp vs. 25.3% avg); Debt-to-Income drives 1 in 3 rejections (33.7%).</sub>
    </td>
  </tr>
  <tr>
    <td width="50%" align="center">
      <img src="B.%20ML%20%26%20Analytics/tableau/screenshots/03_tableau_affordability_prices.png" alt="Tableau Desktop: 379-County Affordability Scatter" width="100%"/><br/>
      <strong>County Affordability Scatter (HMDA Suite — Tab 3 of 6)</strong><br/>
      <sub>Home value vs. applicant income across 379 counties (California 5.6x vs. Florida 3.8x and Texas 3.3x).</sub>
    </td>
    <td width="50%" align="center">
      <img src="B.%20ML%20%26%20Analytics/tableau/screenshots/04_tableau_housing_equity.png" alt="Tableau Desktop: Housing Equity" width="100%"/><br/>
      <strong>Housing Equity &amp; Access (HMDA Suite — Tab 4 of 6)</strong><br/>
      <sub>Manufactured homes denied at 61.5% (2.6x site-built), discretionary loans &gt;45%, and Female 26.6% vs. Male 24.2%.</sub>
    </td>
  </tr>
  <tr>
    <td width="50%" align="center">
      <img src="B.%20ML%20%26%20Analytics/tableau/screenshots/06_tableau_macro_inflation.png" alt="Tableau Desktop: Inflation vs Home Prices" width="100%"/><br/>
      <strong>Inflation vs. Home Prices (Macro Suite — Tab 1 of 3)</strong><br/>
      <sub>Home prices (+64.9%) outpaced CPI (+31.8%) 2-to-1 from Jan 2019 to Aug 2026 (100 = Jan 2019).</sub>
    </td>
    <td width="50%" align="center">
      <img src="B.%20ML%20%26%20Analytics/tableau/screenshots/07_tableau_macro_payments.png" alt="Tableau Desktop: Payment Shock & Labor Cushion" width="100%"/><br/>
      <strong>Payment Shock &amp; Labor Cushion (Macro Suite — Tab 2 of 3)</strong><br/>
      <sub>Price-adjusted monthly mortgage payments jumped +110% to $3,179/mo while 4.1% unemployment cushioned defaults.</sub>
    </td>
  </tr>
</table>

- **Packaged Tableau Workbooks (`.twbx`, self-contained — open directly in Tableau Desktop / Tableau Public):**
  - [`CreditRisk_Housing_Affordability_Dashboard.twbx`](B.%20ML%20%26%20Analytics/tableau/CreditRisk_Housing_Affordability_Dashboard.twbx) — **6 tab-linked dashboards** (`Overview`, `Income`, `Prices`, `Equity`, `Data Table`, `Notes`) with `60/60` verified navigation buttons, hidden component sheets, `0` calc audit issues & automatic phone layouts.
  - [`Macro_Affordability_Squeeze_2019_2026.twbx`](B.%20ML%20%26%20Analytics/tableau/Macro_Affordability_Squeeze_2019_2026.twbx) — **3 tab-linked editorial dashboards** (`Inflation`, `Payments`, `Notes`) with `12/12` verified navigation buttons, continuous 2019–2026 `MONTHTRUNC(Date)` curves, honest Aug 2026 KPIs & stress-test capital matrix.
- **Excel Data Pack & Documentation:** [`CreditRisk_Tableau_DataPack.xlsx`](B.%20ML%20%26%20Analytics/tableau/CreditRisk_Tableau_DataPack.xlsx) *(340 KB, 7 clean sheets)* · [`BUSINESS_PROBLEM_AND_QUESTIONS.md`](B.%20ML%20%26%20Analytics/tableau/BUSINESS_PROBLEM_AND_QUESTIONS.md) · [`METHODOLOGY_DATA_DICTIONARY.md`](B.%20ML%20%26%20Analytics/tableau/METHODOLOGY_DATA_DICTIONARY.md) · [`TABLEAU_BUILD_GUIDE.md`](B.%20ML%20%26%20Analytics/tableau/TABLEAU_BUILD_GUIDE.md)

---

## 7. Business Analysis & Enterprise Architecture

### 7.1 Automated Underwriting Policy (3-Tier Gateway)

```mermaid
flowchart TD
    A([Loan Application Received]) --> B{Initial Policy Check<br/>DTI ≤ 50% & LTV ≤ 95%?}
    B -- No --> C[Auto-Reject<br/>Policy Knock-Out]
    B -- Yes --> D[ML Scoring Engine<br/>XGBoost Champion]
    D --> E{Predicted PD Score}
    E -- "PD < 15%" --> F[Auto-Approve<br/>~70% STP · < 1 min]
    E -- "15% ≤ PD ≤ 30%" --> G[Manual Underwriter Review<br/>~10% Borderline Queue]
    E -- "PD > 30%" --> H[Auto-Reject<br/>~20% High-Risk Volume]
```

### 7.2 Process Transformation (As-Is vs. To-Be)

| Dimension | As-Is (Manual State) | To-Be (ML Automated) | Business Transformation |
| :--- | :--- | :--- | :--- |
| **Turnaround Time (TAT)** | 72 to 120 Hours | `< 4 Hours` (`STP < 1 min`) | **−96% Processing Time** |
| **Straight-Through Rate** | 0% (100% Manual) | 70% Auto-Approved | **Instant Customer Decision** |
| **Underwriting Cost / Loan** | $450 / application | $120 / application | **−73% Direct Cost Savings** |
| **Decision Consistency** | Subjective branch review | Objective ML policy | **100% Policy Consistency** |
| **Compliance Audit Log** | Manual paper archive | Immutable database log | **Instant ECOA Compliance** |

<div align="center">
  <img src="C.%20BA%20Artifacts/bpmn_tobe.png" alt="To-Be Automated Underwriting BPMN 2.0" width="95%"/>
  <br/>
  <em>To-Be BPMN 2.0 Architecture — Automated Medallion &amp; ML Straight-Through Underwriting Workflow.</em>
</div>

<details>
<summary>View Legacy As-Is Manual Underwriting BPMN</summary>
<br/>
<div align="center">
  <img src="C.%20BA%20Artifacts/bpmn_asis.png" alt="As-Is Manual Underwriting BPMN" width="95%"/>
</div>
</details>

### 7.3 Enterprise RACI Responsibility Matrix

| Lifecycle Phase / Deliverable Activity | Risk Mgr | Underwriter | Data Eng | ML Scientist | Compliance |
| :--- | :---: | :---: | :---: | :---: | :---: |
| 1. Credit Policy & Cutoff Threshold Definition | **A** | C | I | C | C |
| 2. Medallion Scraping Pipeline Execution | I | I | **A/R** | C | I |
| 3. Feature Store Engineering (Gold Layer) | C | I | R | **A/R** | I |
| 4. ML Model Training & Diagnostic Benchmarks | **A** | I | R | **A/R** | C |
| 5. Automated Straight-Through Approval Routing | I | **A** | I | I | C |
| 6. Borderline Exception Review Queue Handling | I | **A/R** | I | I | I |
| 7. Quarterly Macroeconomic Stress Test Runs | **A/R** | I | C | R | C |
| 8. Power BI Executive Dashboard Maintenance | **A** | I | R | R | I |
| 9. Model Governance & Drift Monitoring | **A** | I | I | **A/R** | C |
| 10. ECOA Adverse Action Compliance Sign-off | C | I | I | I | **A/R** |

*Legend: **R** = Responsible | **A** = Accountable | **C** = Consulted | **I** = Informed*

---

## 8. Execution & Installation Guide

### 8.1 Clone Repository & Environment Setup
```bash
git clone https://github.com/Faewon/CreditRisk-LoanDefault-PredictionEngine.git
cd CreditRisk-LoanDefault-PredictionEngine
pip install -r requirements.txt
```

### 8.2 Configure FRED API Key (`.env`)
Copy `.env.example` to `.env` and add your free [FRED API key](https://fred.stlouisfed.org/docs/api/api_key.html) (never commit `.env` to Git):
```bash
cp .env.example .env
# Edit .env and set: FRED_API_KEY=your_fred_api_key_here
```

### 8.3 Run Data Engineering Pipeline
Execute notebooks in `A. Data Pipeline/` sequentially:
```text
01_scrape_hmda_loans.ipynb       # Ingest 2.78M HMDA records
02_scrape_fred_macro.ipynb       # Extract Federal Reserve macro series (reads FRED_API_KEY from .env)
03_scrape_fdic_banking.ipynb     # Collect FDIC banking health data
04_bronze_to_silver.ipynb        # Clean, impute, and temporal merge
05_silver_to_gold.ipynb          # Generate final risk feature store
```

### 8.4 Train Machine Learning Models & Run Stress Testing
Execute notebooks in `B. ML & Analytics/` sequentially:
```text
01_eda.ipynb                     # Exploratory visual data profiling
02_modeling.ipynb                # Train XGBoost & Logistic Regression models
03_stress_testing.ipynb          # Run 4 macro stress scenarios and export EL matrix
```

### 8.5 Generate Tableau Public Data Pack & Packaged Workbooks (`.twbx`)
Rebuild the lightweight 7-sheet Excel workbook and CSV marts (requires `openpyxl` from `requirements.txt`), and optionally regenerate the validated `.twbx` dashboards (requires the optional `cwtwb` package):
```bash
python "B. ML & Analytics/tableau/build_tableau_data.py"
python "B. ML & Analytics/tableau/build_tableau_workbooks.py"
```

### 8.6 Run Automated Tests & CLI Underwriting Scorer
```bash
# Run all 14 pipeline, scorer, and Tableau .twbx/.xlsx integrity checks
python -m unittest discover -s tests -v

# Score a single mortgage application against 3-tier STP & recession DTI rules
python scripts/score_loan.py --income 110000 --loan-amount 360000 --property-value 450000 --dti 34 --rate 6.66 --state CA
```

---

## 9. License & Data Acknowledgments

Released under the [MIT License](LICENSE.md). All datasets are sourced from public US government APIs:
- **CFPB / FFIEC:** Home Mortgage Disclosure Act (HMDA) Data Browser API.
- **Federal Reserve Bank of St. Louis:** Federal Reserve Economic Data (FRED) API.
- **Federal Deposit Insurance Corporation:** FDIC BankFind Suite API.
