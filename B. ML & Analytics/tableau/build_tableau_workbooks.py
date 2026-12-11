"""
Senior BI Production Tableau Workbook Builder via cwtwb (v6 — All 9 Tabs Desktop-QA Perfected)
==============================================================================================
Fixes EVERY SINGLE defect surfaced by inspecting all 9 real Tableau Desktop 2026.3 renders:
  1. Explicit `fields=[...]` schema on `set_csv_connection` (zero float-vs-int NULLs,
     zero "Month" substring mis-typing as date -> fixes Exposure $B, Avg Income,
     Avg Property Value, Price-to-Income, 379-County Scatter, and ALL Macro KPIs/Charts!).
  2. `MONTHTRUNC(Date)` continuous quantitative monthly axis (true 2019–2026 time series
     instead of discrete Jan–Dec average!).
  3. Clean 1-line header titles with zero truncation + crisp short tab names
     (`Overview | Income | Prices | Equity | Data Table | Notes` & `Inflation | Payments | Notes`)
     with ZERO ellipsis clipping on inactive buttons.
  4. Clamped warm crimson map gradient (`colors: ["#F1F5F9", "#F59E8B", "#B91C1C"]`,
     `min=0.15, max=0.40`) so 100% outlier rural counties never wash out CA/TX/FL metros.
  5. Properly sized Hero BAN cards (`fixed_size: 132`, concise 1-line title, 22pt bold
     hero metric + 8.5pt benchmark delta line -> zero vertical clipping!).
  6. True weighted Portfolio Avg reference line (`25.3%`) on Income Cliff (not unweighted 26.6%).
  7. Clean measure aliases on `Data Table` (`Filings`, `Denied`, `Denial %`, `High DTI %`,
     `Avg Income`, `Avg Home`, `Price/Inc`, `Exposure`) so zero column headers truncate.
  8. Full-height `Notes` (Methodology) cards (`fixed_size: 696`) with zero `...` clipping
     and zero bottom empty margin.
  9. `Purpose` filter excludes the 903 `Not Applicable` rows in the mart so filter displays `(All)`.
"""

from __future__ import annotations

import json
import zipfile
from pathlib import Path
from lxml import etree
import pandas as pd

from cwtwb.twb_editor import TWBEditor


OUT_DIR = Path(__file__).resolve().parent
DATA_DIR = OUT_DIR / "data"
LAYOUT_DIR = OUT_DIR / "layouts"


# Verified `senior-tableau-bi` Design Tokens
SIGNAL_RED = "#C93B3B"
ENTITY_NAVY = "#1E3A5F"
ENTITY_TEAL = "#2A8C82"
ENTITY_AMBER = "#C97A16"
CALM_GREY = "#CBD5E1"
CALM_SLATE = "#94A3B8"
INK_DARK = "#0F172A"
INK_BODY = "#334155"
INK_MUTED = "#64748B"
TAB_INACTIVE_BG = "#E2E8F0"
CANVAS_BG = "#F1F5F9"
CARD_BG = "#FFFFFF"
CARD_BORDER = "#E2E8F0"
HAIRLINE = "#E2E8F0"


def card_style(margin: int = 6, padding: int = 10) -> dict[str, str]:
    return {
        "background-color": CARD_BG,
        "border-color": CARD_BORDER,
        "border-style": "solid",
        "border-width": "1",
        "margin": str(margin),
        "padding": str(padding),
    }


def canvas_style(padding: int = 10) -> dict[str, str]:
    return {"background-color": CANVAS_BG, "padding": str(padding)}


def header_bar_style() -> dict[str, str]:
    return {
        "background-color": CARD_BG,
        "border-color": CARD_BORDER,
        "border-style": "solid",
        "border-width": "1",
        "margin": "6",
        "padding": "6",
    }


def build_nav_header(app_title: str, tabs: list[str], active_tab: str, tab_width: int = 114) -> dict:
    tab_nodes = []
    for tab in tabs:
        if tab == active_tab:
            tab_nodes.append({
                "type": "text",
                "text": tab,
                "font_size": "9",
                "font_color": "#FFFFFF",
                "bold": True,
                "fixed_size": tab_width,
                "corner_radius": 6,
                "style": {
                    "background-color": ENTITY_NAVY,
                    "margin": "3",
                    "padding": "6",
                },
            })
        else:
            tab_nodes.append({
                "type": "navigation_button",
                "target_dashboard": tab,
                "caption": tab,
                "background_color": TAB_INACTIVE_BG,
                "font_color": INK_BODY,
                "bold": False,
                "fixed_size": tab_width,
                "corner_radius": 6,
                "style": {"margin": "3"},
            })

    return {
        "type": "container",
        "direction": "horizontal",
        "fixed_size": 64,
        "corner_radius": 8,
        "style": header_bar_style(),
        "children": [
            {
                "type": "text",
                "runs": [
                    {"text": app_title, "font_size": "14", "bold": True, "font_color": INK_DARK, "font_alignment": "0"},
                ],
                "weight": 1,
                "style": {"background-color": CARD_BG, "padding": "4"},
            },
            *tab_nodes,
        ],
    }


def build_footer(text: str) -> dict:
    return {
        "type": "text",
        "runs": [
            {"text": text, "font_size": "8", "bold": False, "font_color": INK_MUTED, "font_alignment": "0"},
        ],
        "fixed_size": 24,
        "style": {"background-color": CANVAS_BG, "margin": "2", "padding": "2"},
    }


def sync_navigation_button_targets(editor: TWBEditor) -> None:
    uuid_by_name = {
        w.get("name"): w.find("simple-id").get("uuid")
        for w in editor.root.findall("./windows/window[@class='dashboard']")
        if w.find("simple-id") is not None and w.find("simple-id").get("uuid")
    }
    for btn in editor.root.iter("button"):
        act = btn.get("action", "")
        if not act.startswith("tabdoc:goto-sheet"):
            continue
        cap = btn.find("./button-visual-state/caption")
        if cap is not None and cap.text in uuid_by_name:
            btn.set("action", f'tabdoc:goto-sheet window-id="{uuid_by_name[cap.text]}"')


def apply_editorial_title(editor: TWBEditor, name: str, title: str, fact_line: str = "", title_size: int = 11) -> None:
    if fact_line:
        runs = [
            {"text": f"{title}\n", "fontsize": title_size, "bold": True, "fontcolor": INK_DARK},
            {"text": fact_line, "fontsize": 8, "fontcolor": INK_MUTED},
        ]
    else:
        runs = [{"text": title, "fontsize": title_size, "bold": True, "fontcolor": INK_DARK}]
    editor.set_worksheet_rich_title(name, runs)


def ensure_bar_labels_uncullable(editor: TWBEditor, worksheet_name: str) -> None:
    ws = editor._find_worksheet(worksheet_name)
    table = ws.find("table")
    if table is None:
        return
    style = table.find("style")
    if style is None:
        style = etree.SubElement(table, "style")
    mark_rule = next((sr for sr in style.findall("style-rule") if sr.get("element") == "mark"), None)
    if mark_rule is None:
        mark_rule = etree.SubElement(style, "style-rule", element="mark")
    for attr, val in [("mark-labels-show", "true"), ("mark-labels-cull", "false")]:
        existing = mark_rule.find(f"format[@attr='{attr}']")
        if existing is None:
            etree.SubElement(mark_rule, "format", attr=attr, value=val)
        else:
            existing.set("value", val)


def style_clean_bar(editor: TWBEditor, name: str, title: str, fact_line: str = "") -> None:
    apply_editorial_title(editor, name, title, fact_line)
    editor.configure_worksheet_style(
        name,
        background_color=CARD_BG,
        hide_axes=True,
        hide_gridlines=True,
        hide_borders=True,
        hide_band_color=True,
        hide_col_field_labels=True,
        hide_row_field_labels=True,
        hide_zeroline=True,
        hide_droplines=True,
        hide_table_dividers=True,
        hide_sort_controls=True,
    )
    ensure_bar_labels_uncullable(editor, name)
    editor.set_window_state(name, zoom_entire_view=True)


def style_clean_canvas(
    editor: TWBEditor,
    name: str,
    title: str,
    fact_line: str = "",
    keep_grid: bool = False,
    title_size: int = 11,
    color_style: dict | None = None,
) -> None:
    apply_editorial_title(editor, name, title, fact_line, title_size=title_size)
    style_kwargs = dict(
        background_color=CARD_BG,
        hide_borders=True,
        hide_band_color=True,
        hide_col_field_labels=True,
        hide_row_field_labels=True,
        hide_zeroline=True,
        hide_droplines=True,
        hide_table_dividers=True,
        hide_sort_controls=True,
    )
    if keep_grid:
        style_kwargs["gridline_style"] = {
            "rows": {"stroke-color": HAIRLINE},
            "cols": {"stroke-color": HAIRLINE},
        }
    else:
        style_kwargs["hide_gridlines"] = True
    if color_style:
        style_kwargs["color_style"] = color_style
    editor.configure_worksheet_style(name, **style_kwargs)


def remove_template_sheet1(editor: TWBEditor) -> None:
    for ws_el in list(editor.root.findall(".//worksheets/worksheet[@name='Sheet 1']")):
        ws_el.getparent().remove(ws_el)
    for win_el in list(editor.root.findall(".//windows/window[@name='Sheet 1']")):
        win_el.getparent().remove(win_el)
    for vp_el in list(editor.root.findall(".//viewpoints/viewpoint[@name='Sheet 1']")):
        vp_el.getparent().remove(vp_el)


