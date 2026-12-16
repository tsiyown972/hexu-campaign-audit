import unittest,copy
from src.contracts import validate_finding,load_assets
class PathCheck(unittest.TestCase):
 def test_alias(self):
  a=load_assets()
  p={'slots':[{'slot_id':'S8','creative':{'claim_stack':True}},{'slot_id':'S9','creative':{'claim_stack':True}}]}
  k='slots[0].creative.claim_stack'
  f=dict(rule_id='R39',location=k,confidence=.9,evidence=dict(path=k,value=True),case_refs=[],explanation='保留原判')
  def check(v):return validate_finding(v,'all',p,a,[])
  old=copy.deepcopy(f)
  r=check(f)
  self.assertEqual((r['location'],r['evidence']['path'],r['rule_id']),('S8','slots.0.creative.claim_stack','R39'))
  self.assertEqual(old,f)
  for bad in [dict(f,location='S9'),dict(f,location='S100'),dict(f,evidence=dict(path=k,value=1)),dict(f,evidence=dict(path=k,value=False)),dict(f,location='slots[2].x',evidence=dict(path='slots[2].x',value=True)),dict(f,location='slots[-1].x',evidence=dict(path='slots[-1].x',value=True))]:
   with self.assertRaises(ValueError):check(bad)
