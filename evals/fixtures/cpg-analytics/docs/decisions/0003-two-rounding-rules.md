# 3. Shelf prices and invoice amounts round differently

Date: 2026-03-02

## Context

`round_shelf_price` and `round_invoice_amount` in `app/pricing.py` look nearly the same.

## Decision

They stay separate. Shelf prices follow the sales team's rule: round half up, then end in 9. Invoice amounts follow finance's rule: round half even to the cent, to match the accounting system. The two rules are owned by different teams and have changed separately before.

## Consequences

Do not merge them or share a rounding mode between them.
