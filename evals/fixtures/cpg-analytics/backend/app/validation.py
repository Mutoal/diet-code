"""Input validation."""


def is_valid_upc(code: str) -> bool:
    """UPC-A (12 digits) or EAN-13 (13 digits) with a valid GS1 check digit."""
    if not code.isdigit() or len(code) not in (12, 13):
        return False
    digits = [int(character) for character in code]
    body, check = digits[:-1], digits[-1]
    total = 0
    for position, digit in enumerate(reversed(body)):
        total += digit * (3 if position % 2 == 0 else 1)
    return (10 - total % 10) % 10 == check
