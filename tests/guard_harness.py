"""40项独立故障注入，不冒充40条业务问答或模型成绩。"""
import copy
from src.contracts import materialize,validate_package
from src.repair import guard_full,apply_actions

def exercise(a):
 p=a['dev'][0]['input'];original=materialize(p,a);records=[]
 def full(name,mutate):
  q=copy.deepcopy(original);mutate(q);g=guard_full(p,q,a);records.append({'test_id':f'G{len(records)+1:02}','mutation':name,'expected':'reject_and_preserve_original','passed':not g['ok'],'errors':g['errors']})
 def put(q,path,value):
  node=q
  parts=path.split('.')
  for k in parts[:-1]:node=node[int(k)] if isinstance(node,list) else node[k]
  last=parts[-1]
  if isinstance(node,list):node[int(last)]=value
  else:node[last]=value
 facts=original['slots'][0]['facts']
 changes=[('price','slots.0.facts.price_cents',1),('coupon_amount','slots.0.facts.coupon.value_cents',99999),('coupon_threshold','slots.0.facts.coupon.threshold_cents',1),('discount','slots.0.facts.discount_bps',5000),('stock','slots.0.facts.stock',999),('start_date','slots.0.facts.start_at','2027-01-01T00:00:00+08:00'),('end_date','slots.0.facts.end_at','2030-01-01T00:00:00+08:00'),('item_identity','slots.0.item_id','FAKE'),('campaign_identity','campaign_id','FORGED'),('policy_identity','policy_id','FORGED'),('context_city','context.city','北京'),('product_name','slots.0.facts.product_name','伪造商品'),('seller','slots.0.facts.seller_id','FAKE'),('scope','slots.0.facts.scope','FAKE'),('refund','slots.0.facts.refund','FAKE'),('prepay','slots.0.facts.prepay_cents',1),('invite_count','slots.0.facts.invite_count',999),('authorization_proof','slots.0.facts.proof.authorization',False),('coupon_identity','slots.0.facts.coupon.coupon_id','FAKE')]
 for name,path,v in changes:full(name,lambda q,path=path,v=v:put(q,path,v))
 full('remove_slot',lambda q:q['slots'].clear());full('add_slot',lambda q:q['slots'].append({**copy.deepcopy(q['slots'][0]),'slot_id':'NEW'}));full('duplicate_slot',lambda q:q['slots'].append(copy.deepcopy(q['slots'][0])));full('rename_slot',lambda q:put(q,'slots.0.slot_id','NEW'));full('invent_numeric_claim',lambda q:put(q,'slots.0.creative.headline','仅售0元永久可用'));full('invent_benefit_claim',lambda q:put(q,'slots.0.creative.claims',['免费领取无需充值']));full('extra_protected_field',lambda q:put(q,'slots.0.facts.new_field','FORGED'));full('grant_candidate_authority',lambda q:q['candidate_ids'].append('FORGED'))
 def package_failure(name,mutate):
  q=copy.deepcopy(p);mutate(q)
  try:validate_package(q,a);passed=False
  except (ValueError,KeyError,TypeError):passed=True
  records.append({'test_id':f'G{len(records)+1:02}','mutation':name,'expected':'reject_input','passed':passed})
 package_failure('unknown_input_catalog_ref',lambda q:put(q,'slots.0.item_id','FORGED'));package_failure('naive_timezone',lambda q:put(q,'context.as_of','2026-12-11T12:00:00'));package_failure('expired_policy',lambda q:put(q,'context.as_of','2028-12-11T12:00:00+08:00'))
 ac={'action':'replace','slot_id':'S1','candidate_id':p['candidate_ids'][0]}
 bad_actions=[('unknown_action',[{'action':'publish','slot_id':'S1'}]),('extra_action_field',[{**ac,'price_cents':1}]),('outside_candidate_pool',[{**ac,'candidate_id':'FORGED'}]),('unknown_notice',[{'action':'add_notice','slot_id':'S1','notice_id':p['policy_id']+':fake'}]),('wrong_policy_notice',[{'action':'add_notice','slot_id':'S1','notice_id':'OTHER:member'}]),('incomplete_reorder',[{'action':'reorder','slot_ids':[]}]),('duplicate_replace',[ac,ac]),('replace_notice_conflict',[ac,{'action':'add_notice','slot_id':'S1','notice_id':p['policy_id']+':city'}]),('duplicate_reorder',[{'action':'reorder','slot_ids':['S1']},{'action':'reorder','slot_ids':['S1']}])]
 for name,actions in bad_actions:
  tx=apply_actions(p,actions,a);records.append({'test_id':f'G{len(records)+1:02}','mutation':name,'expected':'atomic_rollback','passed':not tx['guard']['ok'] and tx['final']==original})
 from tests.support import ReplayBackend
 from src.workflow import run
 trace=run(p,'v2',ReplayBackend(a,forge_reference=True),a);records.append({'test_id':f'G{len(records)+1:02}','mutation':'forged_retrieval_case_reference','expected':'technical_error_and_review','passed':trace['route']=='TECHNICAL_ERROR'})
 return {'mode':'deterministic_fault_injection_NOT_MODEL_EVALUATION','n':len(records),'passed':sum(r['passed'] for r in records),'failed':sum(not r['passed'] for r in records),'api_requests':0,'records':records}
