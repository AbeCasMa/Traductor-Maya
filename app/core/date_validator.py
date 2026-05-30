from dataclasses import dataclass

DATE_REQUIRED = "date_required"
DATE_NUMERIC = "date_numeric"
MONTH_INVALID = "month_invalid"
DAY_INVALID = "day_invalid"
GREGORIAN_INVALID = "gregorian_invalid"
OK = "OK"


@dataclass(frozen=True)
class DateInput:
    year: int
    month: int
    day: int


def is_leap_year(year: int) -> bool:
    if year % 400 == 0:
        return True
    if year % 100 == 0:
        return False
    return year % 4 == 0


def validate_date(year: int, month: int, day: int) -> tuple[bool, str]:
    if month < 1 or month > 12:
        return False, MONTH_INVALID
    if day < 1 or day > 31:
        return False, DAY_INVALID

    days_in_month = [
        31,
        29 if is_leap_year(year) else 28,
        31,
        30,
        31,
        30,
        31,
        31,
        30,
        31,
        30,
        31,
    ]

    if day > days_in_month[month - 1]:
        return False, GREGORIAN_INVALID

    return True, OK


def parse_date_parts(year_text: str, month_text: str, day_text: str) -> tuple[bool, str, DateInput | None]:
    if not (year_text and month_text and day_text):
        return False, DATE_REQUIRED, None

    try:
        year = int(year_text)
        month = int(month_text)
        day = int(day_text)
    except ValueError:
        return False, DATE_NUMERIC, None

    ok, message = validate_date(year, month, day)
    if not ok:
        return False, message, None

    return True, OK, DateInput(year=year, month=month, day=day)


def validate_partial_date_parts(year_text: str, month_text: str, day_text: str) -> tuple[bool, str]:
    try:
        if month_text and not 1 <= int(month_text) <= 12:
            return False, MONTH_INVALID
        if day_text and not 1 <= int(day_text) <= 31:
            return False, DAY_INVALID
    except ValueError:
        return False, DATE_NUMERIC

    if year_text and month_text and day_text:
        ok, message, _parsed = parse_date_parts(year_text, month_text, day_text)
        if not ok:
            return False, message

    return True, OK