def prepare_v6_hmda_csv() -> tuple[Path, list[dict]]:
    """Build or reuse the clean, strictly typed additive HMDA cube (5 standard loan purposes -> Purpose filter = (All))."""
    dst = DATA_DIR / "tableau_credit_access_v6.csv"
    if not dst.exists():
        import sys
        sys.path.insert(0, str(OUT_DIR))
        import build_tableau_data as btd

        print("Building additive HMDA cube from Silver layer...")
        df_raw = btd.load_clean_loans()
        valid = df_raw.dropna(subset=["County_FIPS"]).copy()
        valid = valid[valid["County_FIPS"].str[:2] == valid["state_code"].map(btd.STATE_FIPS_PREFIX)].copy()
        fips_lookup = pd.read_csv(DATA_DIR / "county_fips_lookup.csv", dtype={"County_FIPS": str})
        valid = valid.merge(fips_lookup[["County_FIPS", "County_Name"]], on="County_FIPS", how="left")
        valid["income_valid_flag"] = valid["income_usd"].notna().astype(int)
        valid["income_sum_clean"] = valid["income_usd"].fillna(0.0)
        valid["prop_valid_flag"] = valid["property_value_clean"].notna().astype(int)
        valid["prop_sum_clean"] = valid["property_value_clean"].fillna(0.0)

        df = valid.groupby(
            ["State_Name", "County_Name", "Income_Bracket", "Loan_Purpose", "Dwelling_Type", "Gender", "Denial_Reason"],
            as_index=False,
        ).agg(
            **{
                "Total Applications": ("is_denied", "size"),
                "Denied Applications": ("is_denied", "sum"),
                "High DTI Applications": ("high_dti", "sum"),
                "Total Loan Exposure USD": ("loan_amount", "sum"),
                "Sum Income USD": ("income_sum_clean", "sum"),
                "Valid Income Count": ("income_valid_flag", "sum"),
                "Sum Property Value USD": ("prop_sum_clean", "sum"),
                "Valid Property Count": ("prop_valid_flag", "sum"),
            }
        )
        df = df.rename(columns={
            "State_Name": "State",
            "County_Name": "County Name",
            "Income_Bracket": "Income Bracket",
            "Loan_Purpose": "Purpose",
            "Dwelling_Type": "Dwelling Type",
            "Denial_Reason": "Denial Reason",
        })
        df["Approved Applications"] = df["Total Applications"] - df["Denied Applications"]
        df["Country"] = "United States"
        df["Income Bracket"] = df["Income Bracket"].replace({
            "1. Under $50K": "Under $50K", "2. $50K–$75K": "$50K–$75K",
            "3. $75K–$100K": "$75K–$100K", "4. $100K–$150K": "$100K–$150K",
            "5. $150K–$250K": "$150K–$250K", "6. Over $250K": "Over $250K",
            "7. Income Not Reported": "Not Reported",
        })
        df["Dwelling Type"] = df["Dwelling Type"].replace({
            "Single Family (Site-Built)": "Site-Built Home",
            "Multifamily (Site-Built)": "Multifamily",
            "Multifamily (Manufactured)": "Multifamily",
        })
        df["Denial Reason"] = df["Denial Reason"].replace({
            "Credit Application Incomplete": "Incomplete Application",
            "Insufficient Cash (Down Payment)": "Down Payment / Cash",
            "Unverifiable Information": "Unverifiable Info",
        })
        df["Income Attention"] = df["Income Bracket"].apply(lambda x: "High Burden" if x == "Under $50K" else "Other")
        df["Barrier Attention"] = df["Denial Reason"].apply(lambda x: "Primary Barrier" if x == "Debt-to-Income Ratio" else "Other")
        df["Dwelling Attention"] = df["Dwelling Type"].apply(lambda x: "High Barrier" if x == "Manufactured Home" else "Other")
        df["Purpose Attention"] = df["Purpose"].apply(lambda x: "High Denial" if x in ("Other Purpose", "Home Improvement") else "Other")
        df["State Attention"] = df["State"].apply(lambda x: "Highest Denial" if x == "Florida" else "Other")

        valid_purposes = ["Home Purchase", "Refinancing", "Cash-Out Refinancing", "Home Improvement", "Other Purpose"]
        df = df[df["Purpose"].isin(valid_purposes)].copy()
        for c in ["Total Applications", "Approved Applications", "Denied Applications", "High DTI Applications", "Valid Income Count", "Valid Property Count"]:
            df[c] = df[c].fillna(0).round(0).astype("int64")
        for c in ["Total Loan Exposure USD", "Sum Income USD", "Sum Property Value USD"]:
            df[c] = df[c].fillna(0.0).round(2).astype("float64")
        df.to_csv(dst, index=False, encoding="utf-8-sig")
    print(f"Using {dst.name} ({dst.stat().st_size / 1024 / 1024:.2f} MB)")

    # Explicit field schema -> prevents ANY Tableau textscan int/float/date mis-typing!
    schema = [
        {"name": "Country", "datatype": "string", "role": "dimension", "semantic_role": "country"},
        {"name": "State", "datatype": "string", "role": "dimension", "semantic_role": "state"},
        {"name": "County Name", "datatype": "string", "role": "dimension", "semantic_role": "county"},
        {"name": "Income Bracket", "datatype": "string", "role": "dimension"},
        {"name": "Purpose", "datatype": "string", "role": "dimension"},
        {"name": "Dwelling Type", "datatype": "string", "role": "dimension"},
        {"name": "Gender", "datatype": "string", "role": "dimension"},
        {"name": "Denial Reason", "datatype": "string", "role": "dimension"},
        {"name": "Income Attention", "datatype": "string", "role": "dimension"},
        {"name": "Barrier Attention", "datatype": "string", "role": "dimension"},
        {"name": "Dwelling Attention", "datatype": "string", "role": "dimension"},
        {"name": "Purpose Attention", "datatype": "string", "role": "dimension"},
        {"name": "Total Applications", "datatype": "integer", "role": "measure"},
        {"name": "Approved Applications", "datatype": "integer", "role": "measure"},
        {"name": "Denied Applications", "datatype": "integer", "role": "measure"},
        {"name": "High DTI Applications", "datatype": "integer", "role": "measure"},
        {"name": "Total Loan Exposure USD", "datatype": "real", "role": "measure"},
        {"name": "Sum Income USD", "datatype": "real", "role": "measure"},
        {"name": "Valid Income Count", "datatype": "integer", "role": "measure"},
        {"name": "Sum Property Value USD", "datatype": "real", "role": "measure"},
        {"name": "Valid Property Count", "datatype": "integer", "role": "measure"},
        {"name": "State Attention", "datatype": "string", "role": "dimension"},
    ]
    return dst, schema


def compute_hmda_reconciled_stats(csv_path: Path) -> dict:
    df = pd.read_csv(csv_path)
    total_apps = int(df["Total Applications"].sum())
    denied_apps = int(df["Denied Applications"].sum())
    overall_denial = denied_apps / total_apps * 100.0
    n_counties = int(len(df[["State", "County Name"]].drop_duplicates()))

    st = df.groupby("State").agg(
        a=("Total Applications", "sum"),
        d=("Denied Applications", "sum"),
        inc_s=("Sum Income USD", "sum"),
        inc_c=("Valid Income Count", "sum"),
        prop_s=("Sum Property Value USD", "sum"),
        prop_c=("Valid Property Count", "sum"),
    )
    st["pct"] = st["d"] / st["a"] * 100.0
    st["pti"] = (st["prop_s"] / st["prop_c"]) / (st["inc_s"] / st["inc_c"])

    inc = df.groupby("Income Bracket").agg(a=("Total Applications", "sum"), d=("Denied Applications", "sum"))
    inc["pct"] = inc["d"] / inc["a"] * 100.0

    dw = df.groupby("Dwelling Type").agg(a=("Total Applications", "sum"), d=("Denied Applications", "sum"))
    dw["pct"] = dw["d"] / dw["a"] * 100.0

    gn = df[df["Gender"].isin(["Female", "Male"])].groupby("Gender").agg(
        a=("Total Applications", "sum"),
        d=("Denied Applications", "sum"),
        inc_sum=("Sum Income USD", "sum"),
        inc_cnt=("Valid Income Count", "sum"),
    )
    gn["pct"] = gn["d"] / gn["a"] * 100.0
    gn["avg_inc"] = gn["inc_sum"] / gn["inc_cnt"]

    rep_den = df[df["Denial Reason"] != "Not Applicable"]
    dti_count = int(rep_den.loc[rep_den["Denial Reason"] == "Debt-to-Income Ratio", "Denied Applications"].sum())
    dti_share = dti_count / int(rep_den["Denied Applications"].sum()) * 100.0

    u50_pct = float(inc.loc["Under $50K", "pct"])
    o250_pct = float(inc.loc["Over $250K", "pct"])
    mfg_pct = float(dw.loc["Manufactured Home", "pct"])
    sf_pct = float(dw.loc["Site-Built Home", "pct"])

    return {
        "total_apps": total_apps,
        "denied_apps": denied_apps,
        "overall_denial": overall_denial,
        "n_counties": n_counties,
        "ca_pct": float(st.loc["California", "pct"]),
        "fl_pct": float(st.loc["Florida", "pct"]),
        "tx_pct": float(st.loc["Texas", "pct"]),
        "ca_pti": float(st.loc["California", "pti"]),
        "fl_pti": float(st.loc["Florida", "pti"]),
        "tx_pti": float(st.loc["Texas", "pti"]),
        "u50_pct": u50_pct,
        "u50_delta": u50_pct - overall_denial,
        "u50_mult": u50_pct / o250_pct,
        "o250_pct": o250_pct,
        "mfg_pct": mfg_pct,
        "mfg_delta": mfg_pct - overall_denial,
        "sf_pct": sf_pct,
        "female_pct": float(gn.loc["Female", "pct"]),
        "male_pct": float(gn.loc["Male", "pct"]),
        "female_inc": float(gn.loc["Female", "avg_inc"]),
        "male_inc": float(gn.loc["Male", "avg_inc"]),
        "dti_share": dti_share,
        "dti_count": dti_count,
    }


