# App_Settings / functions.py

from __future__ import annotations

_PERSIAN_ARABIC_DIGITS_TRANSLATION = str.maketrans(
    "۰۱۲۳۴۵۶۷۸۹٠١٢٣٤٥٦٧٨٩",
    "01234567890123456789",
)


def is_valid_national_code(code: object) -> bool:

    if code is None:
        return False

    if not isinstance(code, str):
        return False

    code = code.translate(_PERSIAN_ARABIC_DIGITS_TRANSLATION)

    if len(code) != 10 or not code.isascii() or not code.isdecimal():
        return False

    if len(set(code)) == 1:
        return False

    total = sum(int(digit) * (10 - index) for index, digit in enumerate(code[:9]))

    remainder = total % 11
    check_digit = int(code[9])

    if remainder < 2:
        return check_digit == remainder

    return check_digit == 11 - remainder
