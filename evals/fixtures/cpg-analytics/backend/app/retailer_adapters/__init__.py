"""Retailer feed adapters, loaded by name from config. See docs/decisions/0001."""
from importlib import import_module

from app.config import RETAILER_ADAPTERS


def load_adapter(retailer_id: str):
    """Return the parse function configured for a retailer."""
    target = RETAILER_ADAPTERS.get(retailer_id)
    if target is None:
        raise KeyError(f"no adapter configured for {retailer_id}")
    module_name, function_name = target.split(":")
    return getattr(import_module(module_name), function_name)