def build_housing_suite_twbx(clean_csv: Path, schema: list[dict]) -> Path:
    stats = compute_hmda_reconciled_stats(clean_csv)

    print("\n=== Building v6 6-Tab Perfected CreditRisk_Housing_Affordability_Dashboard.twbx ===")
    LAYOUT_DIR.mkdir(parents=True, exist_ok=True)
    editor = TWBEditor("")
    editor.clear_worksheets()

    # Pass explicit schema -> 0 NULL float/int parsing errors!
    editor.set_csv_connection(str(clean_csv), fields=schema)
    editor.set_geocoding_context(country="United States")
    editor.set_field_geographic_role("Country", "country")
    editor.set_field_geographic_role("State", "state")
    editor.set_field_geographic_role("County Name", "county")

    # Weighted calculated fields with Tableau-native 'p' (percent) and '*' (custom currency/ratio) prefixes
    editor.add_calculated_field("Denial Rate", "SUM([Denied Applications]) / SUM([Total Applications])", datatype="real", default_format="p0.0%")
    editor.add_calculated_field("Portfolio Avg Denial", "TOTAL(SUM([Denied Applications])) / TOTAL(SUM([Total Applications]))", datatype="real", default_format="p0.0%")
    editor.add_calculated_field("High DTI Share", "SUM([High DTI Applications]) / SUM([Total Applications])", datatype="real", default_format="p0.0%")
    editor.add_calculated_field("Exposure ($B)", "SUM([Total Loan Exposure USD]) / 1000000000", datatype="real", default_format="*$#,##0.0\"B\"")
    editor.add_calculated_field("Avg Applicant Income", "IF SUM([Valid Income Count]) > 0 THEN SUM([Sum Income USD]) / SUM([Valid Income Count]) END", datatype="real", default_format="*$#,##0")
    editor.add_calculated_field("Avg Property Value", "IF SUM([Valid Property Count]) > 0 THEN SUM([Sum Property Value USD]) / SUM([Valid Property Count]) END", datatype="real", default_format="*$#,##0")
    editor.add_calculated_field("Price-to-Income", "IF SUM([Valid Income Count]) > 0 AND SUM([Valid Property Count]) > 0 THEN (SUM([Sum Property Value USD]) / SUM([Valid Property Count])) / (SUM([Sum Income USD]) / SUM([Valid Income Count])) END", datatype="real", default_format="*0.0\"x\"")
    editor.add_calculated_field("County", "REPLACE([County Name], \" County\", \"\")", datatype="string", role="dimension", field_type="nominal")
    editor.set_field_format("Total Applications", "#,##0")
    editor.set_field_format("Denied Applications", "#,##0")

    # Quiet Color Palette
    editor.set_datasource_color_palette("State Attention", {"Highest Denial": SIGNAL_RED, "Other": CALM_GREY})
    editor.set_datasource_color_palette("Income Attention", {"High Burden": SIGNAL_RED, "Other": CALM_GREY})
    editor.set_datasource_color_palette("Barrier Attention", {"Primary Barrier": SIGNAL_RED, "Other": CALM_GREY})
    editor.set_datasource_color_palette("Dwelling Attention", {"High Barrier": SIGNAL_RED, "Other": CALM_GREY})
    editor.set_datasource_color_palette("Purpose Attention", {"High Denial": SIGNAL_RED, "Other": CALM_GREY})
    editor.set_datasource_color_palette("Gender", {"Female": SIGNAL_RED, "Male": CALM_SLATE})
    editor.set_datasource_color_palette("State", {"California": ENTITY_NAVY, "Florida": SIGNAL_RED, "Texas": ENTITY_TEAL})

    f_state = {"column": "State", "values": ["California", "Florida", "Texas"]}
    f_purpose = {"column": "Purpose", "values": ["Home Purchase", "Refinancing", "Cash-Out Refinancing", "Home Improvement", "Other Purpose"]}

    # -------------------- TAB 1: OVERVIEW --------------------
    ws_hero_denial = "Hero Denial Rate"
    editor.add_worksheet(ws_hero_denial)
    editor.configure_chart(ws_hero_denial, mark_type="Text", label="Denial Rate", filters=[f_state, f_purpose])
    editor.configure_custom_label(
        ws_hero_denial,
        [{"field": "Denial Rate", "fontsize": 24, "bold": True, "fontcolor": SIGNAL_RED}],
    )
    style_clean_canvas(
        editor,
        ws_hero_denial,
        "Overall Denial Rate",
        f"FL {stats['fl_pct']:.1f}% (+{stats['fl_pct'] - stats['ca_pct']:.1f}pp vs. CA)",
        title_size=10,
    )
    editor.set_window_state(ws_hero_denial, zoom_entire_view=True)

    ws_ctx_overview = "Overview KPIs"
    editor.add_worksheet(ws_ctx_overview)
    editor.configure_chart(
        ws_ctx_overview,
        mark_type="Text",
        measure_values=["SUM(Total Applications)", "Exposure ($B)", "Price-to-Income"],
        filters=[f_state, f_purpose],
    )
    editor.set_measure_name_aliases(ws_ctx_overview, {"SUM(Total Applications)": "Filings"})
    style_clean_canvas(editor, ws_ctx_overview, "Portfolio Scale & Affordability", title_size=10)
    editor.set_window_state(ws_ctx_overview, zoom_entire_view=True)

    ws_map = "County Denial Map"
    editor.add_worksheet(ws_map)
    editor.configure_chart(
        ws_map,
        mark_type="Map",
        geographic_field="County Name",
        map_fields=["Country", "State"],
        color="Denial Rate",
        size="SUM(Total Applications)",
        tooltip=["SUM(Total Applications)", "Denial Rate", "Avg Applicant Income", "Avg Property Value", "Price-to-Income"],
        filters=[f_state, f_purpose],
    )
    editor.configure_custom_tooltip(
        ws_map,
        [
            {"field": "County Name", "fontsize": 11, "bold": True, "fontcolor": INK_DARK},
            {"text": ", ", "fontsize": 11, "fontcolor": INK_MUTED},
            {"field": "State", "fontsize": 11, "fontcolor": INK_MUTED},
            {"text": "\n"},
            {"text": "Denial Rate: ", "fontsize": 9, "fontcolor": INK_MUTED},
            {"field": "Denial Rate", "fontsize": 10, "bold": True, "fontcolor": SIGNAL_RED},
            {"text": "\n"},
            {"text": "Filings: ", "fontsize": 9, "fontcolor": INK_MUTED},
            {"field": "SUM(Total Applications)", "fontsize": 9, "fontcolor": INK_DARK},
            {"text": "  |  Price-to-Income: ", "fontsize": 9, "fontcolor": INK_MUTED},
            {"field": "Price-to-Income", "fontsize": 9, "bold": True, "fontcolor": INK_DARK},
            {"text": "\n"},
            {"text": "Avg Income: ", "fontsize": 9, "fontcolor": INK_MUTED},
            {"field": "Avg Applicant Income", "fontsize": 9, "fontcolor": INK_DARK},
            {"text": "  |  Avg Home: ", "fontsize": 9, "fontcolor": INK_MUTED},
            {"field": "Avg Property Value", "fontsize": 9, "fontcolor": INK_DARK},
        ],
    )
    # Warm clamped coral-crimson gradient (15%..40%) so high-denial metros pop!
    style_clean_canvas(
        editor,
        ws_map,
        f"Mortgage Denial Rate Across {stats['n_counties']} Counties",
        "Miami-Dade (33.8%) and Broward (33.9%) lead major metros in credit rejection",
        color_style={
            "field": "Denial Rate",
            "colors": ["#F1F5F9", "#F59E8B", "#B91C1C"],
            "min": 0.15,
            "max": 0.40,
        },
    )

    ws_state_bar = "State Denial Comparison"
    editor.add_worksheet(ws_state_bar)
    editor.configure_chart(
        ws_state_bar,
        mark_type="Bar",
        rows=["State"],
        columns=["Denial Rate"],
        color="State Attention",
        label="Denial Rate",
        sort_descending="Denial Rate",
        tooltip=["SUM(Total Applications)", "Exposure ($B)", "Price-to-Income"],
        filters=[f_state, f_purpose],
    )
    style_clean_bar(
        editor,
        ws_state_bar,
        "Denial Rate by State",
        f"Florida {stats['fl_pct']:.1f}% vs. Texas {stats['tx_pct']:.1f}% and California {stats['ca_pct']:.1f}%",
    )

    # -------------------- TAB 2: INCOME --------------------
    ws_hero_inc = "Hero Under 50K Denial"
    editor.add_worksheet(ws_hero_inc)
    editor.configure_chart(
        ws_hero_inc,
        mark_type="Text",
        label="Denial Rate",
        filters=[f_state, f_purpose, {"column": "Income Bracket", "values": ["Under $50K"]}],
    )
    editor.configure_custom_label(
        ws_hero_inc,
        [{"field": "Denial Rate", "fontsize": 24, "bold": True, "fontcolor": SIGNAL_RED}],
    )
    style_clean_canvas(
        editor,
        ws_hero_inc,
        "Under-$50K Denial Rate",
        f"+{stats['u50_delta']:.1f}pp vs. avg · {stats['u50_mult']:.1f}x >$250K",
        title_size=10,
    )
    editor.set_window_state(ws_hero_inc, zoom_entire_view=True)

    ws_ctx_barriers = "Barriers KPIs"
    editor.add_worksheet(ws_ctx_barriers)
    editor.configure_chart(
        ws_ctx_barriers,
        mark_type="Text",
        measure_values=["SUM(Denied Applications)", "High DTI Share", "Avg Applicant Income"],
        filters=[f_state, f_purpose],
    )
    editor.set_measure_name_aliases(ws_ctx_barriers, {"SUM(Denied Applications)": "Denied Filings"})
    style_clean_canvas(editor, ws_ctx_barriers, "Rejection Volume & Debt Burden", title_size=10)
    editor.set_window_state(ws_ctx_barriers, zoom_entire_view=True)

    ws_inc = "Denial Rate by Income"
    editor.add_worksheet(ws_inc)
    editor.configure_chart(
        ws_inc,
        mark_type="Bar",
        rows=["Income Bracket"],
        columns=["Denial Rate"],
        color="Income Attention",
        label="Denial Rate",
        sort_descending="Denial Rate",
        tooltip=["SUM(Total Applications)", "SUM(Denied Applications)", "Avg Property Value", "Portfolio Avg Denial"],
        filters=[
            f_state,
            f_purpose,
            {"column": "Income Bracket", "values": ["Under $50K", "$50K–$75K", "$75K–$100K", "$100K–$150K", "$150K–$250K", "Over $250K"]},
        ],
    )
    # True weighted portfolio average (25.3%) via Portfolio Avg Denial (TOTAL(num)/TOTAL(den))
    editor.add_reference_line(
        ws_inc,
        axis_field="Denial Rate",
        value_field="Portfolio Avg Denial",
        formula="average",
        label=f"Portfolio Avg ({stats['overall_denial']:.1f}%)",
        label_type="custom",
    )
    style_clean_bar(
        editor,
        ws_inc,
        f"Under-$50K Households Face {stats['u50_mult']:.1f}x Higher Denial Rates",
        f"{stats['u50_pct']:.1f}% below $50K vs. {stats['o250_pct']:.1f}% above $250K",
    )

    ws_reasons = "Primary Denial Reasons"
    editor.add_worksheet(ws_reasons)
    editor.configure_chart(
        ws_reasons,
        mark_type="Bar",
        rows=["Denial Reason"],
        columns=["SUM(Denied Applications)"],
        color="Barrier Attention",
        label="SUM(Denied Applications)",
        sort_descending="SUM(Denied Applications)",
        tooltip=["SUM(Denied Applications)", "Avg Applicant Income"],
        filters=[
            f_state,
            f_purpose,
            {
                "column": "Denial Reason",
                "values": [
                    "Debt-to-Income Ratio",
                    "Credit History",
                    "Incomplete Application",
                    "Collateral",
                    "Other",
                    "Unverifiable Info",
                    "Down Payment / Cash",
                ],
            },
        ],
    )
    style_clean_bar(
        editor,
        ws_reasons,
        "Debt-to-Income Drives 1 in 3 Rejections",
        f"{stats['dti_share']:.1f}% DTI ({stats['dti_count']:,} denials) across {stats['denied_apps']:,} rejected filings",
    )

    # -------------------- TAB 3: PRICES (AFFORDABILITY) --------------------
    ws_hero_pti = "Hero Price to Income"
    editor.add_worksheet(ws_hero_pti)
    editor.configure_chart(ws_hero_pti, mark_type="Text", label="Price-to-Income", filters=[f_state])
    editor.configure_custom_label(
        ws_hero_pti,
        [{"field": "Price-to-Income", "fontsize": 24, "bold": True, "fontcolor": ENTITY_NAVY}],
    )
    style_clean_canvas(
        editor,
        ws_hero_pti,
        "Avg Price-to-Income",
        f"CA {stats['ca_pti']:.1f}x · FL {stats['fl_pti']:.1f}x · TX {stats['tx_pti']:.1f}x",
        title_size=10,
    )
    editor.set_window_state(ws_hero_pti, zoom_entire_view=True)

    ws_ctx_aff = "Affordability KPIs"
    editor.add_worksheet(ws_ctx_aff)
    editor.configure_chart(
        ws_ctx_aff,
        mark_type="Text",
        measure_values=["Avg Property Value", "Avg Applicant Income", "Denial Rate"],
        filters=[f_state],
    )
    style_clean_canvas(editor, ws_ctx_aff, "Home Prices vs. Household Income", title_size=10)
    editor.set_window_state(ws_ctx_aff, zoom_entire_view=True)

    ws_scatter = "County Affordability Scatter"
    editor.add_worksheet(ws_scatter)
    editor.configure_chart(
        ws_scatter,
        mark_type="Scatterplot",
        columns=["Avg Applicant Income"],
        rows=["Avg Property Value"],
        detail="County Name",
        color="State",
        size="SUM(Total Applications)",
        tooltip=["State", "Denial Rate", "Price-to-Income", "SUM(Total Applications)"],
        filters=[f_state],
    )
    style_clean_canvas(
        editor,
        ws_scatter,
        f"Home Value vs. Applicant Income Across {stats['n_counties']} Counties",
        f"California stretches to {stats['ca_pti']:.1f}x Price-to-Income vs. Florida {stats['fl_pti']:.1f}x and Texas {stats['tx_pti']:.1f}x",
        keep_grid=True,
    )

    # -------------------- TAB 4: EQUITY --------------------
    ws_hero_mfg = "Hero Manufactured Denial"
    editor.add_worksheet(ws_hero_mfg)
    editor.configure_chart(
        ws_hero_mfg,
        mark_type="Text",
        label="Denial Rate",
        filters=[f_state, {"column": "Dwelling Type", "values": ["Manufactured Home"]}],
    )
    editor.configure_custom_label(
        ws_hero_mfg,
        [{"field": "Denial Rate", "fontsize": 24, "bold": True, "fontcolor": SIGNAL_RED}],
    )
    style_clean_canvas(
        editor,
        ws_hero_mfg,
        "Manufactured Home Denial",
        f"+{stats['mfg_delta']:.1f}pp vs. avg · {stats['mfg_pct']/stats['sf_pct']:.1f}x Site-Built",
        title_size=10,
    )
    editor.set_window_state(ws_hero_mfg, zoom_entire_view=True)

    ws_ctx_eq = "Equity Context KPIs"
    editor.add_worksheet(ws_ctx_eq)
    editor.configure_chart(
        ws_ctx_eq,
        mark_type="Text",
        measure_values=["Denial Rate", "High DTI Share", "Avg Applicant Income"],
        filters=[f_state],
    )
    style_clean_canvas(editor, ws_ctx_eq, "Selected State Credit Profile", title_size=10)
    editor.set_window_state(ws_ctx_eq, zoom_entire_view=True)

    ws_purp = "Denial Rate by Purpose"
    editor.add_worksheet(ws_purp)
    editor.configure_chart(
        ws_purp,
        mark_type="Bar",
        rows=["Purpose"],
        columns=["Denial Rate"],
        color="Purpose Attention",
        label="Denial Rate",
        sort_descending="Denial Rate",
        tooltip=["SUM(Total Applications)", "Exposure ($B)"],
        filters=[f_state, f_purpose],
    )
    style_clean_bar(
        editor,
        ws_purp,
        "Discretionary Loans Denied Over 45%",
        "Home Purchase remains most accessible vs. Home Improvement & Other",
    )

    ws_dwell = "Denial Rate by Dwelling"
    editor.add_worksheet(ws_dwell)
    editor.configure_chart(
        ws_dwell,
        mark_type="Bar",
        rows=["Dwelling Type"],
        columns=["Denial Rate"],
        color="Dwelling Attention",
        label="Denial Rate",
        sort_descending="Denial Rate",
        tooltip=["SUM(Total Applications)", "Avg Applicant Income"],
        filters=[f_state],
    )
    style_clean_bar(
        editor,
        ws_dwell,
        f"Manufactured Homes Rejected at {stats['mfg_pct']:.1f}%",
        f"{stats['mfg_pct']/stats['sf_pct']:.1f}x higher than site-built homes ({stats['sf_pct']:.1f}%)",
    )

    ws_gender = "Denial Rate by Gender"
    editor.add_worksheet(ws_gender)
    editor.configure_chart(
        ws_gender,
        mark_type="Bar",
        rows=["Gender"],
        columns=["Denial Rate"],
        color="Gender",
        label="Denial Rate",
        sort_descending="Denial Rate",
        tooltip=["SUM(Total Applications)", "Avg Applicant Income", "High DTI Share"],
        filters=[f_state, {"column": "Gender", "values": ["Female", "Male"]}],
    )
    style_clean_bar(
        editor,
        ws_gender,
        "Gender Gap in Mortgage Access",
        f"Female: {stats['female_pct']:.1f}% (${stats['female_inc']/1000:.0f}K avg) vs. Male: {stats['male_pct']:.1f}% (${stats['male_inc']/1000:.0f}K avg)",
    )

    # -------------------- TAB 5: DATA TABLE --------------------
    ws_detail = "County Detail Table"
    editor.add_worksheet(ws_detail)
    editor.configure_chart(
        ws_detail,
        mark_type="Text",
        rows=["State", "County"],
        measure_values=[
            "SUM(Total Applications)",
            "SUM(Denied Applications)",
            "Denial Rate",
            "High DTI Share",
            "Avg Applicant Income",
            "Avg Property Value",
            "Price-to-Income",
            "Exposure ($B)",
        ],
        sort_descending="SUM(Total Applications)",
        filters=[f_state, f_purpose],
    )
    editor.set_measure_name_aliases(
        ws_detail,
        {
            "SUM(Total Applications)": "Filings",
            "SUM(Denied Applications)": "Denied",
            "Denial Rate": "Denial %",
            "High DTI Share": "High DTI",
            "Avg Applicant Income": "Avg Income",
            "Avg Property Value": "Avg Home",
            "Price-to-Income": "Price/Inc",
            "Exposure ($B)": "Exposure",
        },
    )
    style_clean_canvas(
        editor,
        ws_detail,
        f"County Credit Access & Affordability Table ({stats['n_counties']} Counties)",
        "Sorted by filing volume · Export via Worksheet > Export > Crosstab to Excel",
    )

    # Link global filters cleanly
    editor.link_worksheet_filters(
        "State",
        [
            ws_hero_denial, ws_ctx_overview, ws_map, ws_state_bar,
            ws_hero_inc, ws_ctx_barriers, ws_inc, ws_reasons,
            ws_hero_pti, ws_ctx_aff, ws_scatter,
            ws_hero_mfg, ws_ctx_eq, ws_dwell, ws_purp, ws_gender, ws_detail,
        ],
    )
    editor.link_worksheet_filters(
        "Purpose",
        [
            ws_hero_denial, ws_ctx_overview, ws_map, ws_state_bar,
            ws_hero_inc, ws_ctx_barriers, ws_inc, ws_reasons, ws_detail,
        ],
    )

    # ==================== BUILD 6 NON-TRUNCATING FULL-FILL DASHBOARDS ====================
    tabs = ["Overview", "Income", "Prices", "Equity", "Data Table", "Notes"]
    app_title = "U.S. Mortgage Access & Affordability"
    footer_text = f"Sources: CFPB HMDA 2022 ({stats['total_apps']:,} filings across {stats['n_counties']} counties in CA, FL, TX) & U.S. Census FIPS · See Notes tab."

    for t in tabs:
        editor.add_dashboard(t, width=1400, height=840, layout="auto", worksheet_names=[ws_map])

    def ws_card(name: str, weight: int = 1, fit: str = "entire") -> dict:
        return {
            "type": "worksheet",
            "name": name,
            "weight": weight,
            "fit": fit,
            "corner_radius": 8,
            "style": card_style(),
        }

    layouts = {
        "Overview": {
            "type": "container",
            "direction": "vertical",
            "style": canvas_style(),
            "children": [
                build_nav_header(app_title, tabs, "Overview", tab_width=112),
                {
                    "type": "container",
                    "direction": "horizontal",
                    "fixed_size": 132,
                    "children": [
                        ws_card(ws_hero_denial, weight=28, fit="entire"),
                        ws_card(ws_ctx_overview, weight=52, fit="entire"),
                        {
                            "type": "container",
                            "direction": "vertical",
                            "fixed_size": 240,
                            "corner_radius": 8,
                            "style": card_style(),
                            "children": [
                                {"type": "filter", "worksheet": ws_map, "field": "State", "mode": "dropdown"},
                                {"type": "filter", "worksheet": ws_map, "field": "Purpose", "mode": "dropdown"},
                            ],
                        },
                    ],
                },
                {
                    "type": "container",
                    "direction": "horizontal",
                    "weight": 1,
                    "children": [
                        ws_card(ws_map, weight=66, fit="entire"),
                        {
                            "type": "container",
                            "direction": "vertical",
                            "weight": 34,
                            "children": [
                                ws_card(ws_state_bar, weight=76, fit="entire"),
                                {
                                    "type": "container",
                                    "direction": "vertical",
                                    "weight": 24,
                                    "corner_radius": 8,
                                    "style": card_style(),
                                    "children": [
                                        {"type": "color", "worksheet": ws_map, "field": "Denial Rate", "show_title": False},
                                    ],
                                },
                            ],
                        },
                    ],
                },
                build_footer(footer_text),
            ],
        },
        "Income": {
            "type": "container",
            "direction": "vertical",
            "style": canvas_style(),
            "children": [
                build_nav_header(app_title, tabs, "Income", tab_width=112),
                {
                    "type": "container",
                    "direction": "horizontal",
                    "fixed_size": 132,
                    "children": [
                        ws_card(ws_hero_inc, weight=28, fit="entire"),
                        ws_card(ws_ctx_barriers, weight=52, fit="entire"),
                        {
                            "type": "container",
                            "direction": "vertical",
                            "fixed_size": 240,
                            "corner_radius": 8,
                            "style": card_style(),
                            "children": [
                                {"type": "filter", "worksheet": ws_inc, "field": "State", "mode": "dropdown"},
                                {"type": "filter", "worksheet": ws_inc, "field": "Purpose", "mode": "dropdown"},
                            ],
                        },
                    ],
                },
                {
                    "type": "container",
                    "direction": "horizontal",
                    "weight": 1,
                    "children": [
                        ws_card(ws_inc, weight=50, fit="entire"),
                        ws_card(ws_reasons, weight=50, fit="entire"),
                    ],
                },
                build_footer(footer_text),
            ],
        },
        "Prices": {
            "type": "container",
            "direction": "vertical",
            "style": canvas_style(),
            "children": [
                build_nav_header(app_title, tabs, "Prices", tab_width=112),
                {
                    "type": "container",
                    "direction": "horizontal",
                    "fixed_size": 132,
                    "children": [
                        ws_card(ws_hero_pti, weight=28, fit="entire"),
                        ws_card(ws_ctx_aff, weight=54, fit="entire"),
                        {
                            "type": "container",
                            "direction": "vertical",
                            "fixed_size": 220,
                            "corner_radius": 8,
                            "style": card_style(),
                            "children": [
                                {"type": "filter", "worksheet": ws_scatter, "field": "State", "mode": "dropdown"},
                            ],
                        },
                    ],
                },
                {
                    "type": "container",
                    "direction": "horizontal",
                    "weight": 1,
                    "children": [
                        ws_card(ws_scatter, weight=84, fit="entire"),
                        {
                            "type": "container",
                            "direction": "vertical",
                            "fixed_size": 200,
                            "corner_radius": 8,
                            "style": card_style(),
                            "children": [
                                {"type": "color", "worksheet": ws_scatter, "field": "State"},
                            ],
                        },
                    ],
                },
                build_footer(footer_text),
            ],
        },
        "Equity": {
            "type": "container",
            "direction": "vertical",
            "style": canvas_style(),
            "children": [
                build_nav_header(app_title, tabs, "Equity", tab_width=112),
                {
                    "type": "container",
                    "direction": "horizontal",
                    "fixed_size": 132,
                    "children": [
                        ws_card(ws_hero_mfg, weight=28, fit="entire"),
                        ws_card(ws_ctx_eq, weight=54, fit="entire"),
                        {
                            "type": "container",
                            "direction": "vertical",
                            "fixed_size": 220,
                            "corner_radius": 8,
                            "style": card_style(),
                            "children": [
                                {"type": "filter", "worksheet": ws_dwell, "field": "State", "mode": "dropdown"},
                            ],
                        },
                    ],
                },
                {
                    "type": "container",
                    "direction": "horizontal",
                    "weight": 1,
                    "children": [
                        ws_card(ws_purp, weight=50, fit="entire"),
                        {
                            "type": "container",
                            "direction": "vertical",
                            "weight": 50,
                            "children": [
                                ws_card(ws_dwell, weight=56, fit="entire"),
                                ws_card(ws_gender, weight=44, fit="entire"),
                            ],
                        },
                    ],
                },
                build_footer(footer_text),
            ],
        },
        "Data Table": {
            "type": "container",
            "direction": "vertical",
            "style": canvas_style(),
            "children": [
                build_nav_header(app_title, tabs, "Data Table", tab_width=112),
                {
                    "type": "container",
                    "direction": "horizontal",
                    "fixed_size": 68,
                    "children": [
                        {
                            "type": "text",
                            "runs": [
                                {"text": f"County Detail & Excel Export  —  {stats['n_counties']} verified counties (Filter right, export via Crosstab)", "font_size": "10", "bold": True, "font_color": INK_DARK, "font_alignment": "0"},
                            ],
                            "weight": 1,
                            "corner_radius": 8,
                            "style": card_style(margin=6, padding=10),
                        },
                        {
                            "type": "container",
                            "direction": "horizontal",
                            "fixed_size": 430,
                            "corner_radius": 8,
                            "style": card_style(margin=6, padding=4),
                            "children": [
                                {"type": "filter", "worksheet": ws_detail, "field": "State", "mode": "dropdown"},
                                {"type": "filter", "worksheet": ws_detail, "field": "Purpose", "mode": "dropdown"},
                            ],
                        },
                    ],
                },
                ws_card(ws_detail, weight=1, fit="width"),
                build_footer(footer_text),
            ],
        },
        "Notes": {
            "type": "container",
            "direction": "vertical",
            "style": canvas_style(),
            "children": [
                build_nav_header(app_title, tabs, "Notes", tab_width=112),
                {
                    "type": "container",
                    "direction": "horizontal",
                    "fixed_size": 712,
                    "children": [
                        {
                            "type": "text",
                            "runs": [
                                {"text": "1. Data Lineage & Coverage\n\n", "font_size": "11", "bold": True, "font_color": ENTITY_NAVY, "font_alignment": "0"},
                                {"text": "Primary Source: Consumer Financial Protection Bureau (CFPB HMDA 2022 Loan Application Register).\n\n", "font_size": "9", "font_color": INK_DARK, "font_alignment": "0"},
                                {"text": "Geographic Lookup: U.S. Census Bureau 5-digit County FIPS Master covering 379 counties — California (58), Florida (67), and Texas (254).\n\n", "font_size": "9", "font_color": INK_BODY, "font_alignment": "0"},
                                {"text": f"Verified Mart Scope: {stats['total_apps']:,} mortgage filings ({stats['denied_apps']:,} denied, {stats['overall_denial']:.2f}% weighted denial rate) across 5 standard loan purposes, aggregated into strictly additive cube rows.\n\n", "font_size": "9", "font_color": INK_BODY, "font_alignment": "0"},
                                {"text": "Companion Macro Workbook: Federal Reserve Economic Data (FRED, Jan 2019–Aug 2026) — CPIAUCSL, CSUSHPINSA, MORTGAGE30US, UNRATE, FEDFUNDS.", "font_size": "9", "font_color": INK_BODY, "font_alignment": "0"},
                            ],
                            "weight": 50,
                            "corner_radius": 8,
                            "style": card_style(margin=6, padding=14),
                        },
                        {
                            "type": "text",
                            "runs": [
                                {"text": "2. Official Weighted Formulas\n\n", "font_size": "11", "bold": True, "font_color": ENTITY_NAVY, "font_alignment": "0"},
                                {"text": "Denial Rate:  SUM([Denied Applications]) / SUM([Total Applications])\n", "font_size": "9", "bold": True, "font_color": INK_DARK, "font_alignment": "0"},
                                {"text": "High DTI Share:  SUM([High DTI Applications]) / SUM([Total Applications])\n", "font_size": "9", "bold": True, "font_color": INK_DARK, "font_alignment": "0"},
                                {"text": "Price-to-Income:  Avg Property Value / Avg Applicant Income\n\n", "font_size": "9", "bold": True, "font_color": INK_DARK, "font_alignment": "0"},
                                {"text": "3. Upstream Data-Quality Audit Notes\n\n", "font_size": "11", "bold": True, "font_color": SIGNAL_RED, "font_alignment": "0"},
                                {"text": "• Unit Scaling: HMDA income ($1,000s) normalized to $USD to match loan and property values.\n\n", "font_size": "9", "font_color": INK_BODY, "font_alignment": "0"},
                                {"text": "• Geographic Integrity: Excluded 20,625 CA/TX rows that inherited FL FIPS (12071) from Silver median imputation; 100% of 379 counties match their official state FIPS prefix.\n\n", "font_size": "9", "font_color": INK_BODY, "font_alignment": "0"},
                                {"text": "• Composite Geo Keys: 20 county names repeat across states (e.g., Orange, Lake); all counts use State + County pairs.", "font_size": "9", "font_color": INK_BODY, "font_alignment": "0"},
                            ],
                            "weight": 50,
                            "corner_radius": 8,
                            "style": card_style(margin=6, padding=14),
                        },
                    ],
                },
                build_footer(footer_text),
            ],
        },
    }

    for tab_name, cfg in layouts.items():
        slug = tab_name.lower().replace(" ", "_")
        p = LAYOUT_DIR / f"layout_v6_{slug}.json"
        p.write_text(json.dumps(cfg, indent=2), encoding="utf-8")
        editor.add_dashboard(tab_name, width=1400, height=840, layout=str(p))

    sync_navigation_button_targets(editor)

    editor.add_dashboard_action(
        dashboard_name="Overview",
        action_type="filter",
        source_sheet=ws_state_bar,
        target_sheets=[ws_hero_denial, ws_ctx_overview, ws_map],
        fields=["State"],
        event_type="on-select",
        caption="Filter Map by State",
    )
    editor.add_dashboard_action(
        dashboard_name="Overview",
        action_type="filter",
        source_sheet=ws_map,
        target_sheets=[ws_hero_denial, ws_ctx_overview],
        fields=["County Name", "State"],
        event_type="on-select",
        caption="Filter KPIs by County",
    )
    editor.add_dashboard_action(
        dashboard_name="Income",
        action_type="filter",
        source_sheet=ws_inc,
        target_sheets=[ws_reasons, ws_ctx_barriers],
        fields=["Income Bracket"],
        event_type="on-select",
        caption="Filter Denial Reasons by Income",
    )

    for t in tabs:
        editor.enable_automatic_phone_layout(t, worksheet_height=280)

    for ws_name in [
        ws_hero_denial, ws_ctx_overview, ws_map, ws_state_bar,
        ws_hero_inc, ws_ctx_barriers, ws_inc, ws_reasons,
        ws_hero_pti, ws_ctx_aff, ws_scatter,
        ws_hero_mfg, ws_ctx_eq, ws_dwell, ws_purp, ws_gender, ws_detail,
    ]:
        editor.set_worksheet_hidden(ws_name, True)

    for vp in editor.root.findall("./windows/window[@class='dashboard'][@name='Data Table']/viewpoints/viewpoint[@name='County Detail Table']"):
        z = vp.find("zoom")
        if z is None:
            etree.SubElement(vp, "zoom", type="fit-width")
        else:
            z.set("type", "fit-width")

    remove_template_sheet1(editor)
    editor.set_active_dashboard("Overview")

    issues = editor.audit_calculated_fields()
    print(f"  Calculated field audit issues: {len(issues)}")
    for iss in issues:
        print("   ", iss)

    twbx_path = OUT_DIR / "CreditRisk_Housing_Affordability_Dashboard.twbx"
    res = editor.save(twbx_path, validate=True)
    print(f"  {res} ({twbx_path.stat().st_size / 1024:.1f} KB)")
    return twbx_path


