"""CSV export of weekly sales."""
import csv
import io

from app.exporters.base import AbstractExporter, ExporterFactory
from app.pricing import round_invoice_amount

COLUMNS = ["retailer_id", "week_start", "units_shipped", "units_sold", "gross", "trade_spend", "returns"]


@ExporterFactory.register("csv")
class CsvExporter(AbstractExporter):
    content_type = "text/csv"
    file_extension = "csv"

    def render(self, rows: list[dict]) -> str:
        buffer = io.StringIO()
        writer = csv.DictWriter(buffer, fieldnames=COLUMNS, extrasaction="ignore")
        writer.writeheader()
        for row in rows:
            writer.writerow({**row, "gross": round_invoice_amount(row["gross"])})
        return buffer.getvalue()
