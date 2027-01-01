from __future__ import annotations

from bisect import bisect_left, bisect_right
from calendar import monthrange
from dataclasses import dataclass
from datetime import datetime, timedelta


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


@dataclass(frozen=True)
class _Schedule:
    tokens: list[str]
    seconds: list[int]
    minutes: list[int]
    hours: list[int]
    days: set[int]
    months: list[int]
    weekdays: set[int]
    either: bool

    def matches(self, day: datetime) -> bool:
        weekday = day.isoweekday() % 7 in self.weekdays
        calendar = day.day in self.days
        return day.month in self.months and ((calendar or weekday) if self.either else (calendar and weekday))

    def ticks(self) -> set[int]:
        return {h * 3600 + m * 60 + s for h in self.hours for m in self.minutes for s in self.seconds}


def _schedule(expression: str) -> _Schedule:
    if not isinstance(expression, str) or not 1 <= len(expression) <= 1024:
        raise ValueError("use a cron expression with 1 to 1024 characters")
    fields = expression.split()
    tokens, (seconds, minutes, hours, days, months, weekdays) = _parse(fields, len(fields) == 5)
    # A leading wildcard (including a stepped wildcard) makes both day fields filters.
    either = not (tokens[-3].startswith("*") or tokens[-1].startswith("*"))
    # A leap year admits every possible month/day combination.
    if not either and not any(days[0] <= monthrange(2000, m)[1] for m in months):
        raise ValueError("no matching calendar date in the supported range")
    return _Schedule(tokens, seconds, minutes, hours, set(days), months, {w % 7 for w in weekdays}, either)


def _local(value: datetime) -> None:
    if not isinstance(value, datetime) or value.tzinfo is not None:
        raise ValueError("use a local time without a UTC offset")


def _next(schedule: _Schedule, after: datetime, count: int) -> list[datetime]:
    _local(after)
    if type(count) is not int or not 1 <= count <= 100:
        raise ValueError("count must be between 1 and 100")
    result: list[datetime] = []
    # The Gregorian calendar repeats after 400 years. A leap day with a
    # weekday restriction can skip decades, including across century years.
    for year in range(after.year, 10000):
        if year > (result[-1] if result else after).year + 400:
            break
        for month in schedule.months:
            if (year, month) < (after.year, after.month):
                continue
            for day in range(1, monthrange(year, month)[1] + 1):
                date = datetime(year, month, day)
                if date.date() < after.date() or not schedule.matches(date):
                    continue
                for when in _times(date, after, schedule.hours, schedule.minutes, schedule.seconds):
                    result.append(when)
                    if len(result) == count:
                        return result
    raise ValueError("no matching calendar date in the supported range")


def next_runs(expression: str, after: datetime, count: int = 3) -> list[datetime]:
    """Return local wall-clock matches strictly after a naive reference time."""
    return _next(_schedule(expression), after, count)


def preview(expression: str, after: datetime, count: int = 3) -> dict:
    """Include the rule used for interpreting day of month and day of week."""
    schedule = _schedule(expression)
    runs = _next(schedule, after, count)
    return {"expression": " ".join(schedule.tokens), "fields": len(schedule.tokens),
            "dayRule": "either" if schedule.either else "both",
            "after": after.isoformat(), "runs": [t.isoformat() for t in runs]}


def _tick(time: datetime) -> int:
    return time.hour * 3600 + time.minute * 60 + time.second


