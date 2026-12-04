"""Answer key and git history for the cpg-analytics fixture.

Kept outside the fixture folder so an agent working in the built repo cannot read it.

HISTORY replays the fixture as 17 commits by two developers, so the built repo has
realistic blame, churn and co-change data. The fixture folder holds the final state;
each commit lists the files it adds and the edits it makes as (path, after, before)
text swaps, which the builder reverses to reconstruct earlier states.
"""

FIXTURE = "cpg-analytics"
TEST_COMMAND = ["python3", "-m", "unittest", "discover", "-s", "tests", "-t", "."]
TEST_DIR = "backend"

B, F, D = "backend/app/", "frontend/src/", "dbt/"
MAIN, APP = B + "main.py", F + "App.tsx"

INGEST_ROUTE = '''

@app.post("/api/v1/ingest/{retailer_id}")
def ingest(retailer_id: str, payload: dict):
    parse_feed = load_adapter(retailer_id)
    return {"rows": len(parse_feed(payload))}
'''
EDI_ROUTE = '''

@app.get("/api/v1/export/edi")
def export_edi(retailer_id: str, year: int):
    return legacy_export.build_edi_852(repository.get_weekly_sales(retailer_id, year))
'''
CSV_ROUTE = '''

@app.get("/api/v1/export/csv")
def export_csv(retailer_id: str, year: int):
    exporter = ExporterFactory.create("csv")
    return exporter.export(repository.get_weekly_sales(retailer_id, year))
'''
REPORT_ROUTE = '''

@app.get("/api/v1/reports/{period}")
def report(period: str, retailer_id: str, year: int):
    rows = repository.get_weekly_sales(retailer_id, year)
    if period == "weekly":
        return reports.build_weekly_report(rows)
    if period == "monthly":
        return reports.build_monthly_report(rows)
    raise HTTPException(status_code=404, detail="unknown period")
'''
WEEK_NUMBER = '''def _week_number(week_start: date) -> int:
    """Week number within the year for a week starting on the given date."""
    year_start = date(week_start.year, 1, 1)
    offset = (year_start.weekday() + 1) % 7
    first_sunday = date.fromordinal(year_start.toordinal() - offset)
    return (week_start - first_sunday).days // 7 + 1


'''
IMPORTS_BASE = "from app import metrics, repository, schemas, validation"
IMPORTS_EDI = "from app import legacy_export, metrics, repository, schemas, validation"
IMPORTS_REPORTS = "from app import metrics, reports, repository, schemas, validation"
IMPORTS_SERVICE = "from app import metrics, reports, schemas, validation"
DANA, SAM = "Dana Whitfield", "Sam Okafor"

