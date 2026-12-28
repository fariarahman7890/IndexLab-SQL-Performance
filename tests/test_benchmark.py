import tempfile
import unittest
from pathlib import Path
from app.benchmark import benchmark,save
class BenchmarkTests(unittest.TestCase):
    def test_equivalence_and_plans(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d); result=benchmark(p/"test.db",3000,2);save(result,p)
            self.assertTrue(result["result_equivalence"])
            self.assertEqual(result["before"]["measurements"],40)
            self.assertTrue(any("SCAN" in x for x in result["plan_before"]))
            self.assertTrue(any("idx_account_day" in x for x in result["plan_after"]))
            self.assertTrue((p/"benchmark.csv").exists())
    def test_input_validation(self):
        with self.assertRaises(ValueError): benchmark(":memory:",0,1)
