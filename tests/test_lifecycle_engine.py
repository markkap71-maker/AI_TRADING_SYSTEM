import unittest

from lifecycle_engine import LifecycleEngine


class TestLifecycleEngine(unittest.TestCase):
    def test_record_stage_and_summary(self):
        engine = LifecycleEngine()
        engine.record_stage("SCAN", "pass", "scanned symbols", latency_seconds=0.1)
        engine.record_stage("SCORE", "pass", "scored candidates", latency_seconds=0.2, rejected_actions=1)
        summary = engine.summary()
        self.assertEqual(summary["stage_count"], 2)
        self.assertEqual(summary["failures"], 0)
        self.assertEqual(summary["rejected_actions"], 1)
        self.assertGreater(summary["average_latency_seconds"], 0)
        self.assertEqual(summary["current_stage"]["stage_name"], "SCORE")

    def test_diagnostics_report_contains_history(self):
        engine = LifecycleEngine()
        engine.record_stage("ANALYTICS", "pass", "analytics complete", latency_seconds=0.5)
        report = engine.diagnostics_report()
        self.assertIn("generated_at", report)
        self.assertEqual(report["summary"]["stage_count"], 1)
        self.assertEqual(report["stages"][0]["stage_name"], "ANALYTICS")


if __name__ == '__main__':
    unittest.main()