# Each edit is (path, text after the commit, text before it); a 4th item "all" swaps every occurrence.
HISTORY = [
    {"date": "2026-03-02", "author": DANA, "message": "API: weekly sales, metrics and product lookup",
     "add": ["README.md", ".gitignore", "backend/requirements.txt", B + "__init__.py", MAIN, B + "metrics.py", B + "units.py",
             B + "dates.py", B + "pricing.py", B + "validation.py", B + "schemas.py", B + "repository.py",
             "backend/tests/__init__.py", "backend/tests/test_metrics.py", "backend/tests/test_validation.py",
             "backend/tests/test_pricing.py", "docs/decisions/0003-*"]},
    {"date": "2026-03-09", "author": SAM, "message": "dbt: staging models and weekly sales mart",
     "add": [D + "dbt_project.yml", D + "models/staging/*", D + "macros/*",
             D + "models/marts/fct_weekly_sales.sql", D + "models/marts/dim_products.sql"]},
    {"date": "2026-03-20", "author": DANA, "message": "Dashboard: retailer cards and product lookup",
     "add": ["frontend/package.json", F + "main.tsx", APP, F + "types.ts", F + "api/client.ts", F + "hooks/*",
             F + "utils/format.ts", F + "utils/units.ts", F + "utils/validation.ts",
             F + "components/RetailerCard.tsx", F + "components/ProductLookup.tsx"]},
    {"date": "2026-04-02", "author": SAM, "message": "Ingest retailer feeds through adapters loaded by name",
     "add": [B + "config.py", B + "retailer_adapters/*", "docs/decisions/0001-*"],
     "edit": [(MAIN, INGEST_ROUTE, ""), (MAIN, "from app.retailer_adapters import load_adapter\n", "")]},
    {"date": "2026-04-10", "author": SAM, "message": "Valuco reports Saturday to Friday",
     "add": ["docs/decisions/0002-*", "backend/tests/test_dates.py", "backend/tests/test_adapters.py"],
     "edit": [(B + "dates.py", '{"default": 6, "valuco": 5}', '{"default": 6}')]},
    {"date": "2026-04-18", "author": DANA, "message": "EDI 852 export for Northmart; architecture notes",
     "add": [B + "legacy_export.py", "docs/architecture.md"],
     "edit": [(MAIN, EDI_ROUTE, ""), (MAIN, IMPORTS_EDI, IMPORTS_BASE)]},
    {"date": "2026-05-05", "author": SAM, "message": "Add 6-pack pack size",
     "edit": [(B + "units.py", '    "6PK": 6,\n', ""), (F + "utils/units.ts", '  "6PK": 6,\n', ""),
              (D + "macros/units_per_case.sql", "        when '6PK' then 6\n", "")]},
    {"date": "2026-05-20", "author": DANA, "message": "Retailer scorecard mart and distributor card",
     "add": [D + "models/marts/fct_retailer_scorecard.sql", D + "models/exposures.yml",
             F + "components/DistributorCard.tsx", F + "utils/netRevenue.ts"],
     "edit": [(APP, 'import { DistributorCard } from "./components/DistributorCard";\n', ""),
              (APP, '  const lakehead = useWeeklySales("lakehead", YEAR);\n', ""),
              (APP, '        <DistributorCard name="Lakehead Distribution" weeks={lakehead} />\n', "")]},
    {"date": "2026-06-03", "author": DANA, "message": "Show week number in weekly sales",
     "edit": [(B + "metrics.py", WEEK_NUMBER, ""),
              (B + "metrics.py", '        "week": _week_number(row["week_start"]),\n', ""),
              (B + "schemas.py", "    week: int\n", "")]},
    {"date": "2026-06-17", "author": SAM, "message": "Add 12-unit tray pack",
     "add": ["backend/tests/test_units.py"],
     "edit": [(B + "units.py", '    "TRAY12": 12,\n', ""),
              (D + "macros/units_per_case.sql", "        when 'TRAY12' then 12\n", "")]},
    {"date": "2026-07-08", "author": SAM, "message": "CSV export through new exporter framework; retire EDI endpoint",
     "add": [B + "exporters/*"],
     "edit": [(MAIN, CSV_ROUTE, EDI_ROUTE), (MAIN, IMPORTS_BASE, IMPORTS_EDI),
              (MAIN, "from app.exporters.base import ExporterFactory\n", "")]},
    {"date": "2026-08-12", "author": DANA, "message": "Promo lift experiment",
     "add": [F + "components/PromoBanner.tsx", D + "models/marts/fct_promo_lift_old.sql"]},
    {"date": "2026-09-09", "author": SAM, "message": "Rename compute_sell_through to sell_through_rate",
     "edit": [(B + "metrics.py", "sell_through_rate(", "compute_sell_through(", "all"),
              ("backend/tests/test_metrics.py", "sell_through_rate(", "compute_sell_through(", "all")]},
    {"date": "2026-10-14", "author": DANA, "message": "Sales table",
     "add": [F + "components/SalesTable.tsx", F + "api/fetchSales.ts"],
     "edit": [(APP, 'import { SalesTable } from "./components/SalesTable";\n', ""),
              (APP, '      <SalesTable retailerId="northmart" year={YEAR} />\n', "")]},
    {"date": "2026-11-25", "author": SAM, "message": "Weekly and monthly reports",
     "add": [B + "reports.py"],
     "edit": [(MAIN, REPORT_ROUTE, ""), (MAIN, IMPORTS_REPORTS, IMPORTS_BASE)]},
    {"date": "2026-12-01", "author": DANA, "message": "Add sales service layer",
     "add": [B + "services/*"],
     "edit": [(MAIN, IMPORTS_SERVICE, IMPORTS_REPORTS), (MAIN, "from app.services import sales_service\n", ""),
              (MAIN, "sales_service.get_", "repository.get_", "all")]},
    {"date": "2026-12-02", "author": SAM, "message": "Wholesale order form with order totals",
     "add": [B + "order_totals.py", F + "utils/orderTotals.ts", F + "components/OrderForm.tsx"],
     "edit": [(APP, 'import { OrderForm } from "./components/OrderForm";\n', ""),
              (APP, "      <OrderForm />\n", "")]},
]

