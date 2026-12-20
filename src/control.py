"""修复动作逐个试算，未证实收益时保留原活动。"""
from .checks import deterministic_findings
from .contracts import materialize
from .repair import apply_actions
import unicodedata
def name(f):
 return ''.join(unicodedata.normalize('NFKC',f['product_name']).casefold().split())
def why(p,act,a):
 facts=lambda k:a['catalog'][k]['facts']
 new=facts(act['candidate_id'])
 others=[facts(s['item_id']) for s in p['slots'] if s['slot_id']!=act['slot_id']]
 if any(name(f)==name(new) for f in others):return '与其他位置商品同名，需核对是否重复曝光'
 old=next(facts(s['item_id']) for s in p['slots'] if s['slot_id']==act['slot_id'])
 if (name(old),old['fulfillment'],old['category'])!=(name(new),new['fulfillment'],new['category']):
  return '商品用途无法确认，保留原商品并转人工'
 return ''
def grouped(rows):
 groups={}
 for f in rows:
  rid=f['rule_id']
  family=next((label for label,ids in [('内容重复',{'R19','R20','R22'}),('履约时间',{'R10','R14','R41'}),('优惠门槛',{'R32','R38'})] if rid in ids),rid)
  groups.setdefault((f['location'],family),[]).append(rid)
 return [dict(location=k[0],topic=k[1],rules=v) for k,v in groups.items()]
def select_actions(p,plans,a):
 def risks(q):return {(f['rule_id'],f['location']) for f in deterministic_findings(q,a)}
 current=materialize(p,a);kept=[];skipped=[]
 for act in plans:
  reason=why(current,act,a) if act['action']=='replace' else ''
  if not reason:
   trial=apply_actions(p,kept+[act],a)
   if not trial['guard']['ok']:reason='试算未通过事实校验'
   elif not risks(trial['final']) < risks(current):reason='未减少规则风险或引入新风险'
   else:kept.append(act);current=trial['final']
  if reason:skipped.append(dict(action=act,reason=reason))
 return kept,skipped
