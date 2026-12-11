"""Integrity tests for the Senior BI Tableau workbooks (.twbx) and Excel Data Pack."""

import unittest
import xml.etree.ElementTree as ET
import zipfile
from pathlib import Path

import openpyxl

REPO_ROOT = Path(__file__).resolve().parents[1]
TABLEAU_DIR = REPO_ROOT / "B. ML & Analytics" / "tableau"
EXCEL_PACK = TABLEAU_DIR / "CreditRisk_Tableau_DataPack.xlsx"
HMDA_TWBX = TABLEAU_DIR / "CreditRisk_Housing_Affordability_Dashboard.twbx"
MACRO_TWBX = TABLEAU_DIR / "Macro_Affordability_Squeeze_2019_2026.twbx"


class TestExcelDataPack(unittest.TestCase):
    def test_excel_pack_has_expected_sheets_and_verified_counties(self):
        self.assertTrue(EXCEL_PACK.exists(), f"Missing {EXCEL_PACK}")
        wb = openpyxl.load_workbook(EXCEL_PACK, read_only=True, data_only=True)
        try:
            sheets = wb.sheetnames
            self.assertEqual(len(sheets), 7, f"Expected 7 sheets, got {sheets}")
            self.assertIn("01_Macro_Timeline", sheets)
            self.assertIn("02_County_Access", sheets)

            ws_county = wb["02_County_Access"]
            rows = list(ws_county.iter_rows(values_only=True))
            header = rows[0]
            data_rows = rows[1:]
            self.assertEqual(len(data_rows), 379, "Expected 379 verified CA/FL/TX counties")

            state_idx = header.index("State_Code")
            fips_idx = header.index("County_FIPS")
            valid_prefix = {"CA": "06", "FL": "12", "TX": "48"}
            for row in data_rows:
                state = str(row[state_idx])
                fips = str(row[fips_idx]).zfill(5)
                self.assertIn(state, valid_prefix)
                self.assertEqual(fips[:2], valid_prefix[state], f"FIPS mismatch for {state}: {fips}")

            ws_macro = wb["01_Macro_Timeline"]
            macro_rows = list(ws_macro.iter_rows(values_only=True))[1:]
            self.assertEqual(len(macro_rows), 92, "Expected 92 monthly FRED rows (Jan 2019 - Aug 2026)")
        finally:
            wb.close()


class TestTableauWorkbooks(unittest.TestCase):
    def _inspect_twbx(self, path: Path, expected_dashboards: list[str]):
        self.assertTrue(path.exists(), f"Missing {path}")
        self.assertTrue(zipfile.is_zipfile(path), f"{path.name} is not a valid .twbx zip archive")

        with zipfile.ZipFile(path, "r") as zf:
            names = zf.namelist()
            twb_files = [n for n in names if n.endswith(".twb")]
            csv_files = [n for n in names if n.endswith(".csv")]
            self.assertEqual(len(twb_files), 1, f"Expected 1 .twb XML inside {path.name}")
            self.assertGreaterEqual(len(csv_files), 1, f"Expected embedded CSV data inside {path.name}")

            root = ET.fromstring(zf.read(twb_files[0]))
            dashboards = [d.attrib["name"] for d in root.findall("./dashboards/dashboard")]
            self.assertEqual(dashboards, expected_dashboards)

            # Verify automatic/mobile phone layouts exist for every dashboard
            phone_layouts = root.findall("./dashboards/dashboard/devicelayouts/devicelayout[@name='Phone']")
            self.assertEqual(
                len(phone_layouts),
                len(expected_dashboards),
                f"Expected phone layouts on all {len(expected_dashboards)} dashboards in {path.name}",
            )

    def test_hmda_dashboard_twbx_integrity(self):
        self._inspect_twbx(
            HMDA_TWBX,
            ["Overview", "Income", "Prices", "Equity", "Data Table", "Notes"],
        )

    def test_macro_dashboard_twbx_integrity(self):
        self._inspect_twbx(
            MACRO_TWBX,
            ["Inflation", "Payments", "Notes"],
        )


if __name__ == "__main__":
    unittest.main()