def compare_runs(original: str, proposed: str, after: datetime, until: datetime,
                 samples: int = 3) -> dict:
    """Exact counts and first examples over (after, until] in local wall time.

    Only one day's tick sets are expanded. A dense year takes at most 367
    calendar iterations, even when each schedule fires once every second.
    """
    _local(after)
    _local(until)
    if not timedelta(0) < until - after <= timedelta(days=366):
        raise ValueError("the window must be positive and at most 366 days")
    if type(samples) is not int or not 1 <= samples <= 20:
        raise ValueError("samples must be between 1 and 20")
    old, new = _schedule(original), _schedule(proposed)
    a, b = old.ticks(), new.ticks()
    groups = ("shared", "removed", "added")
    by_day = {
        (True, True): (sorted(a & b), sorted(a - b), sorted(b - a)),
        (True, False): ([], sorted(a), []),
        (False, True): ([], [], sorted(b)),
        (False, False): ([], [], []),
    }
    results = {k: {"count": 0, "samples": []} for k in groups}
    for ordinal in range(after.toordinal(), until.toordinal() + 1):
        day = datetime.fromordinal(ordinal)
        lower = _tick(after) if ordinal == after.toordinal() else -1
        upper = _tick(until) if ordinal == until.toordinal() else 86399
        ticks = by_day[old.matches(day), new.matches(day)]
        for name, seconds in zip(groups, ticks, strict=True):
            start, stop = bisect_right(seconds, lower), bisect_right(seconds, upper)
            row = results[name]
            row["count"] += stop - start
            remaining = samples - len(row["samples"])
            row["samples"].extend((day + timedelta(seconds=s)).isoformat()
                                  for s in seconds[start:min(start + remaining, stop)])
    return {"original": " ".join(old.tokens), "proposed": " ".join(new.tokens),
            "startExclusive": after.isoformat(), "endInclusive": until.isoformat(),
            "before": results["shared"]["count"] + results["removed"]["count"],
            "afterChange": results["shared"]["count"] + results["added"]["count"], **results}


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
    import json

    parser = argparse.ArgumentParser(description="Build and preview a five- or six-field cron expression.")
    parser.add_argument("--preset", choices=PRESETS)
    parser.add_argument("fields", nargs="*", help="second minute hour day month weekday")
    parser.add_argument("--standard", action="store_true", help="omit seconds (five fields)")
    parser.add_argument("--next", type=int, metavar="N", help="show the next 1–100 runs")
    parser.add_argument("--after", type=datetime.fromisoformat, help="local reference time in ISO format")
    parser.add_argument("--expression", help="one quoted expression, automatically detect five or six fields")
    parser.add_argument("--compare", help="compare with another quoted expression")
    parser.add_argument("--until", type=datetime.fromisoformat, help="inclusive local end for --compare")
    parser.add_argument("--samples", type=int, help="show up to 1–20 examples per group (default: 3)")
    parser.add_argument("--json", action="store_true", help="return a machine-readable result")
    args = parser.parse_args()
    if sum((bool(args.fields), args.preset is not None, args.expression is not None)) != 1:
        parser.error("choose a preset, individual fields or --expression")
    if args.expression is not None and args.standard:
        parser.error("--expression detects its own field count; omit --standard")
    if args.compare is not None:
        if args.after is None or args.until is None or args.next is not None:
            parser.error("--compare needs --after and --until and cannot be combined with --next")
    elif args.until is not None or args.samples is not None:
        parser.error("--until and --samples require --compare")
    elif args.after is not None and args.next is None:
        parser.error("--after requires --next or --compare")
    try:
        if args.expression is not None:
            expression = " ".join(_schedule(args.expression).tokens)
        else:
            fields = PRESETS[args.preset][int(args.standard):] if args.preset else args.fields
            expression = build_cron(fields, standard=args.standard)
        if args.compare is not None:
            result = compare_runs(expression, args.compare, args.after, args.until,
                                  args.samples if args.samples is not None else 3)
        elif args.next is not None:
            result = preview(expression, args.after or datetime.now(), args.next)
        else:
            result = {"expression": expression}
        if args.json:
            print(json.dumps(result, ensure_ascii=False))
        elif args.compare is not None:
            print(f"{expression} -> {result['proposed']}")
            print(f"({result['startExclusive']}, {result['endInclusive']}]")
            print(f"before: {result['before']}  after: {result['afterChange']}")
            for group in ("shared", "added", "removed"):
                print(f"{group}: {result[group]['count']}", *result[group]["samples"])
        else:
            print(expression)
            for run in result.get("runs", []):
                print(run.replace("T", " "))
    except ValueError as error:
        parser.error(str(error))


if __name__ == "__main__":
    main()
