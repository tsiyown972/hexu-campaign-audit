import copy,unittest
from unittest.mock import patch
from src.contracts import load_assets,validate_package,materialize
from src.workflow import run
from src.backend import LiveBackend
from tests.support import ReplayBackend
class RegressionTests(unittest.TestCase):
 def setUp(self):self.a=load_assets()
 def test_policy_cannot_be_borrowed_from_other_campaign(self):
  p=copy.deepcopy(self.a['dev'][22]['input']);p['policy_id']=self.a['dev'][0]['input']['policy_id']
  with self.assertRaises(ValueError):validate_package(p,self.a)
 def test_baseline_malformed_value_always_returns_trace(self):
  class Bad(ReplayBackend):
   def call(self,*args):return {'value':['bad'],'api_requests':0,'reported_tokens':0,'usage_complete':True,'error':None}
  x=run(self.a['dev'][0]['input'],'v1',Bad(self.a),self.a)
  self.assertTrue(x['technical_error']);self.assertEqual(x['route'],'TECHNICAL_ERROR')
 def test_http_empty_choices_reports_actual_request(self):
  class Fake:
   def __enter__(self):return self
   def __exit__(self,*args):pass
   def read(self):return b'{"choices":[],"usage":{"total_tokens":7}}'
  b=LiveBackend(key='FAKE_TEST_KEY_NOT_REAL')
  with patch('urllib.request.urlopen',return_value=Fake()):x=b.call('all',{},'JSON')
  self.assertEqual(x['api_requests'],1);self.assertIsNotNone(x['error']);self.assertEqual(x['reported_tokens'],7)
 def test_http_nonjson_is_recorded_not_raised(self):
  class Fake:
   def __enter__(self):return self
   def __exit__(self,*args):pass
   def read(self):return b'bad gateway'
  b=LiveBackend(key='FAKE_TEST_KEY_NOT_REAL')
  with patch('urllib.request.urlopen',return_value=Fake()):x=b.call('all',{},'JSON')
  self.assertEqual(x['api_requests'],1);self.assertFalse(x['usage_complete']);self.assertIsNotNone(x['error'])
 def test_topic_candidate_must_match_topic(self):
  from src.repair import apply_actions
  p=copy.deepcopy(next(x for x in self.a['dev'] if x['scenario']=='clean_topic')['input'])
  x=apply_actions(p,[{'action':'replace','slot_id':'S1','candidate_id':p['candidate_ids'][0]}],self.a)
  self.assertFalse(x['guard']['ok'])
 def test_input_notice_cannot_bypass_policy_validation(self):
  p=copy.deepcopy(self.a['dev'][0]['input']);p['slots'][0]['creative']['notices']=['OTHER:prepay']
  with self.assertRaises(ValueError):validate_package(p,self.a)
 def test_malformed_creative_is_rejected_without_crash(self):
  from src.repair import guard_full
  p=self.a['dev'][0]['input'];q=materialize(p,self.a);q['slots'][0]['creative']=[]
  self.assertFalse(guard_full(p,q,self.a)['ok'])
 def test_malformed_evidence_keeps_request_accounting(self):
  class Bad(ReplayBackend):
   def call(self,role,payload,system):
    f={'rule_id':payload['rules'][0]['rule_id'],'location':'S1','confidence':.9,'evidence':{'path':None,'value':None},'case_refs':[],'explanation':'字段类型错误'}
    v={'findings':[f],'rewritten_package':payload['package']} if role=='all' else {'findings':[f],'suggested_actions':[]}
    return {'value':v,'error':None,'api_requests':1,'reported_tokens':20,'usage_complete':True}
  for variant,calls in [('v1',2),('v2',8)]:
   x=run(self.a['dev'][0]['input'],variant,Bad(self.a),self.a);self.assertTrue(x['technical_error']);self.assertEqual(x['execution']['api_requests'],calls);self.assertEqual(x['execution']['reported_tokens'],20*calls)