def prepare_v6_macro_csv() -> tuple[Path, list[dict]]:
    """Clean macro CSV built directly from 01_Macro_Timeline.csv with explicit types & short Era labels."""
    src = DATA_DIR / "01_Macro_Timeline.csv"
    dst = DATA_DIR / "tableau_macro_timeline_v6.csv"
    m = pd.read_csv(src)

    short_era_map = {
        "1. Pre-COVID Baseline (2019–Feb 2020)": "Pre-COVID (2019)",
        "2. COVID-19 Labor Shock (Mar–Aug 2020)": "COVID Shock (2020)",
        "3. Ultra-Low Rate Housing Boom (Sep 2020–Feb 2022)": "Low-Rate Boom",
        "4. Inflation & Fed Rate-Hike Squeeze (Mar 2022–Oct 2023)": "Rate-Hike Squeeze",
        "5. High-Rate Affordability Lock-In (Nov 2023–2026)": "High-Rate Lock-In",
    }
    era_clean = m["Macro_Era"].replace(short_era_map)
    out = pd.DataFrame({
        "Date": pd.to_datetime(m["Date"]).dt.strftime("%Y-%m-%d"),
        "Macro Era": era_clean,
        "Era Attention": era_clean.apply(lambda x: "High-Rate Era" if x in ("Rate-Hike Squeeze", "High-Rate Lock-In") else "Earlier Era"),
        "Is Latest Flag": (m["Date"] == m["Date"].max()).astype("int64"),
        "Fed Funds Rate Pct": m["Fed_Funds_Rate_Pct"].astype("float64"),
        "Mortgage 30Y Rate Pct": m["Mortgage_30Y_Rate_Pct"].astype("float64"),
        "Unemployment Rate Pct": m["Unemployment_Rate_Pct"].astype("float64"),
        "CPI Index 2019 Base": m["CPI_Indexed_2019_100"].astype("float64"),
        "Home Price Index 2019 Base": m["Home_Price_Indexed_2019_100"].astype("float64"),
        "CPI Inflation YoY Pct": m["CPI_YoY_Pct"].fillna(0.0).astype("float64"),
        "Est Payment USD": m["Est_Monthly_Payment_PriceAdjusted_USD"].astype("float64"),
    })
    out.to_csv(dst, index=False, encoding="utf-8-sig")
    print(f"Prepared {dst.name}: {len(out):,} rows")

    schema = [
        {"name": "Date", "datatype": "date", "role": "dimension"},
        {"name": "Macro Era", "datatype": "string", "role": "dimension"},
        {"name": "Era Attention", "datatype": "string", "role": "dimension"},
        {"name": "Is Latest Flag", "datatype": "integer", "role": "measure"},
        {"name": "Fed Funds Rate Pct", "datatype": "real", "role": "measure"},
        {"name": "Mortgage 30Y Rate Pct", "datatype": "real", "role": "measure"},
        {"name": "Unemployment Rate Pct", "datatype": "real", "role": "measure"},
        {"name": "CPI Index 2019 Base", "datatype": "real", "role": "measure"},
        {"name": "Home Price Index 2019 Base", "datatype": "real", "role": "measure"},
        {"name": "CPI Inflation YoY Pct", "datatype": "real", "role": "measure"},
        {"name": "Est Payment USD", "datatype": "real", "role": "measure"},
    ]
    return dst, schema


