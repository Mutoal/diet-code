# 1. Retailer adapters are loaded by name

Date: 2026-04-02

## Context

Each retailer sends a different feed format and changes it on its own schedule. We add two or three retailers a year.

## Decision

Each retailer gets one module in `app/retailer_adapters/` with a `parse_feed` function. `app/config.py` maps the retailer id to that function by name, and `load_adapter` imports it at ingest time.

## Consequences

Nothing imports the adapter modules directly, so tools that look for unused code report them as unused. They are not. Removing one breaks ingest for that retailer. `tests/test_adapters.py` loads each adapter the way production does.
