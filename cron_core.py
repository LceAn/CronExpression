from __future__ import annotations

from bisect import bisect_left, bisect_right
from calendar import monthrange
from datetime import datetime


FIELD_RANGES = ((0, 59), (0, 59), (0, 23), (1, 31), (1, 12), (0, 7))


PRESETS = {
    "minute": ("0", "*", "*", "*", "*", "*"),
    "hourly": ("0", "0", "*", "*", "*", "*"),
    "daily": ("0", "0", "9", "*", "*", "*"),
    "weekdays": ("0", "0", "9", "*", "*", "1-5"),
}


def _number(token: str, low: int, high: int) -> int:
    if not token.isascii() or not token.isdigit() or not low <= int(token) <= high:
        raise ValueError(f"{token!r} must be a number between {low} and {high}")
    return int(token)


def _expand(field: str, low: int, high: int) -> list[int]:
    values: set[int] = set()
    for part in field.split(","):
        span, slash, increment = part.partition("/")
        step = _number(increment, 1, high - low + 1) if slash else 1
        if span == "*":
            start, end = low, high
        elif "-" in span:
            left, right = span.split("-", 1)
            start, end = _number(left, low, high), _number(right, low, high)
            if end <= start:
                raise ValueError("range endpoints must be in ascending order")
        elif slash:
            raise ValueError("steps require * or a range")
        else:
            start = end = _number(span, low, high)
        values.update(range(start, end + 1, step))
    return sorted(values)


def _parse(fields: list[str] | tuple[str, ...], standard: bool) -> tuple[list[str], list[list[int]]]:
    if len(fields) != (5 if standard else 6):
        raise ValueError("five fields required" if standard else "six fields required")
    tokens = [str(f).strip() for f in fields]
    values = []
    for i, (token, (low, high)) in enumerate(zip(tokens, FIELD_RANGES[int(standard):], strict=True)):
        try:
            values.append(_expand(token, low, high))
        except ValueError as error:
            raise ValueError(f"field {i + 1}: {error}") from error
    if standard:
        values.insert(0, [0])
    return tokens, values


def build_cron(fields: list[str] | tuple[str, ...], *, standard: bool = False) -> str:
    """Validate and join fields, with seconds first unless standard=True."""
    return " ".join(_parse(fields, standard)[0])


def next_runs(expression: str, after: datetime, count: int = 3) -> list[datetime]:
    """Return local wall-clock matches strictly after a naive reference time.

    Jump to selected months and days. Inside a matching day, skip past elapsed
    hours, minutes and seconds without enumerating individual ticks.
    """
    if after.tzinfo is not None:
        raise ValueError("use a local time without a UTC offset")
    if not 1 <= count <= 100:
        raise ValueError("count must be between 1 and 100")
    fields = expression.split()
    tokens, (seconds, minutes, hours, days, months, weekdays) = _parse(fields, len(fields) == 5)
    # Classic crontab combines the two day restrictions with OR. A wildcard
    # (including a stepped wildcard) makes the other day field a filter.
    either = not (tokens[-3].startswith("*") or tokens[-1].startswith("*"))
    allowed = {d % 7 for d in weekdays}
    result: list[datetime] = []
    for year in range(after.year, 10000):
        # Eight years cover the longest leap-day gap, including 2096–2104.
        if year > (result[-1] if result else after).year + 8:
            break
        for month in months:
            if (year, month) < (after.year, after.month):
                continue
            for day in range(1, monthrange(year, month)[1] + 1):
                date = datetime(year, month, day)
                if date.date() < after.date():
                    continue
                weekday = date.isoweekday() % 7 in allowed
                match = (day in days or weekday) if either else (day in days and weekday)
                if match:
                    for when in _times(date, after, hours, minutes, seconds):
                        result.append(when)
                        if len(result) == count:
                            return result
    raise ValueError("no matching calendar date in the supported range")


def _times(date: datetime, after: datetime, hours: list[int], minutes: list[int], seconds: list[int]):
    same_day = date.date() == after.date()
    for hour in hours[bisect_left(hours, after.hour if same_day else 0):]:
        same_hour = same_day and hour == after.hour
        for minute in minutes[bisect_left(minutes, after.minute if same_hour else 0):]:
            same_minute = same_hour and after.minute == minute
            offset = bisect_right(seconds, after.second) if same_minute else 0
            for second in seconds[offset:]:
                yield date.replace(hour=hour, minute=minute, second=second)


def main() -> None:
    import argparse

    parser = argparse.ArgumentParser(description="Build and preview a five- or six-field cron expression.")
    parser.add_argument("--preset", choices=PRESETS)
    parser.add_argument("fields", nargs="*", help="second minute hour day month weekday")
    parser.add_argument("--standard", action="store_true", help="omit seconds (five fields)")
    parser.add_argument("--next", type=int, metavar="N", help="show the next 1–100 runs")
    parser.add_argument("--after", type=datetime.fromisoformat, help="local reference time in ISO format")
    args = parser.parse_args()
    if args.preset and args.fields:
        parser.error("supply either a preset or six fields")
    if args.after and args.next is None:
        parser.error("--after requires --next")
    try:
        fields = PRESETS[args.preset][int(args.standard):] if args.preset else args.fields
        expression = build_cron(fields, standard=args.standard)
        runs = [] if args.next is None else next_runs(expression, args.after or datetime.now(), args.next)
        print(expression)
        for run in runs:
            print(run.isoformat(" "))
    except ValueError as error:
        parser.error(str(error))


if __name__ == "__main__":
    main()
