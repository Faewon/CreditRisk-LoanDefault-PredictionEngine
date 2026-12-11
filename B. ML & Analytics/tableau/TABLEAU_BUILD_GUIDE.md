# Tableau Public Data Story — Build Guide

> **Story Title:** *From COVID-19 to Rate Shocks: U.S. Housing Affordability & Credit Access (2019–2026)*  
> **Data Pack:** [`CreditRisk_Tableau_DataPack.xlsx`](CreditRisk_Tableau_DataPack.xlsx) *(335 KB, 7 clean sheets — ready for Tableau Public Desktop or Web Authoring)*  
> **Style:** Public-interest editorial data storytelling (clean light canvas, scannable headlines, verified narrative annotations, accessible colorblind-safe palette).

---

## 1. Quick Start (2 Minutes)

### Option A — Free in Browser (No Install Required)
1. Sign in to **[public.tableau.com](https://public.tableau.com/)** → click **Create** → **Web Authoring**.
2. Drag and drop **`CreditRisk_Tableau_DataPack.xlsx`** onto the **Files** upload pane.
3. Add sheets individually as separate Data Sources (recommended for clean aggregation without fan-out joins):
   - Source 1: `01_Macro_Timeline`
   - Source 2: `02_County_Access`
   - Source 3: `03_Affordability_Cube`
   - Source 4: `04_Demographic_Equity`
   - Source 5: `05_Denial_Reasons`
   - Source 6: `06_Stress_Scenarios`

### Option B — Tableau Public Desktop
1. Open **Tableau Public Desktop** → **Connect** → **Microsoft Excel** → select `CreditRisk_Tableau_DataPack.xlsx`.
2. Add each table above as its own Data Source (**Data → New Data Source**) so each sheet aggregates at its exact native grain.

> **Why separate data sources instead of joining all 6 sheets?**  
> Each sheet has a different grain (monthly national macro vs. 379 counties vs. demographic breakdowns). Keeping them as separate data sources guarantees 100% accurate totals and zero double-counting — and you can still link `State Name` filters across sheets using **Apply to Worksheets → All Using Related Data Sources**.

---

## 2. Editorial Visual Design System

Use a clean, newspaper-style light theme designed for public readability and web embedding:

| Element | Setting |
| :--- | :--- |
| **Dashboard Size** | Fixed `1366 × 768` (or `1200 × 800` for embedded webpages) |
| **Background** | `#FFFFFF` canvas, `#F8FAFC` subtle KPI card fill, `#E2E8F0` thin hairline borders |
| **Typography** | `Tableau Bold` / `Inter` — Title `20pt #0F172A`, Subtitle `11pt #475569`, Axis `9pt #64748B` |
| **Primary Navy** | `#1B365D` — CPI, Approved Loans, Baseline |
| **Signal Coral** | `#D94E4E` — Home Prices, Denied Share, Severe Stress |
| **Warm Amber** | `#E69F00` — 30Y Mortgage Rate, Stretched Affordability |
| **Accessible Teal** | `#2A9D8F` — Comfortable Affordability, Lowest Risk |

---

## 3. Essential Calculated Fields & Parameters

Create these calculated fields in Tableau so all ratios are **properly weighted** (never average pre-computed percentages!):

### On `02_County_Access`, `03_Affordability_Cube`, `04_Demographic_Equity`
```tableau
// Weighted Denial Rate (%)
SUM([Denied Applications]) / SUM([Total Applications])
```
*(Format as Percentage, 1 decimal place, e.g. `25.8%`)*

### On `01_Macro_Timeline`
```tableau
// Monthly Payment Jump vs Jan 2019 (%)
([Est Monthly Payment PriceAdjusted USD] - 1512.93) / 1512.93
```

### On `02_County_Access`
```tableau
// Affordability Tier Label
IF [Median Price to Income] >= 5.0 THEN "Severely Unaffordable (5x+ Income)"
ELSEIF [Median Price to Income] >= 3.5 THEN "Stretched (3.5x–5x Income)"
ELSE "More Manageable (<3.5x Income)"
END
```

### On `06_Stress_Scenarios` (Interactive What-If Slider)
1. **Create Parameter** → Name: `Custom LGD %` | Data Type: `Float` | Display Format: `Percentage (0 decimals)` | Current Value: `0.45` | Allowable Values: Range `0.25` to `0.75`, Step `0.05`.
2. **Create Calculated Field**:
```tableau
// Dynamic Expected Loss ($ Billions)
([Mean PD Pct] / 100) * [Custom LGD %] * [Portfolio Exposure Billions USD]
```

---

## 4. Blueprint: 3-Tab Tableau Story (8 Worksheets)

Build the **8 clean worksheets** below, assemble them into **3 Dashboards**, then combine all 3 into a **Tableau Story** with short, scannable headline captions.

---

### Story Point 1 — *The Double Squeeze: Home Prices Outpaced Inflation 2-to-1 (2019–2026)*
**Headline KPI Strip (Text Cards):**
- **Home Prices (2019→2026):** `+64.9%` *(Index 100 → 164.9)*
- **Consumer Prices / CPI:** `+31.8%` *(Index 100 → 131.8)*
- **30Y Mortgage Rate:** `2.73% → 6.66%` *(Peak 7.79% in Oct 2023)*
- **Est. Monthly Payment:** `$1,513 → $3,179/mo` *(+110% price-adjusted)*

| Sheet | Source | Columns / Rows | Marks & Editorial Polish |
| :--- | :--- | :--- | :--- |
| **1A. Home Prices vs. General Inflation** | `01_Macro_Timeline` | **Cols:** `MONTH(Date)` (Continuous)<br>**Rows:** `Measure Values` (`CPI Indexed 2019 100`, `Home Price Indexed 2019 100`) | Line chart. Color `Home Price` `#D94E4E` (bold), `CPI` `#1B365D`. Add a horizontal reference line at `100` (`Jan 2019 = 100`). Add **3 Point Annotations**: `Apr 2020: COVID Shock`, `Mar 2022: Fed Tightening Begins`, `Aug 2026: Housing +64.9% vs CPI +31.8%`. |
| **1B. Monthly Mortgage Payment Shock** | `01_Macro_Timeline` | **Cols:** `MONTH(Date)` (Continuous)<br>**Rows:** `Est Monthly Payment PriceAdjusted USD` | Area + Line chart colored by `Macro Era`. Annotate the Jan 2019 baseline (`$1,513/mo`), Oct 2023 peak (`$3,306/mo`), and Aug 2026 (`$3,179/mo`). |
| **1C. Labor Market Anchor (`UNRATE`)** | `01_Macro_Timeline` | **Cols:** `MONTH(Date)` (Continuous)<br>**Rows:** `Unemployment Rate Pct` | Compact bottom spark-area (`#64748B`). Annotate `Apr 2020: 14.8% COVID Spike` and `Aug 2026: 4.1% Labor Cushion`. |

---

### Story Point 2 — *Geography of Credit Access: 379 Counties Across CA, TX & FL*
**Key Verified Findings to Highlight in Subtitle:**
- **California:** Steepest affordability stretch (`5.44×` Price-to-Income, `$735K` median home vs. `$127K` income), lowest denial rate (`23.4%`).
- **Florida:** Highest denial rate (`28.7%`) with lower median borrower income (`$97K`) against `$395K` homes (`4.15×` Price-to-Income).
- **Texas:** Most moderate price-to-income (`3.42×`, `$355K` median home), `25.8%` denial rate.

| Sheet | Source | Columns / Rows / Marks | Editorial Polish |
| :--- | :--- | :--- | :--- |
| **2A. County Credit Access Map** | `02_County_Access` | Set Geographic Roles: `Country` → Country, `State Name` → State, `County Name` → County.<br>Double-click `County Name` (ensure `Country` & `State Name` are on **Detail**).<br>**Color:** `Weighted Denial Rate (%)` (Orange-Red diverging centered at `25.8%`). | Clean light map style (**Map → Background Maps → Light**). Uncheck unnecessary road/terrain layers. Add `State Name` quick filter (Single/Multi select) + **Use as Filter** action so clicking any county updates the tooltip/context! |
| **2B. Affordability vs. Denial Scatter** | `02_County_Access` | **Cols:** `Median Income USD`<br>**Rows:** `Median Property Value USD`<br>**Detail:** `County Name`, `State Name`<br>**Color:** `State Name` (CA `#1B365D`, FL `#D94E4E`, TX `#2A9D8F`)<br>**Size:** `Total Applications` | Add median reference lines on both axes. Instantly reveals California counties clustering in the high-price/high-income quadrant while Florida counties cluster in lower-income/higher-denial zones. |
| **2C. Why Households Are Denied** | `05_Denial_Reasons` | **Cols:** `SUM(Denied Applications)` (Table Calc: `% of Total`)<br>**Rows:** `Denial Reason` (Sorted Descending) | Horizontal bar chart highlighting **Debt-to-Income Ratio (33.7%)** in `#D94E4E` and remaining reasons (`Credit History 23.9%`, `Incomplete 14.3%`, `Collateral 11.1%`) in `#94A3B8`. Link `State Name` filter from Dashboard 2. |

---

### Story Point 3 — *Who Gets Locked Out? Income, Housing Type & Fair-Lending Gaps*
**Key Verified Findings to Highlight in Subtitle:**
- **Income Cliff:** Households earning `<$50K` face a **49.2% denial rate** — **3× higher** than households earning `>$250K` (`16.3%`).
- **Manufactured Housing Barrier:** Buyers of **Manufactured Homes** (`$61K` median income) face a **62.7% denial rate** vs. **24.3%** for site-built single-family homes.
- **Demographic Gaps:** Black (`34.9%`), American Indian/Alaska Native (`36.4%`), Female (`27.2%` vs. `24.8%` Male), and Senior `>74` (`31.1%`) applicants face systematically higher denial rates.

| Sheet | Source | Columns / Rows / Marks | Editorial Polish |
| :--- | :--- | :--- | :--- |
| **3A. The Income Affordability Cliff** | `03_Affordability_Cube` | **Cols:** `Weighted Denial Rate (%)`<br>**Rows:** `Income Bracket` (exclude `7. Income Not Reported`) | Horizontal bar chart colored by `Weighted Denial Rate (%)`. Annotate `Under $50K: 49.2% (3× higher than >$250K)`. Add `Loan Purpose` & `State Name` filters. |
| **3B. Equity Lens (Interactive Switcher)** | `04_Demographic_Equity` | **Filter:** `Demographic Dimension` (Show Single-Value Dropdown: `Dwelling Type`, `Race / Ethnicity`, `Age Group`, `Gender`) + exclude `Not Provided`/`Not Reported`.<br>**Cols:** `Weighted Denial Rate (%)`<br>**Rows:** `Group Label` (Sorted Descending)<br>**Tooltip:** `Median Income USD`, `Total Applications`, `Median LTI Ratio` | Lets readers toggle across **Housing Type**, **Race/Ethnicity**, **Age**, and **Gender** in one clean chart! Add a vertical reference line at `25.8%` (`Overall Average`). |
| **3C. Macro Stress Simulator** | `06_Stress_Scenarios` | **Cols:** `Dynamic Expected Loss ($ Billions)`<br>**Rows:** `Scenario` (Sorted by `Scenario Order`)<br>**Show Parameter:** `Custom LGD %` slider | Horizontal bars ramping from `#1B365D` (Baseline `$225.9B` at 45% LGD) to `#D94E4E` (2008 Crisis `$492.0B` — `2.18×`). Dragging the `Custom LGD %` slider recalculates expected losses live! |

---

## 5. Fact-Checked Data Notes (For Your Dashboard Footer & Interviews)

Include a clean source footnote at the bottom of every dashboard (a hallmark of WageIndicator visuals):

> *Sources: Federal Reserve Economic Data (FRED, Jan 2019–Aug 2026); Consumer Financial Protection Bureau (CFPB HMDA 2022, N = 2,830,687 mortgage applications across CA, TX, FL; 379 verified U.S. counties). Income reported in USD (`HMDA income × $1,000`); cross-state median-imputed county FIPS artifacts removed prior to county mapping.*

---

## 6. Publishing & Updating This Repository

Once you publish your workbook on **Tableau Public**:
1. Copy your **Tableau Public Share URL** (e.g., `https://public.tableau.com/app/profile/<your-profile>/viz/...`).
2. Download clean 16:9 screenshots of your 3 Story Points into `B. ML & Analytics/tableau/screenshots/`:
   - `01_macro_affordability_squeeze.png`
   - `02_county_credit_access_map.png`
   - `03_equity_and_stress_simulator.png`
3. Replace the placeholder link in the root [`README.md`](../../README.md) with your live Tableau Public URL and push to GitHub!
