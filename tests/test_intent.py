import unittest
from src.contracts import load_assets,candidates_for
from src.repair import plan_actions,apply_actions
class TestIntent(unittest.TestCase):
 def setUp(self):
  self.a=load_assets()
  self.p={q['case_id']:q['input'] for q in self.a['dev']}
  self.fs=[dict(rule_id='R01',priority='P0',location='S1',human_required=False)]
 def test_no_match(self):
  p=self.p['T019']
  self.assertEqual(plan_actions(p,self.fs,self.a),[])
 def test_guard(self):
  p=self.p['T019']
  self.assertTrue(apply_actions(p,[dict(action='replace',slot_id='S1',candidate_id=candidates_for(p,self.a)[0])],self.a)['rolled_back'])
 def test_match(self):
  p=self.p['T186'];actions=plan_actions(p,self.fs,self.a)
  self.assertEqual(len(actions),1)
  f=lambda k:self.a['catalog'][k]['facts']
  self.assertEqual(f(actions[0]['candidate_id'])['category'],f(p['slots'][0]['item_id'])['category'])
  self.assertTrue(apply_actions(p,actions,self.a)['guard']['ok'])
