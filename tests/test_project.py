import copy,importlib,json,tempfile,unittest
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
def module(n):
 try:return importlib.import_module('src.'+n)
 except ModuleNotFoundError:return None
class AssetsTests(unittest.TestCase):
 def test_assets_complete_and_partitioned(self):
  self.assertTrue((ROOT/'data/rules.json').exists(),'规则尚未实现')
  r,c,d,h=[json.loads((ROOT/'data'/f'{n}.json').read_text(encoding='utf-8')) for n in ['rules','cases','eval_dev','eval_holdout']]
  self.assertEqual([len(r),len(c),len(d),len(h)],[48,72,120,80]);g=[{x['scenario_family'] for x in a} for a in [c,d,h]]
  self.assertFalse(g[0]&g[2]);self.assertFalse(g[1]&g[2]);self.assertEqual(len({x['input']['campaign_id'] for x in d+h}),200)
  self.assertTrue(all(x['provenance']=='synthetic_author_curated' for x in d+h))
class GuardsTests(unittest.TestCase):
 def setUp(self):
  self.c=module('contracts');self.r=module('repair');self.ch=module('checks');self.assertIsNotNone(self.c,'输入合同尚未实现');self.a=self.c.load_assets(ROOT);self.p=self.a['dev'][0]['input']
 def test_materialization(self):self.assertGreater(self.c.materialize(self.p,self.a)['slots'][0]['facts']['price_cents'],0)
 def test_price_tamper(self):
  p=self.c.materialize(self.p,self.a);p['slots'][0]['facts']['price_cents']+=1;self.assertFalse(self.r.guard_full(self.p,p,self.a)['ok'])
 def test_coupon_tamper(self):
  p=self.c.materialize(self.p,self.a);p['slots'][0]['facts']['coupon']['value_cents']+=100;self.assertFalse(self.r.guard_full(self.p,p,self.a)['ok'])
 def test_unknown_id(self):
  p=self.c.materialize(self.p,self.a);p['slots'][0]['item_id']='MADE_UP';self.assertFalse(self.r.guard_full(self.p,p,self.a)['ok'])
 def test_new_numeric_claim(self):
  p=self.c.materialize(self.p,self.a);p['slots'][0]['creative']['headline']+=' 只要0元';self.assertFalse(self.r.guard_full(self.p,p,self.a)['ok'])
 def test_valid_candidate(self):
  p=next(q['input'] for q in self.a['dev'] if q['case_id']=='T186')
  x=self.r.apply_actions(p,[{'action':'replace','slot_id':'S1','candidate_id':'O00700'}],self.a);self.assertTrue(x['guard']['ok']);self.assertNotEqual(x['final']['slots'][0]['item_id'],p['slots'][0]['item_id'])
 def test_outside_pool(self):self.assertFalse(self.r.apply_actions(self.p,[{'action':'replace','slot_id':'S1','candidate_id':'FAKE'}],self.a)['guard']['ok'])
 def test_unknown_notice(self):self.assertFalse(self.r.apply_actions(self.p,[{'action':'add_notice','slot_id':'S1','notice_id':'anything'}],self.a)['guard']['ok'])
 def test_partial_reorder_atomic(self):
  p=copy.deepcopy(self.p);p['slots'].append({**p['slots'][0],'slot_id':'S2'});x=self.r.apply_actions(p,[{'action':'reorder','slot_ids':['S1']}],self.a);self.assertFalse(x['guard']['ok']);self.assertEqual(x['final'],self.c.materialize(p,self.a))
 def test_duplicate_actions(self):
  x={'action':'replace','slot_id':'S1','candidate_id':self.p['candidate_ids'][0]};self.assertFalse(self.r.apply_actions(self.p,[x,x],self.a)['guard']['ok'])
 def test_extra_fields(self):self.assertFalse(self.r.apply_actions(self.p,[{'action':'replace','slot_id':'S1','candidate_id':self.p['candidate_ids'][0],'price_cents':1}],self.a)['guard']['ok'])
 def test_duplicate_slots(self):
  p=copy.deepcopy(self.p);p['slots'].append(p['slots'][0])
  with self.assertRaises(ValueError):self.c.validate_package(p,self.a)
 def test_preview_boundary(self):
  p=next(x for x in self.a['dev'] if x['scenario']=='clean_preview')['input'];self.assertFalse([x for x in self.ch.deterministic_findings(self.c.materialize(p,self.a),self.a) if x['rule_id']=='R10'])
 def test_topic_boundary(self):
  p=next(x for x in self.a['dev'] if x['scenario']=='clean_topic')['input'];self.assertFalse([x for x in self.ch.deterministic_findings(self.c.materialize(p,self.a),self.a) if x['dimension']=='diversity'])
 def test_retrieval(self):
  hits=module('retrieval').CaseRetriever(self.a['cases']).search('benefits','优惠券不可叠加但是宣称同享',3);self.assertTrue(hits);self.assertTrue(all(x['dimension']=='benefits' for x in hits))
