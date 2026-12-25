from decimal import Decimal
from unittest import TestCase

from spy_iv import analyze


def contract(**changes):
    row = dict(underlying="SPY", type="call", expiration="2022-09-16",
               strike="420", iv="0.20", iv_surface="0.21")
    return {**row, **changes}


class SliceTests(TestCase):
    def test_blanks_are_independent_and_zero_is_present(self):
        counts, selected, gaps = analyze([
            contract(iv=""), contract(iv_surface=""), contract(iv="", iv_surface=" "),
            contract(iv="0", iv_surface="0.01")
        ])
        self.assertEqual(sorted(counts.values()), [1, 1, 1, 1])
        self.assertEqual(selected, 4)
        self.assertEqual(gaps, [Decimal("1")])

    def test_endpoints_and_units(self):
        _, selected, gaps = analyze([
            contract(strike="400"), contract(strike="440", iv="0.24"),
            contract(strike="399.99"), contract(strike="441"), contract(type="put"),
            contract(underlying="SPX"), contract(expiration="2022-09-23")
        ])
        self.assertEqual(selected, 2)
        self.assertEqual(gaps, [Decimal("1"), Decimal("3")])

    def test_unpaired_slice(self):
        self.assertEqual(analyze([contract(iv="")])[1:], (1, []))
