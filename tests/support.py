"""明确标记的离线后端，仅证明链路与护栏，不模拟真实模型质量分数。"""
import copy,threading
from src.checks import deterministic_findings
class ReplayBackend:
 mode='offline_replay_NOT_MODEL_EVALUATION'
 def __init__(self,assets,fail_role=None,forge_reference=False):self.assets=assets;self.fail_role=fail_role;self.forge_reference=forge_reference;self.payloads=[];self.lock=threading.Lock()
 def call(self,role,payload,system):
  with self.lock:self.payloads.append(copy.deepcopy(payload))
  if role==self.fail_role:return {'value':None,'raw':None,'error':'FIXTURE_BRANCH_FAILURE','api_requests':0,'reported_tokens':0,'usage_complete':True}
  rows=deterministic_findings(payload['package'],self.assets);rows=[x for x in rows if role=='all' or x['dimension']==role]
  findings=[{k:x[k] for k in ['rule_id','location','confidence','evidence','case_refs','explanation']} for x in rows]
  if self.forge_reference:
   findings=[{'rule_id':payload['rules'][0]['rule_id'],'location':'S1','confidence':.9,'evidence':{'path':'slots.0.creative.headline','value':payload['package']['slots'][0]['creative']['headline']},'case_refs':['FAKE_CASE'],'explanation':'注入伪造引用'}]
  value={'findings':findings,'rewritten_package':copy.deepcopy(payload['package'])} if role=='all' else {'findings':findings,'suggested_actions':[]}
  return {'value':value,'raw':None,'error':None,'api_requests':0,'reported_tokens':0,'usage_complete':True}
