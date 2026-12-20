import importlib,unittest
class CompareTests(unittest.TestCase):
 def mod(self):
  try:return importlib.import_module('src.comparison')
  except ModuleNotFoundError:self.fail('对照报告模块尚未实现')
 def base(self,v):return {'variant':v,'split':'dev','mode':'live','n':5,'snapshot':{'rules':'same'},'issue_recall':.5}
 def test_mixed_modes_rejected(self):
  m=self.mod()
  with self.assertRaises(ValueError):m.compare_summaries(self.base('v1'),{**self.base('v2'),'mode':'offline_replay'})
 def test_different_freezes_rejected(self):
  m=self.mod()
  with self.assertRaises(ValueError):m.compare_summaries(self.base('v1'),{**self.base('v2'),'snapshot':{'rules':'changed'}})
 def test_delta_and_missing_values(self):
  m=self.mod();r=m.compare_summaries(self.base('v1'),{**self.base('v2'),'issue_recall':.75});self.assertEqual(r['metrics']['issue_recall']['delta'],.25);self.assertIsNone(r['metrics']['semantic_repair_acceptance_rate']['delta'])
