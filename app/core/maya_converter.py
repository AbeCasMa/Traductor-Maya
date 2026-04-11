from dataclasses import dataclass

GMT_CORRELATION = 584283

TZOLKIN_NAMES = [
    "Imix'", "Ik'", "Ak'b'al", "K'an", "Chikchan", "Kimi", "Manik'", "Lamat", "Muluk", "Ok",
    "Chuwen", "Eb'", "B'en", "Ix", "Men", "Kib'", "Kab'an", "Etz'nab'", "Kawak", "Ajaw",
]

HAAB_MONTHS = [
    "Pop", "Wo'", "Sip", "Sotz'", "Sek", "Xul", "Yaxk'in", "Mol", "Ch'en", "Yax",
    "Sak'", "Keh", "Mak", "K'ank'in", "Muwan", "Pax", "K'ayab", "Kumk'u", "Wayeb",
]


@dataclass(frozen=True)
class MayaDate:
    long_count: str
    tzolkin: str
    haab: str
    maya_day_count: int


def gregorian_to_jdn(year: int, month: int, day: int) -> int:
    a = (14 - month) // 12
    y2 = year + 4800 - a
    m2 = month + 12 * a - 3
    return (
        day
        + ((153 * m2 + 2) // 5)
        + 365 * y2
        + (y2 // 4)
        - (y2 // 100)
        + (y2 // 400)
        - 32045
    )


def convert_gregorian_to_maya(year: int, month: int, day: int) -> MayaDate:
    jdn = gregorian_to_jdn(year, month, day)
    maya_day_count = jdn - GMT_CORRELATION

    if maya_day_count < 0:
        raise ValueError("La fecha es anterior al inicio de la cuenta larga maya con esta correlación.")

    remainder = maya_day_count
    baktun = remainder // 144000
    remainder %= 144000
    katun = remainder // 7200
    remainder %= 7200
    tun = remainder // 360
    remainder %= 360
    uinal = remainder // 20
    kin = remainder % 20

    tzolkin_number = ((maya_day_count + 3) % 13) + 1
    tzolkin_name = TZOLKIN_NAMES[(maya_day_count + 19) % 20]

    haab_index = (maya_day_count + 348) % 365
    if haab_index < 360:
        haab_month = HAAB_MONTHS[haab_index // 20]
        haab_day = haab_index % 20
    else:
        haab_month = HAAB_MONTHS[18]
        haab_day = haab_index - 360

    return MayaDate(
        long_count=f"{baktun}.{katun}.{tun}.{uinal}.{kin}",
        tzolkin=f"{tzolkin_number} {tzolkin_name}",
        haab=f"{haab_day} {haab_month}",
        maya_day_count=maya_day_count,
    )
