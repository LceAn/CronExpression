from __future__ import annotations


FIELD_RANGES = ((0, 59), (0, 59), (0, 23), (1, 31), (1, 12), (0, 7))


def build_cron(fields: list[str] | tuple[str, ...]) -> str:
    """Build and validate a six-field cron expression."""
    if len(fields) != len(FIELD_RANGES):
        raise ValueError("six cron fields are required")

    normalized: list[str] = []
    for field, (minimum, maximum) in zip(fields, FIELD_RANGES, strict=True):
        value = str(field).strip()
        if value == "*":
            normalized.append(value)
            continue
        if not value.isdigit() or not minimum <= int(value) <= maximum:
            raise ValueError(f"cron value {value!r} must be between {minimum} and {maximum}")
        normalized.append(value)
    return " ".join(normalized)
