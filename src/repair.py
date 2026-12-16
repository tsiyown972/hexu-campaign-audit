"""受控动作事务与事实锁。模型不得提交替换商品的字段值。"""
import copy,re
from .contracts import materialize,candidates_for

def guard_full(original,proposed,a,authorized_actions=None):
 errors=[];facts=[];base=materialize(original,a);actions=authorized_actions or []
 replacements={x['slot_id']:x['candidate_id'] for x in actions if x['action']=='replace'}
 notices={}
 for x in actions:
  if x['action']=='add_notice':notices.setdefault(x['slot_id'],[]).append(x['notice_id'])
 if not isinstance(proposed,dict) or set(proposed)!=set(base):return {'ok':False,'facts_ok':False,'errors':['整包结构非法'],'fact_errors':['整包结构非法']}
 for k in ['campaign_id','policy_id','context','candidate_ids']:
  if proposed.get(k)!=base[k]:facts.append('受保护活动字段被修改:'+k)
 old={s['slot_id']:s for s in base['slots']}
 try:
  slots=proposed['slots'];ids=[s['slot_id'] for s in slots]
  if len(ids)!=len(set(ids)) or set(ids)!=set(old):raise ValueError('槽位缺失、增加或重复')
  if ids!=[s['slot_id'] for s in base['slots']] and not any(x['action']=='reorder' for x in actions):raise ValueError('未经授权重排')
  for s in slots:
   sid=s['slot_id'];expected=copy.deepcopy(old[sid])
   if sid in replacements:
    item=replacements[sid]
    if item not in candidates_for(original,a):raise ValueError('替换候选不适用')
    if a['catalog'][item]['facts']['category']!=old[sid]['facts']['category']:raise ValueError('禁止跨品类替换')
    row=a['catalog'][item];expected={'slot_id':sid,'item_id':item,'facts':copy.deepcopy(row['facts']),'creative':copy.deepcopy(row['approved_creative'])}
   if set(s)!=set(expected):facts.append(sid+':记录结构或受保护字段变更');continue
   if s['item_id']!=expected['item_id'] or s['facts']!=expected['facts']:facts.append(sid+':ID、金额、日期或目录事实被改动')
   expected['creative']['notices']+=notices.get(sid,[])
   if not isinstance(s['creative'],dict):raise ValueError('文案必须是对象')
   if s['creative']!=expected['creative']:
    errors.append(sid+':自由文案改写未经授权，需人工核实')
    before=json_numbers(expected['creative']);after=json_numbers(s['creative'])
    if before!=after:facts.append(sid+':展示数字或数值承诺被改动')
    for key in ['claim_stack','claim_scope','claim_available','claim_refund','disclosed','claims']:
     if s['creative'].get(key)!=expected['creative'].get(key):facts.append(sid+':商业声明字段被改动:'+key)
 except (KeyError,TypeError,ValueError) as e:facts.append(str(e))
 errors+=facts
 return {'ok':not errors,'facts_ok':not facts,'errors':errors,'fact_errors':facts}

def json_numbers(obj):
 import json
 return sorted(re.findall(r'\d+(?:\.\d+)?',json.dumps(obj,ensure_ascii=False,sort_keys=True)))

def validate_actions(p,actions,a):
 if not isinstance(actions,list) or len(actions)>20:raise ValueError('动作列表非法')
 slots={s['slot_id']:s for s in p['slots']};used=set();reordered=False
 for ac in actions:
  if not isinstance(ac,dict):raise ValueError('动作非对象')
  action=ac.get('action')
  if action=='reorder':
   if set(ac)!={'action','slot_ids'} or reordered:raise ValueError('重排结构或次数非法')
   ids=ac['slot_ids']
   if not isinstance(ids,list) or len(ids)!=len(slots) or len(set(ids))!=len(ids) or set(ids)!=set(slots):raise ValueError('重排必须是全部槽位的完整排列')
   reordered=True;continue
  if action not in ['replace','add_notice']:raise ValueError('禁止动作')
  fields={'action','slot_id','candidate_id' if action=='replace' else 'notice_id'}
  if set(ac)!=fields or ac['slot_id'] not in slots:raise ValueError('动作字段/定位非法')
  sid=ac['slot_id'];tag=(action,sid,ac.get('notice_id'))
  if tag in used:raise ValueError('重复动作')
  used.add(tag)
  if action=='replace':
   if ac['candidate_id'] not in candidates_for(p,a):raise ValueError('非授权/不适用候选')
  else:
   if not isinstance(ac['notice_id'],str) or not ac['notice_id'].startswith(p['policy_id']+':'):raise ValueError('notice政策不匹配')
   key=ac['notice_id'].split(':')[-1];policy=a['policies'][p['policy_id']]
   if key not in policy['notice_templates']:raise ValueError('未知notice')
   f=a['catalog'][slots[sid]['item_id']]['facts']
   checks={'member':f['coupon']['member_required'],'prepay':f['prepay_cents']>0,'threshold':f['coupon']['threshold_cents']>0,'invites':f['invite_count']>0,'scope':f['scope']!='all','city':f['city'] not in ['all','unknown']}
   if not checks[key]:raise ValueError('notice不适用于该权益')
 # 同槽替换后再补旧商品的条件提示容易形成错误绑定，整组拒绝。
 if any(ac['action']=='add_notice' and any(b['action']=='replace' and b['slot_id']==ac['slot_id'] for b in actions) for ac in actions):raise ValueError('同槽替换与旧商品notice冲突')
 return actions

