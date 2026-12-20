import unittest
from src.contracts import load_assets
from src.control import select_actions,grouped,why
class Control(unittest.TestCase):
 @classmethod
 def setUpClass(cls):
  cls.a=load_assets();cls.p={q['case_id']:q['input'] for q in cls.a['dev']}
 def test_reorder(self):
  p=self.p['T045']
  self.assertFalse(select_actions(p,[dict(action='reorder',slot_ids=['S1','S3','S2','S4'])],self.a)[0])
 def test_notice(self):
  p=self.p['T098']
  self.assertTrue(select_actions(p,[dict(action='add_notice',slot_id='S1',notice_id='POL-098:member')],self.a)[0])
 def test_duplicate(self):
  self.assertIn('同名',why(self.p['T190'],dict(slot_id='S1',candidate_id='O00715'),self.a))
 def test_purpose(self):
  self.assertIn('用途',why(self.p['T186'],dict(slot_id='S1',candidate_id='O00700'),self.a))
 def test_labels(self):
  self.assertEqual(len(grouped([dict(rule_id=k,location='campaign',dimension='diversity') for k in ['R19','R20','R22']])),1)
