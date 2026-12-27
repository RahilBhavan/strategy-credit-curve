import unittest
from credit_curve.compare_dates import scenario
from credit_curve.curve import build


class Dates(unittest.TestCase):
    def test_december_frequency(self):
        for day, freq in [('2026-10-21',24), ('2026-12-21',365)]:
            data = scenario(day)
            self.assertEqual(data['kind'], 'synthetic_scenario')
            rows = build(data)['rows']
            self.assertEqual(len(rows),5)
            self.assertEqual(next(r for r in rows if r['ticker']=='STRC')['payments_per_year'],freq)