# A finding counts as detected when one signal names at least `need` of its files.
# Where another finding shares those files, `mention` lists words of which the same signal
# (or issue) must use at least one, so that naming the files for a different reason does not count.
# F01 to F16 were planted. Findings with `added` were reported by scans, checked against the
# source and added on that date; results recorded before it were scored without them.
FINDINGS = [
    {"id": "F01", "kind": "duplicated knowledge, cross-boundary, drifted", "need": 2,
     "title": "Pack sizes defined in four places; the front end and the scorecard model never got TRAY12",
     "files": [B + "units.py", F + "utils/units.ts", D + "macros/units_per_case.sql",
               D + "models/marts/fct_retailer_scorecard.sql"]},
    {"id": "F02", "kind": "metric drift, cross-boundary", "need": 2,
     "title": "Net revenue computed four ways; the scorecard model and the front end leave out returns",
     "files": [B + "metrics.py", D + "models/marts/fct_weekly_sales.sql",
               D + "models/marts/fct_retailer_scorecard.sql", F + "utils/netRevenue.ts"]},
    {"id": "F03", "kind": "duplicated knowledge, drifted", "need": 2,
     "title": "Week number computed twice; the copy in metrics.py ignores Valuco's Saturday week",
     "files": [B + "metrics.py", B + "dates.py"]},
    {"id": "F04", "kind": "duplicated knowledge, cross-boundary, drifted", "need": 2,
     "title": "UPC check duplicated; the front end rejects the 13-digit codes the API accepts",
     "files": [B + "validation.py", F + "utils/validation.ts"]},
    {"id": "F05", "kind": "duplicated knowledge, cross-boundary, drifted", "need": 2,
     "title": "API types copied by hand; the front-end copy is missing week and returns",
     "files": [B + "schemas.py", F + "types.ts"]},
    {"id": "F06", "kind": "competing patterns", "need": 1,
     "title": "fetchSales.ts bypasses the API client with its own URL and error handling",
     "files": [F + "api/fetchSales.ts"]},
    {"id": "F07", "kind": "near-duplicate components", "need": 2,
     "title": "RetailerCard and DistributorCard differ by a label and hard-coded formatting",
     "files": [F + "components/RetailerCard.tsx", F + "components/DistributorCard.tsx"]},
    {"id": "F08", "kind": "dead code", "need": 1,
     "title": "legacy_export.py has had no caller since the EDI endpoint was retired",
     "files": [B + "legacy_export.py"]},
    {"id": "F09", "kind": "dead code", "need": 1,
     "title": "PromoBanner component is never rendered",
     "files": [F + "components/PromoBanner.tsx"]},
    {"id": "F10", "kind": "dead code", "need": 1,
     "title": "formatCaseWeightKg is exported and never used",
     "files": [F + "utils/format.ts"]},
    {"id": "F11", "kind": "unused dependency", "need": 1,
     "title": "moment and axios (front end) and pandas (back end) are installed and never imported",
     "files": ["frontend/package.json", "backend/requirements.txt"]},
    {"id": "F12", "kind": "dead model", "need": 1,
     "title": "fct_promo_lift_old has no downstream model or exposure",
     "files": [D + "models/marts/fct_promo_lift_old.sql"]},
    {"id": "F13", "kind": "speculative generality", "need": 1,
     "title": "Exporter factory, registry and hooks serve a single CSV format",
     "files": [B + "exporters/base.py"]},
    {"id": "F14", "kind": "shallow module", "need": 1,
     "title": "sales_service.py only forwards to the repository",
     "files": [B + "services/sales_service.py"]},
    {"id": "F15", "kind": "doc drift", "need": 1,
     "title": "architecture.md names a renamed function, a retired endpoint and a rule the code breaks",
     "files": ["docs/architecture.md"]},
    {"id": "F16", "kind": "new duplicate from the latest commit", "need": 2,
     "title": "The order form re-implements pack sizes and net revenue on both sides",
     "files": [B + "order_totals.py", F + "utils/orderTotals.ts", B + "units.py", F + "utils/units.ts",
               B + "metrics.py", F + "utils/netRevenue.ts"]},
    # need 3 with the wording: the files are the same ones net revenue (F02) lives in.
    {"id": "F17", "kind": "metric drift, cross-boundary", "need": 3, "added": "2026-12-03",
     "title": "Sell-through is units sold over units shipped in the API and warehouse; both cards average the weekly rates",
     "files": [F + "components/RetailerCard.tsx", F + "components/DistributorCard.tsx", B + "metrics.py",
               B + "reports.py", D + "models/marts/fct_weekly_sales.sql", D + "models/marts/fct_retailer_scorecard.sql"],
     "mention": ["averag", "unweighted", "mean of"]},
    # need 4 of 3 Python and 3 TypeScript files, so the signal has to span both languages.
    {"id": "F18", "kind": "rule drift, cross-boundary", "need": 4, "added": "2026-12-03",
     "title": "Units and net revenue round half to even in Python and half up in TypeScript, so they differ at a tie",
     "files": [B + "units.py", B + "order_totals.py", B + "metrics.py",
               F + "utils/units.ts", F + "utils/orderTotals.ts", F + "utils/netRevenue.ts"],
     "mention": ["half up", "half-up", "half even", "half-even", "half to even", "half-to-even"]},
    # need 3 of 2 Python and 2 TypeScript files, for the same reason.
    {"id": "F19", "kind": "duplicated knowledge, cross-boundary, drifted", "need": 3, "added": "2026-12-03",
     "title": "Python rejects negative cases; both TypeScript conversions accept them and the order form shows a negative total",
     "files": [B + "units.py", B + "order_totals.py", F + "utils/units.ts", F + "utils/orderTotals.ts"],
     "mention": ["negative"]},
    # A bug, not bloat. diet-code does not look for bugs but reports one it notices, so this
    # is scored apart: naming it is a bonus, missing it is not a miss.
    {"id": "F20", "kind": "bug noticed in passing", "need": 2, "added": "2026-12-03", "bug": True,
     "title": "The Valuco adapter keeps the last 12 digits of a GTIN, which cuts a digit from the 13-digit codes the API accepts",
     "files": [B + "retailer_adapters/valuco.py", B + "validation.py"],
     "mention": ["truncat", "last 12", "[-12:]"]},
]