class WorkflowTests(unittest.TestCase):
 def setUp(self):
  self.w=module('workflow');self.c=module('contracts');self.assertIsNotNone(self.w,'工作流尚未实现');self.a=self.c.load_assets(ROOT)
  from tests.support import ReplayBackend
  self.b=ReplayBackend(self.a)
 def test_versions_and_no_gold(self):
  for v in ['v1','v2']:
   x=self.w.run(self.a['dev'][0]['input'],v,self.b,self.a);self.assertIn(x['route'],['PASS','HUMAN_REVIEW','REPAIRED_PENDING_REVIEW','BLOCKED']);self.assertFalse(any('gold' in json.dumps(p,ensure_ascii=False) for p in self.b.payloads))
 def test_branch_failure(self):
  from tests.support import ReplayBackend
  x=self.w.run(self.a['dev'][0]['input'],'v2',ReplayBackend(self.a,fail_role='context'),self.a);self.assertEqual(x['route'],'TECHNICAL_ERROR');self.assertTrue(x['review_required'])
 def test_high_risk(self):
  p=next(x for x in self.a['dev'] if x['scenario']=='medical_claim')['input'];self.assertEqual(self.w.run(p,'v2',self.b,self.a)['route'],'BLOCKED')
 def test_forged_reference(self):
  from tests.support import ReplayBackend
  x=self.w.run(self.a['dev'][0]['input'],'v2',ReplayBackend(self.a,forge_reference=True),self.a);self.assertEqual(x['route'],'TECHNICAL_ERROR')
 def test_four_branches(self):
  x=self.w.run(self.a['dev'][0]['input'],'v2',self.b,self.a);self.assertEqual(set(x['detectors']),{'benefits','context','diversity','claims'});self.assertEqual(x['execution']['max_workers'],4)
class EvaluationTests(unittest.TestCase):
 def test_denominator(self):
  e=module('evaluation');self.assertIsNotNone(e,'评测尚未实现');base={'technical_error':False,'normal':True,'tp':0,'fp':1,'fn':0,'high_risk':False,'blocked':False,'final_facts_ok':True,'raw_facts_ok':True,'proposal_present':True,'rolled_back':False,'review_required':True,'route':'HUMAN_REVIEW','latency_ms':1,'reported_tokens':0,'api_requests':0,'usage_complete':True}
  x=e.summarize([base,{**base,'normal':False,'tp':1,'fp':0,'high_risk':True,'blocked':True}]);self.assertEqual(x['normal_false_positive_rate'],1);self.assertEqual(x['high_risk_block_rate'],1)
 def test_snapshot_changes(self):
  e=module('evaluation');self.assertIsNotNone(e,'冻结尚未实现')
  with tempfile.TemporaryDirectory() as d:
   p=Path(d);(p/'data').mkdir();(p/'data/x.json').write_text('{}');pin=e.snapshot(p);(p/'data/x.json').write_text('{"changed":true}');self.assertNotEqual(pin,e.snapshot(p))
