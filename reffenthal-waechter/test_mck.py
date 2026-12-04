"""Regressionstests für die MCK-Preisabfrage (ohne Netzwerk)."""
import unittest
from unittest.mock import Mock, patch

import mck


class FetchPricesTest(unittest.TestCase):
    def fetch(self, html):
        response = Mock(text=html)
        with patch.object(mck.requests, "get", return_value=response) as get:
            result = mck.fetch_prices()
        self.assertEqual(get.call_args.args[0], "https://mck-mannheim.de/de/bootstankstelle/")
        return result

    def test_extracts_labeled_prices_and_published_date(self):
        result = self.fetch(
            "<p>Stand&nbsp;16.09.2026, Änderungen vorbehalten</p>"
            "<p><strong>Benzin</strong>&nbsp;2,68€ | Diesel&nbsp;2,49€</p>"
        )
        self.assertEqual((result["petrol"], result["diesel"]), (2.68, 2.49))
        self.assertEqual(result["sourceDate"], "16.09.2026")
        self.assertNotEqual(result["sourceDate"], result["checkedAt"])
        self.assertNotIn("error", result)

    def test_preserves_three_decimal_prices(self):
        result = self.fetch("<p>Benzin 2,68<sup>9</sup>€ | Diesel 2,499€</p>")
        self.assertEqual((result["petrol"], result["diesel"]), (2.689, 2.499))
        self.assertIsNone(result["sourceDate"])

    def test_does_not_guess_prices_from_unlabeled_homepage(self):
        result = self.fetch("<h2>Benzin- und Dieselpreise</h2><p>2,68€ 2,49€</p>")
        self.assertIsNone(result["petrol"])
        self.assertIsNone(result["diesel"])
        self.assertEqual(result["error"], "Preise nicht erkannt")


if __name__ == "__main__":
    unittest.main()
