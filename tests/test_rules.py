import os
import unittest

from hag_gate import model, rules

EX = os.path.join(os.path.dirname(__file__), "..", "examples")


class TestMessy(unittest.TestCase):
    def setUp(self):
        env = model.load(os.path.join(EX, "env_messy.json"))
        self.findings = rules.run_all(env)

    def test_slo_breach_is_critical(self):
        f = [x for x in self.findings if x.rule == "HAG001"]
        self.assertTrue(any("storefront-https" in x.message for x in f))
        self.assertTrue(any("payments-api" in x.message for x in f))
        self.assertTrue(all(x.severity == "CRITICAL" for x in f))

    def test_single_dead_vantage_point_is_high(self):
        f = [x for x in self.findings if x.rule == "HAG002"]
        self.assertEqual(len(f), 1)
        self.assertIn("del", f[0].message)

    def test_two_vantage_points_flagged(self):
        f = [x for x in self.findings if x.rule == "HAG003"]
        self.assertEqual(len(f), 1)
        self.assertIn("payments-api", f[0].message)

    def test_disabled_required_monitor_flagged(self):
        f = [x for x in self.findings if x.rule == "HAG004"]
        self.assertEqual(len(f), 1)
        self.assertIn("legacy-status", f[0].message)

    def test_missing_alarm_flagged(self):
        f = [x for x in self.findings if x.rule == "HAG005"]
        self.assertEqual(len(f), 1)
        self.assertIn("payments-api", f[0].message)

    def test_sorted_critical_first(self):
        ranks = [rules.RANK[f.severity] for f in self.findings]
        self.assertEqual(ranks, sorted(ranks))

    def test_disabled_monitor_skips_health_rules(self):
        self.assertFalse(any("legacy-status" in f.message
                             and f.rule in ("HAG001", "HAG002", "HAG003")
                             for f in self.findings))


class TestClean(unittest.TestCase):
    def test_clean_env_has_no_findings(self):
        env = model.load(os.path.join(EX, "env_clean.json"))
        self.assertEqual(rules.run_all(env), [])


if __name__ == "__main__":
    unittest.main()