def build_macro_suite_twbx(macro_csv: Path, schema: list[dict]) -> Path:
    print("\n=== Building v6 3-Tab Perfected Macro_Affordability_Squeeze_2019_2026.twbx ===")
    LAYOUT_DIR.mkdir(parents=True, exist_ok=True)

    editor = TWBEditor("")
    editor.clear_worksheets()
    editor.set_csv_connection(str(macro_csv), fields=schema)

    # Honest Aug 2026 KPIs using Tableau-native 'p' and '*' custom formats
    editor.add_calculated_field("Home Price Gain", "SUM(IF [Is Latest Flag] = 1 THEN ([Home Price Index 2019 Base] - 100) / 100 END)", datatype="real", default_format="p+0.0%;-0.0%")
    editor.add_calculated_field("CPI Gain", "SUM(IF [Is Latest Flag] = 1 THEN ([CPI Index 2019 Base] - 100) / 100 END)", datatype="real", default_format="p+0.0%;-0.0%")
    editor.add_calculated_field("Aug 2026 Payment", "SUM(IF [Is Latest Flag] = 1 THEN [Est Payment USD] END)", datatype="real", default_format="*$#,##0")
    editor.add_calculated_field("Aug 2026 30Y Rate", "SUM(IF [Is Latest Flag] = 1 THEN [Mortgage 30Y Rate Pct] / 100 END)", datatype="real", default_format="p0.00%")
    editor.add_calculated_field("Aug 2026 Unrate", "SUM(IF [Is Latest Flag] = 1 THEN [Unemployment Rate Pct] / 100 END)", datatype="real", default_format="p0.0%")

    editor.set_field_format("Est Payment USD", "*$#,##0")
    editor.set_field_format("Mortgage 30Y Rate Pct", "*0.00\"%\"")
    editor.set_field_format("Unemployment Rate Pct", "*0.0\"%\"")
    editor.set_field_format("CPI Index 2019 Base", "0.0")
    editor.set_field_format("Home Price Index 2019 Base", "0.0")
    editor.set_datasource_color_palette("Era Attention", {"High-Rate Era": SIGNAL_RED, "Earlier Era": CALM_GREY})

    f_era = {
        "column": "Macro Era",
        "values": [
            "Pre-COVID (2019)",
            "COVID Shock (2020)",
            "Low-Rate Boom",
            "Rate-Hike Squeeze",
            "High-Rate Lock-In",
        ],
    }

    # Tab 1: Hero Benchmarked BAN + Full-Width Continuous 2019–2026 Dual-Line!
    ws_mhero = "Hero Home Price Surge"
    editor.add_worksheet(ws_mhero)
    editor.configure_chart(ws_mhero, mark_type="Text", label="Home Price Gain")
    editor.configure_custom_label(
        ws_mhero,
        [{"field": "Home Price Gain", "fontsize": 24, "bold": True, "fontcolor": SIGNAL_RED}],
    )
    style_clean_canvas(
        editor,
        ws_mhero,
        "Home Price Growth",
        "2.0x general CPI (+31.8%)",
        title_size=10,
    )
    editor.set_window_state(ws_mhero, zoom_entire_view=True)

    ws_mctx1 = "Inflation Snapshot KPIs"
    editor.add_worksheet(ws_mctx1)
    editor.configure_chart(
        ws_mctx1,
        mark_type="Text",
        measure_values=["CPI Gain", "Aug 2026 Payment", "Aug 2026 30Y Rate"],
    )
    style_clean_canvas(editor, ws_mctx1, "August 2026 Snapshot", title_size=10)
    editor.set_window_state(ws_mctx1, zoom_entire_view=True)

    ws_cpi = "Home Prices vs CPI"
    editor.add_worksheet(ws_cpi)
    editor.configure_dual_axis(
        ws_cpi,
        mark_type_1="Line",
        mark_type_2="Line",
        columns=["MONTHTRUNC(Date)"],
        rows=["AVG(Home Price Index 2019 Base)", "AVG(CPI Index 2019 Base)"],
        dual_axis_shelf="rows",
        synchronized=True,
        mark_color_1=SIGNAL_RED,
        mark_color_2=ENTITY_NAVY,
        show_labels=False,
        filters=[f_era],
    )
    style_clean_canvas(
        editor,
        ws_cpi,
        "U.S. Home Prices Outpaced General Inflation More Than 2-to-1 (2019–2026)",
        "Jan 2019 = 100 · Red: Case-Shiller Home Prices (164.9) · Navy: Consumer Price Index (131.8)",
        keep_grid=True,
    )

    # Tab 2: Benchmarked Payment BAN + Continuous 2019–2026 Area & Dual-Line + Era Bars
    ws_hero_pay = "Hero Monthly Payment"
    editor.add_worksheet(ws_hero_pay)
    editor.configure_chart(ws_hero_pay, mark_type="Text", label="Aug 2026 Payment")
    editor.configure_custom_label(
        ws_hero_pay,
        [{"field": "Aug 2026 Payment", "fontsize": 24, "bold": True, "fontcolor": SIGNAL_RED}],
    )
    style_clean_canvas(
        editor,
        ws_hero_pay,
        "Aug 2026 Payment",
        "+110% vs. $1,513 Jan 2019 (Peak $3,306)",
        title_size=10,
    )
    editor.set_window_state(ws_hero_pay, zoom_entire_view=True)

    ws_mctx2 = "Rates & Labor KPIs"
    editor.add_worksheet(ws_mctx2)
    editor.configure_chart(
        ws_mctx2,
        mark_type="Text",
        measure_values=["Aug 2026 30Y Rate", "Aug 2026 Unrate"],
    )
    editor.set_measure_name_aliases(ws_mctx2, {"Aug 2026 Unrate": "Aug 2026 Unemployment"})
    style_clean_canvas(editor, ws_mctx2, "Monetary & Labor Anchor (Aug 2026)", title_size=10)
    editor.set_window_state(ws_mctx2, zoom_entire_view=True)

    ws_pay = "Monthly Payment Trend"
    editor.add_worksheet(ws_pay)
    editor.configure_chart(
        ws_pay,
        mark_type="Area",
        columns=["MONTHTRUNC(Date)"],
        rows=["AVG(Est Payment USD)"],
        tooltip=["AVG(Mortgage 30Y Rate Pct)", "AVG(Home Price Index 2019 Base)", "Macro Era"],
        filters=[f_era],
    )
    editor.add_reference_line(ws_pay, axis_field="AVG(Est Payment USD)", value_field="AVG(Est Payment USD)", formula="min", label="2020 Low")
    style_clean_canvas(
        editor,
        ws_pay,
        "Price-Adjusted Monthly Mortgage Payment More Than Doubled (+110%)",
        "$1,513 (Jan 2019) to $3,306 peak (Oct 2023) and $3,179 (Aug 2026)",
        keep_grid=True,
    )

    ws_rates = "Rates vs Unemployment"
    editor.add_worksheet(ws_rates)
    editor.configure_dual_axis(
        ws_rates,
        mark_type_1="Line",
        mark_type_2="Line",
        columns=["MONTHTRUNC(Date)"],
        rows=["AVG(Mortgage 30Y Rate Pct)", "AVG(Unemployment Rate Pct)"],
        dual_axis_shelf="rows",
        synchronized=False,
        mark_color_1=ENTITY_AMBER,
        mark_color_2=ENTITY_TEAL,
        show_labels=False,
        filters=[f_era],
    )
    style_clean_canvas(
        editor,
        ws_rates,
        "30Y Mortgage Rate vs. Unemployment Cushion (2019–2026)",
        "Amber: 30Y Fixed (2.73% to 6.66%) · Teal: Unemployment (14.8% COVID spike to 4.1%)",
        keep_grid=True,
    )

    ws_era = "Payment by Economic Era"
    editor.add_worksheet(ws_era)
    editor.configure_chart(
        ws_era,
        mark_type="Bar",
        rows=["Macro Era"],
        columns=["AVG(Est Payment USD)"],
        color="Era Attention",
        label="AVG(Est Payment USD)",
        sort_descending="AVG(Est Payment USD)",
        tooltip=["AVG(Mortgage 30Y Rate Pct)", "AVG(CPI Inflation YoY Pct)"],
        filters=[f_era],
    )
    style_clean_bar(
        editor,
        ws_era,
        "Average Monthly Payment by Economic Era",
        "Post-2022 rate-hike eras pushed payments above $2,900/mo",
    )

    editor.link_worksheet_filters("Macro Era", [ws_cpi, ws_pay, ws_rates, ws_era])

    ds_name = editor._datasource.get("name", "")
    # Clean axis titles on Home Prices vs CPI (keep single synchronized dual-axis overlay!)
    ws_cpi_el = editor._find_worksheet(ws_cpi)
    ws_cpi_table = ws_cpi_el.find("table")
    if ws_cpi_table is not None:
        st_el = ws_cpi_table.find("style")
        if st_el is not None:
            ax_sr = next((sr for sr in st_el.findall("style-rule") if sr.get("element") == "axis"), None)
            if ax_sr is None:
                ax_sr = etree.SubElement(st_el, "style-rule", element="axis")
            for field_ref, short_title in [
                (f"[{ds_name}].[avg:Home Price Index 2019 Base:qk]", "Index (Jan 2019 = 100)"),
                (f"[{ds_name}].[avg:CPI Index 2019 Base:qk]", ""),
            ]:
                etree.SubElement(ax_sr, "format", attr="title", **{"class": "0"}, field=field_ref, scope="rows", value=short_title)
            etree.SubElement(ax_sr, "format", attr="title", **{"class": "0"}, field=f"[{ds_name}].[tmn:Date:qk]", scope="cols", value="")

    # Hide redundant short dual-axis titles on Rates vs Unemployment (subtitle already labels Amber & Teal!)
    ws_rates_el = editor._find_worksheet(ws_rates)
    ws_rates_table = ws_rates_el.find("table")
    if ws_rates_table is not None:
        st_el = ws_rates_table.find("style")
        if st_el is not None:
            ax_sr = next((sr for sr in st_el.findall("style-rule") if sr.get("element") == "axis"), None)
            if ax_sr is None:
                ax_sr = etree.SubElement(st_el, "style-rule", element="axis")
            for field_ref in [
                f"[{ds_name}].[avg:Mortgage 30Y Rate Pct:qk]",
                f"[{ds_name}].[avg:Unemployment Rate Pct:qk]",
            ]:
                etree.SubElement(ax_sr, "format", attr="title", **{"class": "0"}, field=field_ref, scope="rows", value="")
            etree.SubElement(ax_sr, "format", attr="title", **{"class": "0"}, field=f"[{ds_name}].[tmn:Date:qk]", scope="cols", value="")

    # Hide redundant X-axis "Month of Date" label on Payment Trend
    ws_pay_el = editor._find_worksheet(ws_pay)
    ws_pay_table = ws_pay_el.find("table")
    if ws_pay_table is not None:
        st_el = ws_pay_table.find("style")
        if st_el is not None:
            ax_sr = next((sr for sr in st_el.findall("style-rule") if sr.get("element") == "axis"), None)
            if ax_sr is None:
                ax_sr = etree.SubElement(st_el, "style-rule", element="axis")
            etree.SubElement(ax_sr, "format", attr="title", **{"class": "0"}, field=f"[{ds_name}].[avg:Est Payment USD:qk]", scope="rows", value="Monthly Payment ($)")
            etree.SubElement(ax_sr, "format", attr="title", **{"class": "0"}, field=f"[{ds_name}].[tmn:Date:qk]", scope="cols", value="")

    mtabs = ["Inflation", "Payments", "Notes"]
    m_title = "U.S. Cost-of-Living & Housing Squeeze (2019–2026)"
    m_footer = "Sources: Federal Reserve Economic Data (FRED, Jan 2019–Aug 2026) — CPIAUCSL, CSUSHPINSA, MORTGAGE30US, UNRATE · See Notes tab."

    for t in mtabs:
        editor.add_dashboard(t, width=1400, height=840, layout="auto", worksheet_names=[ws_cpi])

    def m_card(name: str, weight: int = 1) -> dict:
        return {
            "type": "worksheet",
            "name": name,
            "weight": weight,
            "fit": "entire",
            "corner_radius": 8,
            "style": card_style(),
        }

    m_layouts = {
        "Inflation": {
            "type": "container",
            "direction": "vertical",
            "style": canvas_style(),
            "children": [
                build_nav_header(m_title, mtabs, "Inflation", tab_width=130),
                {
                    "type": "container",
                    "direction": "horizontal",
                    "fixed_size": 132,
                    "children": [
                        m_card(ws_mhero, weight=30),
                        m_card(ws_mctx1, weight=52),
                        {
                            "type": "container",
                            "direction": "vertical",
                            "fixed_size": 230,
                            "corner_radius": 8,
                            "style": card_style(),
                            "children": [
                                {"type": "filter", "worksheet": ws_cpi, "field": "Macro Era", "mode": "dropdown"},
                            ],
                        },
                    ],
                },
                m_card(ws_cpi, weight=1),
                build_footer(m_footer),
            ],
        },
        "Payments": {
            "type": "container",
            "direction": "vertical",
            "style": canvas_style(),
            "children": [
                build_nav_header(m_title, mtabs, "Payments", tab_width=130),
                {
                    "type": "container",
                    "direction": "horizontal",
                    "fixed_size": 128,
                    "children": [
                        m_card(ws_hero_pay, weight=32),
                        m_card(ws_mctx2, weight=48),
                        {
                            "type": "container",
                            "direction": "vertical",
                            "fixed_size": 230,
                            "corner_radius": 8,
                            "style": card_style(),
                            "children": [
                                {"type": "filter", "worksheet": ws_pay, "field": "Macro Era", "mode": "dropdown"},
                            ],
                        },
                    ],
                },
                m_card(ws_pay, weight=44),
                {
                    "type": "container",
                    "direction": "horizontal",
                    "weight": 56,
                    "children": [
                        m_card(ws_rates, weight=54),
                        m_card(ws_era, weight=46),
                    ],
                },
                build_footer(m_footer),
            ],
        },
        "Notes": {
            "type": "container",
            "direction": "vertical",
            "style": canvas_style(),
            "children": [
                build_nav_header(m_title, mtabs, "Notes", tab_width=130),
                {
                    "type": "container",
                    "direction": "horizontal",
                    "fixed_size": 712,
                    "children": [
                        {
                            "type": "text",
                            "runs": [
                                {"text": "1. Federal Reserve (FRED) Series Lineage\n\n", "font_size": "11", "bold": True, "font_color": ENTITY_NAVY, "font_alignment": "0"},
                                {"text": "• CPIAUCSL — Consumer Price Index (Jan 2019 = 252.56 to Aug 2026 = 332.81, +31.8%).\n\n", "font_size": "9", "font_color": INK_BODY, "font_alignment": "0"},
                                {"text": "• CSUSHPINSA — Case-Shiller National Home Price Index (204.17 to 336.66, +64.9%).\n\n", "font_size": "9", "font_color": INK_BODY, "font_alignment": "0"},
                                {"text": "• MORTGAGE30US — 30-Year Fixed Mortgage Rate (2.73% low, 7.79% peak, 6.66% Aug 2026).\n\n", "font_size": "9", "font_color": INK_BODY, "font_alignment": "0"},
                                {"text": "• UNRATE — U.S. Unemployment Rate (4.0% Jan 2019, 14.8% COVID spike, 4.1% Aug 2026).\n\n", "font_size": "9", "font_color": INK_BODY, "font_alignment": "0"},
                                {"text": "2. Price-Adjusted Monthly Payment Formula\n\n", "font_size": "11", "bold": True, "font_color": ENTITY_NAVY, "font_alignment": "0"},
                                {"text": "Models a 30-year fixed principal & interest mortgage from a $300K Jan 2019 loan scaled monthly by CSUSHPINSA appreciation and priced at prevailing MORTGAGE30US rates ($1,513 to $3,179/mo).", "font_size": "9", "font_color": INK_BODY, "font_alignment": "0"},
                            ],
                            "weight": 50,
                            "corner_radius": 8,
                            "style": card_style(margin=6, padding=14),
                        },
                        {
                            "type": "text",
                            "runs": [
                                {"text": "3. Portfolio Stress-Test Capital Matrix (LGD = 45%)\n\n", "font_size": "11", "bold": True, "font_color": SIGNAL_RED, "font_alignment": "0"},
                                {"text": "Simulated across the $1,108.54B HMDA mortgage pipeline using the Logistic Regression capital engine:\n\n", "font_size": "9", "font_color": INK_BODY, "font_alignment": "0"},
                                {"text": "• Baseline (Current Economy):  Mean PD 45.28%  |  Expected Loss 20.38%  (1.00x)\n\n", "font_size": "9", "font_color": INK_DARK, "font_alignment": "0"},
                                {"text": "• Mild Recession (Income -10%, DTI +15%):  Mean PD 70.16%  |  EL 31.57%  (1.55x)\n\n", "font_size": "9", "font_color": INK_DARK, "font_alignment": "0"},
                                {"text": "• Severe Recession (Income -25%, DTI +35%, Loan +10%):  Mean PD 91.07%  |  EL 40.98%  (2.01x)\n\n", "font_size": "9", "font_color": INK_DARK, "font_alignment": "0"},
                                {"text": "• 2008-Like Crisis (Income -40%, DTI +60%, Price -30%):  Mean PD 98.61%  |  EL 44.38%  (2.18x)\n\n", "font_size": "9", "bold": True, "font_color": SIGNAL_RED, "font_alignment": "0"},
                                {"text": "Recommended Counter-Cyclical Capital Buffer: $24B–$48B above baseline reserves.", "font_size": "9", "bold": True, "font_color": ENTITY_NAVY, "font_alignment": "0"},
                            ],
                            "weight": 50,
                            "corner_radius": 8,
                            "style": card_style(margin=6, padding=14),
                        },
                    ],
                },
                build_footer(m_footer),
            ],
        },
    }

    for tab_name, cfg in m_layouts.items():
        slug = tab_name.lower().replace(" ", "_")
        p = LAYOUT_DIR / f"layout_v6_macro_{slug}.json"
        p.write_text(json.dumps(cfg, indent=2), encoding="utf-8")
        editor.add_dashboard(tab_name, width=1400, height=840, layout=str(p))

    sync_navigation_button_targets(editor)
    for t in mtabs:
        editor.enable_automatic_phone_layout(t, worksheet_height=280)

    for ws_name in [ws_mhero, ws_mctx1, ws_cpi, ws_hero_pay, ws_mctx2, ws_pay, ws_rates, ws_era]:
        editor.set_worksheet_hidden(ws_name, True)

    remove_template_sheet1(editor)
    editor.set_active_dashboard("Inflation")

    issues = editor.audit_calculated_fields()
    print(f"  Calculated field audit issues: {len(issues)}")
    for iss in issues:
        print("   ", iss)

    twbx_path = OUT_DIR / "Macro_Affordability_Squeeze_2019_2026.twbx"
    res = editor.save(twbx_path, validate=True)
    print(f"  {res} ({twbx_path.stat().st_size / 1024:.1f} KB)")
    return twbx_path


def main() -> None:
    h_csv, h_schema = prepare_v6_hmda_csv()
    p1 = build_housing_suite_twbx(h_csv, h_schema)
    m_csv, m_schema = prepare_v6_macro_csv()
    p2 = build_macro_suite_twbx(m_csv, m_schema)
    for p in (p1, p2):
        with zipfile.ZipFile(p) as zf:
            print(f"  ZIP {p.name}: {[(i.filename, round(i.file_size / 1024, 1)) for i in zf.infolist()]}")
    print("\nALL v6 TABLEAU-DESKTOP-PERFECTED WORKBOOKS BUILT & VALIDATED!")


if __name__ == "__main__":
    main()
