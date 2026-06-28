from dataclasses import dataclass

# Constante de correlación GMT para traducir días julianos a Cuenta Larga.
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
    """Resultado público que consume la UI después de una conversión válida."""

    long_count: str
    tzolkin: str
    haab: str
    maya_day_count: int


def gregorian_to_jdn(year: int, month: int, day: int) -> int:
    """Convierte una fecha gregoriana al número de día juliano."""

    # Algoritmo entero estándar: evita objetos de fecha externos y mantiene el
    # core libre de dependencias.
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
    """Convierte una fecha gregoriana validada a calendarios mayas."""

    jdn = gregorian_to_jdn(year, month, day)
    maya_day_count = jdn - GMT_CORRELATION

    if maya_day_count < 0:
        raise ValueError("La fecha es anterior al inicio de la cuenta larga maya con esta correlación.")

    remainder = maya_day_count
    # La Cuenta Larga se obtiene descomponiendo el total de días en unidades
    # mayas, de mayor a menor.
    baktun = remainder // 144000
    remainder %= 144000
    katun = remainder // 7200
    remainder %= 7200
    tun = remainder // 360
    remainder %= 360
    uinal = remainder // 20
    kin = remainder % 20

    # Tzolk'in combina un ciclo numérico de 13 con un ciclo nominal de 20.
    tzolkin_number = ((maya_day_count + 3) % 13) + 1
    tzolkin_name = TZOLKIN_NAMES[(maya_day_count + 19) % 20]

    # Haab tiene 18 meses de 20 días y un periodo final Wayeb de 5 días.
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