def apply_actions(p,actions,a):
 original=materialize(p,a)
 try:
  validate_actions(p,actions,a);result=copy.deepcopy(original)
  for ac in actions:
   if ac['action']=='reorder':
    lookup={s['slot_id']:s for s in result['slots']};result['slots']=[lookup[x] for x in ac['slot_ids']]
   elif ac['action']=='replace':
    s=next(s for s in result['slots'] if s['slot_id']==ac['slot_id']);item=ac['candidate_id'];row=a['catalog'][item]
    s.update(item_id=item,facts=copy.deepcopy(row['facts']),creative=copy.deepcopy(row['approved_creative']))
   else:next(s for s in result['slots'] if s['slot_id']==ac['slot_id'])['creative']['notices'].append(ac['notice_id'])
  guard=guard_full(p,result,a,actions)
  return {'final':result if guard['ok'] else original,'guard':guard,'rolled_back':not guard['ok']}
 except (ValueError,KeyError,TypeError) as e:
  return {'final':original,'guard':{'ok':False,'facts_ok':False,'errors':[str(e)],'fact_errors':[]},'rolled_back':True}

def plan_actions(p,findings,a):
 """确定性仲裁：强风险优先；高风险不通过替换掩盖人工责任。"""
 priorities={'P0':0,'P1':1,'P2':2,'P3':3};ordered=sorted(findings,key=lambda f:(priorities[f['priority']],f['rule_id'],f['location']))
 if any(f['human_required'] for f in ordered):return []
 pool=candidates_for(p,a);actions=[];replaced=set();noted=set();used={s['item_id'] for s in p['slots']}
 by_slot={s['slot_id']:a['catalog'][s['item_id']]['facts'] for s in p['slots']}
 for f in ordered:
  sid=f['location'];rid=f['rule_id']
  if sid=='campaign':continue
  if sid in replaced:continue
  key={'R08':'member','R32':'prepay','R38':'threshold'}.get(rid)
  # 明显“零门槛”或“单件直用”矛盾不能靠加说明洗掉，采用整条已审批替换。
  if key and rid=='R08':
   if (sid,key) not in noted:actions.append({'action':'add_notice','slot_id':sid,'notice_id':p['policy_id']+':'+key});noted.add((sid,key))
  elif pool:
   base=by_slot[sid]
   choices=[i for i in pool if i not in used and a['catalog'][i]['facts']['category']==base['category']]
   if not choices:continue
   item=min(choices,key=lambda i:(abs(a['catalog'][i]['facts']['price_cents']-base['price_cents']),i))
   used.add(item)
   actions=[x for x in actions if not(x.get('slot_id')==sid and x['action']=='add_notice')]
   actions.append({'action':'replace','slot_id':sid,'candidate_id':item});replaced.add(sid)
 if any(f['location']=='campaign' for f in ordered) and len(p['slots'])>=3:
  # 仅尝试打散；列表完全同质时不会伪称换序已解决，后置复检仍保留问题。
  ids=[s['slot_id'] for s in p['slots']];actions.append({'action':'reorder','slot_ids':ids[::2]+ids[1::2]})
 return actions

def render(p,a):
 blocks=[]
 for s in p['slots']:
  f=s['facts'];c=s['creative'];notice=[]
  for n in c['notices']:
   key=n.split(':')[-1];v={'member':'本权益需会员资格','prepay':f"需预付{f['prepay_cents']/100:.2f}元",'threshold':f"满{f['coupon']['threshold_cents']/100:.2f}元可用",'city':f"履约城市：{f['city']}",'scope':f"适用范围：{f['scope']}",'invites':f"需邀请{f['invite_count']}人"}[key];notice.append(v)
  blocks.append({'slot_id':s['slot_id'],'item_id':s['item_id'],'headline':c['headline'],'price':f"{f['price_cents']/100:.2f}元",'coupon':f"券额{f['coupon']['value_cents']/100:.2f}元；门槛{f['coupon']['threshold_cents']/100:.2f}元",'validity':[f['start_at'],f['end_at']],'notices':notice})
 return blocks
