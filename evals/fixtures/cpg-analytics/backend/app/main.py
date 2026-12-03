"""Shelfview API: weekly sell-through and revenue by retailer."""
from fastapi import FastAPI, HTTPException

from app import metrics, reports, schemas, validation
from app.exporters.base import ExporterFactory
from app.retailer_adapters import load_adapter
from app.services import sales_service

app = FastAPI(title="Shelfview API")


@app.get("/api/v1/sales/weekly", response_model=list[schemas.WeeklySalesOut])
def weekly_sales(retailer_id: str, year: int):
    rows = sales_service.get_weekly_sales(retailer_id, year)
    return [metrics.summarise_week(row) for row in rows]


@app.get("/api/v1/products/{upc}", response_model=schemas.ProductOut)
def product(upc: str):
    if not validation.is_valid_upc(upc):
        raise HTTPException(status_code=422, detail="invalid UPC")
    found = sales_service.get_product(upc)
    if found is None:
        raise HTTPException(status_code=404, detail="unknown product")
    return found


@app.post("/api/v1/ingest/{retailer_id}")
def ingest(retailer_id: str, payload: dict):
    parse_feed = load_adapter(retailer_id)
    return {"rows": len(parse_feed(payload))}


@app.get("/api/v1/export/csv")
def export_csv(retailer_id: str, year: int):
    exporter = ExporterFactory.create("csv")
    return exporter.export(sales_service.get_weekly_sales(retailer_id, year))


@app.get("/api/v1/reports/{period}")
def report(period: str, retailer_id: str, year: int):
    rows = sales_service.get_weekly_sales(retailer_id, year)
    if period == "weekly":
        return reports.build_weekly_report(rows)
    if period == "monthly":
        return reports.build_monthly_report(rows)
    raise HTTPException(status_code=404, detail="unknown period")
