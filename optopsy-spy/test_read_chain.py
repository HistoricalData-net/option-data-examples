import unittest
from io import BytesIO
from zipfile import ZipFile

from read_chain import MEMBER, import_spy, load_spy, select_quotes

# Deliberately reordered. The surface is different from the midpoint IV.
HEADER = b"bid,type,ask,underlying,iv_surface,iv,expiration,quote_date,strike,delta,volume,open_interest,underlying_close\n"
CALL = b"1.2,call,1.3,SPY,0.26,0.25,2022-09-16,2022-08-25,400,0.3,2,5,402\n"


class ImportTests(unittest.TestCase):
    def test_columns(self):
        row = import_spy(HEADER + CALL + CALL.replace(b"SPY", b"KO")).iloc[0]
        self.assertEqual((row.bid, row.ask, row.delta, row.implied_volatility), (1.2, 1.3, 0.3, 0.25))
        self.assertEqual((row.volume, row.open_interest, row.underlying_price), (2, 5, 402))

    def test_separate_exclusions(self):
        data = HEADER + CALL
        data += b",put,1,SPY,0.2,,2022-09-16,2022-08-25,400,,3,1,402\n"
        data += b"1,put,2,SPY,0.3,,2022-09-16,2022-08-25,401,,4,1,402\n"
        data += b"3,put,2,SPY,0.3,0.2,2022-09-16,2022-08-25,402,-0.3,2,1,402\n"
        chain = import_spy(data)
        kept, counts = select_quotes(chain)
        self.assertEqual(chain.delta.isna().sum(), 2)
        self.assertEqual(chain.implied_volatility.isna().sum(), 2)
        self.assertEqual(counts["Excluded for quote"], 2)
        self.assertEqual(counts["Excluded for delta after quote check"], 1)
        self.assertEqual(kept.strike.tolist(), [400])

    def test_ambiguous(self):
        for data in (HEADER + CALL * 2, HEADER.replace(b"delta", b"ask") + CALL,
                     HEADER.replace(b"delta", b"other") + CALL):
            with self.subTest(data=data), self.assertRaises(ValueError):
                import_spy(data)

    def test_wrong_sample(self):
        archive = BytesIO()
        with ZipFile(archive, "w") as z:
            z.writestr(MEMBER, HEADER + CALL)
        with self.assertRaisesRegex(ValueError, "version"):
            load_spy(archive)


if __name__ == "__main__":
    unittest.main()
