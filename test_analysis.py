import csv
import json
import unittest
from xml.etree import ElementTree
from analyze import DOCS, OUT, load, validate
from chart import chart


class TestEquity(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.data = load()
        with OUT.open(encoding='utf8') as f:
            cls.rows = list(csv.DictReader(f))

    def test_national(self):
        self.assertEqual(len(self.rows), 96)
        self.assertEqual(self.data['Reading']['All']['levels']['National'], [39.2, 37.1, -2.1])
        self.assertEqual(self.data['Numeracy']['All']['levels']['National'], [36.8, 30.6, -6.2])

    def test_area(self):
        self.assertEqual(self.data['Numeracy']['All']['gaps']['Urban minus rural'], [12.5, 6.3, -6.2])
        self.assertEqual(self.data['Reading']['Girls']['gaps']['Urban minus rural'], [6.3, -0.4, -6.7])

    def test_wealth_range_differs_from_endpoint_gap(self):
        r = self.data['Reading']['All']['gaps']
        self.assertEqual(r['Wealth range'], [22.9, 26.8, 3.9])
        self.assertEqual(r['Richest minus poorest'], [22.9, 21.3, -1.6])
        self.assertEqual(self.data['Numeracy']['All']['gaps']['Richest minus poorest'], [36.7, 36.2, -0.5])

    def test_direction(self):
        self.assertEqual(self.data['Numeracy']['All']['gaps']['Girls minus boys'], [-2.1, -3.0, -0.9])
        self.assertEqual(self.data['Reading']['All']['gaps']['Girls minus boys'], [2.2, 4.6, 2.4])

    def test_bad_input(self):
        for rows in (self.rows[1:], self.rows+self.rows[:1],
                     [dict(self.rows[0], percent='101')]+self.rows[1:]):
            with self.assertRaises(ValueError):
                validate(rows)

    def test_published_results(self):
        self.assertEqual(json.loads((DOCS/'analysis.json').read_text()), self.data)
        with (DOCS/'gaps.csv').open(encoding='utf8') as f:
            rows = list(csv.reader(f))[1:]
        expected = {(s, sex, k): v for s, series in self.data.items()
                    for sex, group in series.items() for k, v in group['gaps'].items()}
        self.assertEqual(len(rows), len(expected))
        self.assertEqual({tuple(r[:3]): list(map(float, r[3:])) for r in rows}, expected)

    def test_chart(self):
        ElementTree.fromstring(chart())
        self.assertEqual((DOCS/'wealth.svg').read_text(encoding='utf8'), chart())


if __name__ == '__main__':
    unittest.main()
