import unittest

from water_quality import SensorReadings, assess_water


class AssessWaterTests(unittest.TestCase):
    def test_readings_within_monitored_limits(self):
        result = assess_water(SensorReadings(7.2, 0.5, 250))

        self.assertEqual(result.status, "within_monitored_limits")
        self.assertFalse(result.stop_distribution)
        self.assertEqual(result.flags, [])
        self.assertEqual(result.treatment_advice, [])

    def test_out_of_range_ph_stops_distribution(self):
        result = assess_water(SensorReadings(6.4, 0.5, 250))

        self.assertEqual(result.status, "unsafe")
        self.assertTrue(result.stop_distribution)
        self.assertTrue(any("pH" in flag for flag in result.flags))
        self.assertTrue(result.treatment_advice)

    def test_turbidity_flags_and_gives_treatable_guidance(self):
        result = assess_water(SensorReadings(7, 2, 250))

        self.assertTrue(result.stop_distribution)
        self.assertTrue(any("Turbidity" in flag for flag in result.flags))
        self.assertIn("filtration", result.treatment_advice[0])

    def test_high_turbidity_recommends_qualified_support(self):
        result = assess_water(SensorReadings(7, 6, 250))

        self.assertTrue(result.stop_distribution)
        self.assertIn("qualified treatment support", result.treatment_advice[0])

    def test_high_tds_is_caution_not_automatic_stop(self):
        result = assess_water(SensorReadings(7, 0.5, 600))

        self.assertEqual(result.status, "caution")
        self.assertFalse(result.stop_distribution)
        self.assertTrue(any("TDS" in flag for flag in result.flags))
        self.assertIn("Reverse osmosis", result.treatment_advice[0])

    def test_missing_reading_fails_closed(self):
        result = assess_water(SensorReadings(7, None, 250))

        self.assertEqual(result.status, "unsafe")
        self.assertTrue(result.stop_distribution)
        self.assertIn("turbidity reading is missing or invalid.", result.flags)

    def test_non_finite_reading_fails_closed(self):
        result = assess_water(SensorReadings(float("nan"), 0.5, 250))

        self.assertTrue(result.stop_distribution)
        self.assertIn("pH reading is missing or invalid.", result.flags)

    def test_negative_measurement_fails_closed(self):
        result = assess_water(SensorReadings(7, -0.1, 250))

        self.assertTrue(result.stop_distribution)
        self.assertIn("turbidity reading is missing or invalid.", result.flags)

    def test_results_include_potability_limitations(self):
        result = assess_water(SensorReadings(7, 0.5, 250))

        self.assertTrue(any("bacteria" in item for item in result.limitations))


if __name__ == "__main__":
    unittest.main()
