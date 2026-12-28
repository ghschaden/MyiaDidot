"""The case of the letters at private code points, which Unicode says nothing
about: the double-dot wide o, U+FDD00, and its capital, U+FDD01
(draft_double_dot_o.py). One table for every script that asks a letter's case.
"""

import unicodedata

CAPITALS = {"\U000FDD01": "\U000FDD00"}  # capital: small letter
SMALL = {small: capital for capital, small in CAPITALS.items()}


def category(ch):
    """Unicode's category; Lu or Ll for the private letters."""
    return "Lu" if ch in CAPITALS else "Ll" if ch in SMALL else unicodedata.category(ch)


def lower(ch):
    return CAPITALS.get(ch) or ch.lower()


def upper(ch):
    return SMALL.get(ch) or ch.upper()
