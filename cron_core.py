from __future__ import annotations


FIELD_RANGES = ((0, 59), (0, 59), (0, 23), (1, 31), (1, 12), (0, 7))


PRESETS = {
    "minute": ("0", "*", "*", "*", "*", "*"),
    "hourly": ("0", "0", "*", "*", "*", "*"),
    "daily": ("0", "0", "9", "*", "*", "*"),
    "weekdays": ("0", "0", "9", "*", "*", "1-5"),
}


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
        if (minimum, maximum) == (0, 7) and "-" in value:
            start, _, end = value.partition("-")
            if (len(start) == len(end) == 1 and "0" <= start < end <= "7"):
                normalized.append(value)
                continue
        if not value.isascii() or not value.isdigit() or not minimum <= int(value) <= maximum:
            raise ValueError(f"cron value {value!r} must be between {minimum} and {maximum}")
        normalized.append(value)
    return " ".join(normalized)


def main() -> None:
    import argparse

    parser = argparse.ArgumentParser(description="Build a six-field cron expression.")
    parser.add_argument("--preset", choices=PRESETS)
    parser.add_argument("fields", nargs="*", help="second minute hour day month weekday")
    args = parser.parse_args()
    if args.preset and args.fields:
        parser.error("supply either a preset or six fields")
    try:
        print(build_cron(PRESETS[args.preset] if args.preset else args.fields))
    except ValueError as error:
        parser.error(str(error))


if __name__ == "__main__":
    main()
