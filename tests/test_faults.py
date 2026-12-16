import unittest
from src.contracts import load_assets
from tests.guard_harness import exercise
class FaultTests(unittest.TestCase):
 def test_forty_distinct_mutations(self):
  r=exercise(load_assets());self.assertEqual(r['n'],40);self.assertEqual(len({x['mutation'] for x in r['records']}),40);self.assertEqual(r['failed'],0,str([x for x in r['records'] if not x['passed']]))
