"""Runtime configuration."""

# Retailer feed parsers, loaded by name at ingest time. Adding a retailer is a
# config change plus one module; nothing else imports these modules directly.
RETAILER_ADAPTERS = {
    "northmart": "app.retailer_adapters.northmart:parse_feed",
    "valuco": "app.retailer_adapters.valuco:parse_feed",
    "greenbasket": "app.retailer_adapters.greenbasket:parse_feed",
}
