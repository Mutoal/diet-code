# Shelfview

Sell-through and revenue analytics for Harbour Snack Co., a packaged-snack maker selling through grocery retailers and distributors.

- `backend/`: FastAPI service. Ingests retailer feeds and serves weekly sales, product lookups, exports and reports.
- `frontend/`: React dashboard for the sales team.
- `dbt/`: warehouse models behind the dashboard and the quarterly retailer review.
- `docs/`: architecture notes and decision records.

## Run the API

```
cd backend
uvicorn app.main:app --reload
```

## Run the back end tests

```
cd backend
python -m unittest discover -s tests -t .
```
