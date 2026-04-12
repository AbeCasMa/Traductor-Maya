from dataclasses import dataclass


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
        return False, "month_out_of_range"
    if day < 1:
        return False, "day_less_than_one"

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
        return False, "invalid_gregorian_date"

    return True, "OK"


def parse_date_parts(year_text: str, month_text: str, day_text: str) -> tuple[bool, str, DateInput | None]:
    if not (year_text and month_text and day_text):
        return False, "missing_parts", None

    try:
        year = int(year_text)
        month = int(month_text)
        day = int(day_text)
    except ValueError:
        return False, "invalid_number", None

    ok, message = validate_date(year, month, day)
    if not ok:
        return False, message, None

    return True, "OK", DateInput(year=year, month=month, day=day)
