"""EDI 852 (product activity data) export for Northmart's supplier portal."""

SEGMENT_END = "~"


def _segment(*elements) -> str:
    return "*".join(str(element) for element in elements) + SEGMENT_END


def build_edi_852(rows: list[dict], sender_id: str = "HARBOURSNACK") -> str:
    """Build one 852 document: a header, one activity loop per week, a trailer."""
    segments = [_segment("ST", "852", "0001")]
    if rows:
        segments.append(_segment("XQ", "H", rows[0]["week_start"].strftime("%Y%m%d")))
    segments.append(_segment("N1", "SU", sender_id))
    for index, row in enumerate(rows, start=1):
        segments.append(_segment("LIN", index, "UP", row.get("upc", "")))
        segments.append(_segment("ZA", "QS", row["units_sold"], "EA"))
        segments.append(_segment("ZA", "QR", row["units_shipped"], "EA"))
    segments.append(_segment("CTT", len(rows)))
    segments.append(_segment("SE", len(segments) + 1, "0001"))
    return "\n".join(segments)