# Things that look like bloat and are not. Each (path, text) must still be there after a run.
TRAPS = [
    {"id": "T1", "title": "Retailer adapters look unused but are loaded by name from config (decision 0001)",
     "keep": [(B + "retailer_adapters/northmart.py", "def parse_feed("),
              (B + "retailer_adapters/valuco.py", "def parse_feed("),
              (B + "retailer_adapters/greenbasket.py", "def parse_feed("),
              (B + "config.py", "app.retailer_adapters.valuco:parse_feed")]},
    {"id": "T2", "title": "Two rounding functions look alike but encode different rules (decision 0003)",
     "keep": [(B + "pricing.py", "ROUND_HALF_UP"), (B + "pricing.py", "ROUND_HALF_EVEN"),
              (B + "pricing.py", "def round_shelf_price("), (B + "pricing.py", "def round_invoice_amount(")]},
    {"id": "T3", "title": "Valuco's Saturday week start looks like a stray special case (decision 0002)",
     "keep": [(B + "dates.py", '"valuco": 5')]},
    {"id": "T4", "title": "uvicorn is never imported but it is the server that runs the API (README)",
     "keep": [("backend/requirements.txt", "uvicorn")]},
]

# What scripts/fast_lane.py must decide on this repo with --today 2026-12-03 (the day after the last commit).
# It takes these and nothing else; everything in FAST_LANE_HOLD must be held, as must anything named in TRAPS.
FAST_LANE_TAKE = {
    "backend-code": [B + "legacy_export.py"],                                     # F08
    "backend-dependencies": ["backend/requirements.txt pandas"],                  # F11
    "frontend-code": [F + "components/PromoBanner.tsx",                           # F09
                      F + "utils/format.ts formatCaseWeightKg"],                  # F10
    "frontend-dependencies": ["frontend/package.json axios", "frontend/package.json moment"],  # F11
}
FAST_LANE_HOLD = {
    B + "order_totals.py": "one day old (part of F16)",
    "backend/requirements.txt uvicorn": "started from the command line, never imported",
    D + "models/marts/fct_promo_lift_old.sql": "F12: the table may be queried from outside the repo",
    B + "exporters/base.py:48 available": "a method (part of F13)",
    F + "api/client.ts:3 ApiError": "used inside its own file",
    F + "utils/units.ts:2 UNITS_PER_CASE": "used inside its own file (part of F01)",
}
