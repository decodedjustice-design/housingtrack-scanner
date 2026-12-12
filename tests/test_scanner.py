import unittest

from scanner import classify, eligibility, extract_signals, normalize_results


class ScannerHelperTests(unittest.TestCase):
    def test_normalize_results_accepts_list(self):
        items = [{"name": "Example"}]
        self.assertEqual(normalize_results(items), items)

    def test_normalize_results_accepts_legacy_dict(self):
        self.assertEqual(
            normalize_results({"results": {"a": {"name": "A"}, "b": {"name": "B"}}}),
            [{"name": "A"}, {"name": "B"}],
        )

    def test_extract_signals_detects_bedrooms_rent_and_square_footage(self):
        signals = extract_signals(
            "2 bedroom apartment available now for $2,450 monthly, 1,125 sq ft, with den"
        )
        self.assertIn("2br", signals["bedroom_types"])
        self.assertTrue(signals["availability_signals"])
        self.assertIn(2450.0, signals["rents"])
        self.assertIn(1125.0, signals["sqft"])
        self.assertTrue(signals["features"])

    def test_explicit_exclusion_wins(self):
        status, reason = eligibility({"ha_owned": True, "programs": ["ARCH"]})
        self.assertEqual(status, "excluded")
        self.assertEqual(reason, "HA-owned/managed")

    def test_qualifying_program_is_included(self):
        self.assertEqual(eligibility({"programs": ["MFTE"]}), ("included", None))

    def test_fetch_error_overrides_availability_signal(self):
        signals = {"availability_signals": ["available now"], "waitlist_signals": []}
        self.assertEqual(classify({"programs": ["ARCH"]}, signals, error="HTTP 403"), "error")

    def test_availability_signal_classification(self):
        signals = {"availability_signals": ["available now"], "waitlist_signals": []}
        self.assertEqual(classify({"programs": ["ARCH"]}, signals), "available")


if __name__ == "__main__":
    unittest.main()
