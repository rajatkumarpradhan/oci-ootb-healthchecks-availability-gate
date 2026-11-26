import os
import tempfile
import unittest

from hag_gate import model

EX = os.path.join(os.path.dirname(__file__), "..", "examples")


class TestLoad(unittest.TestCase):
    def _write(self, text):
        fd, path = tempfile.mkstemp(suffix=".json")
        with os.fdopen(fd, "w") as fh:
            fh.write(text)
        self.addCleanup(os.unlink, path)
        return path

    def test_load_ok(self):
        env = model.load(os.path.join(EX, "env_messy.json"))
        self.assertEqual(len(env["monitors"]), 3)

    def test_rejects_bad_json(self):
        with self.assertRaises(model.LoadError):
            model.load(self._write("{nope"))

    def test_rejects_missing_file(self):
        with self.assertRaises(model.LoadError):
            model.load("/no/such/file.json")

    def test_rejects_missing_section(self):
        with self.assertRaises(model.LoadError):
            model.load(self._write('{"monitors": []}'))

    def test_rejects_bad_slo(self):
        bad = self._write(
            '{"monitors": [{"id": "m", "name": "m", "enabled": true,'
            ' "required": true, "slo": 101, "vantage_points": []}],'
            ' "results": []}')
        with self.assertRaises(model.LoadError):
            model.load(bad)

    def test_rejects_failed_over_total(self):
        bad = self._write(
            '{"monitors": [{"id": "m", "name": "m", "enabled": true,'
            ' "required": true, "slo": 99.0, "vantage_points": ["bom"]}],'
            ' "results": [{"monitor_id": "m", "vantage_point": "bom",'
            ' "total": 10, "failed": 11}]}')
        with self.assertRaises(model.LoadError):
            model.load(bad)

    def test_availability_aggregation(self):
        env = model.load(os.path.join(EX, "env_messy.json"))
        avail = model.availability(env["results"], "mon-1")
        self.assertAlmostEqual(avail, (3000 - 1005) * 100.0 / 3000)


if __name__ == "__main__":
    unittest.main()
