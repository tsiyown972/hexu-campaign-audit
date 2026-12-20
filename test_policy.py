import unittest
from policy import score, compare
class TestPolicy(unittest.TestCase):
 def test_baseline(self):
  self.assertEqual([score(v,[])['exact'] for v in ('v1','v2')],[36,54])
 def test_fail(self):
  self.assertFalse(next(r for r in compare('v2',[]) if r['id']=='T154')['hit'])
 def test_protection(self):
  with self.assertRaises(ValueError):score('v2',['R01'])
 def test_reconcile(self):
  for hide in [[],['R20'],['R19','R20']]:
   r=score('v2',hide)
   self.assertEqual(r['exact'],54+r['gain']-r['loss'])
if __name__=='__main__':unittest.main()
