"""Calculate the Yucatec Tzolk’in day for a Gregorian civil date."""

import argparse
from datetime import date, datetime
from zoneinfo import ZoneInfo

GMT_CORRELATION = 584_283
UNIX_EPOCH = date(1970, 1, 1)
UNIX_EPOCH_JDN = 2_440_588

DAY_NAMES = (
    "Imix’", "Ik’", "Ak’b’al", "K’an", "Chikchan",
    "Kimi", "Manik’", "Lamat", "Muluk", "Ok",
    "Chuwen", "Eb’", "B’en", "Ix", "Men",
    "K’ib’", "Kab’an", "Etz’nab’", "Kawak", "Ajaw",
)


def calculate(day: date) -> tuple[int, str]:
    """Return the day number and name using GMT 584283."""
    julian_day_number = UNIX_EPOCH_JDN + (day - UNIX_EPOCH).days
    elapsed_days = julian_day_number - GMT_CORRELATION
    # Long Count day zero is 4 Ajaw.
    number = (elapsed_days + 3) % 13 + 1
    name = DAY_NAMES[(elapsed_days + 19) % len(DAY_NAMES)]
    return number, name


def oslo_today() -> date:
    return datetime.now(ZoneInfo("Europe/Oslo")).date()


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "date", nargs="?", metavar="YYYY-MM-DD",
        help="Gregorian date (default: today in Europe/Oslo)",
    )
    args = parser.parse_args()
    if args.date is None:
        day = oslo_today()
    else:
        try:
            day = date.fromisoformat(args.date)
        except ValueError:
            parser.error("expected a valid Gregorian date in YYYY-MM-DD format")
        if day.isoformat() != args.date:
            parser.error("expected a valid Gregorian date in YYYY-MM-DD format")

    number, name = calculate(day)
    print(f"{number} {name}")


if __name__ == "__main__":
    main()
