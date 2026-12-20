"""业务输入合同与目录信任根；评测gold不进入此模块的运行接口。"""
import copy,json,math
from datetime import datetime
from pathlib import Path
DIMENSIONS=('benefits','context','diversity','claims')
ROOT=Path(__file__).resolve().parents[1]
def read(path):return json.loads(Path(path).read_text(encoding='utf-8-sig'))
def dump(path,value):
 p=Path(path);p.parent.mkdir(parents=True,exist_ok=True);tmp=p.with_suffix(p.suffix+'.tmp');tmp.write_text(json.dumps(value,ensure_ascii=False,indent=2,allow_nan=False)+'\n',encoding='utf-8');tmp.replace(p)
def load_assets(root=ROOT):
 root=Path(root)
 return {'root':root,'rules':read(root/'data/rules.json'),'cases':read(root/'data/cases.json'),'catalog':read(root/'data/catalog.json'),'policies':read(root/'data/policies.json'),'dev':read(root/'data/eval_dev.json'),'holdout':read(root/'data/eval_holdout.json')}
def instant(text):
 d=datetime.fromisoformat(text)
 if d.tzinfo is None:raise ValueError('时间必须包含时区')
 return d

def validate_package(p,a):
 if not isinstance(p,dict) or set(p)!={'campaign_id','policy_id','context','slots','candidate_ids'}:raise ValueError('活动包字段不合法')
 if not isinstance(p['campaign_id'],str) or not p['campaign_id']:raise ValueError('campaign_id非法')
 if p['policy_id'] not in a['policies']:raise ValueError('未知可信政策')
 ctx=p['context'];instant(ctx['as_of']);policy=a['policies'][p['policy_id']]
 if p['campaign_id'] not in policy['allowed_campaigns']:raise ValueError('政策未获本活动授权')
 if not instant(policy['valid_from'])<=instant(ctx['as_of'])<instant(policy['valid_to']):raise ValueError('政策不在有效期')
 if not isinstance(p['slots'],list) or not 1<=len(p['slots'])<=12:raise ValueError('槽位数须为1到12')
 seen=set()
 for slot in p['slots']:
  if set(slot)!={'slot_id','item_id','creative'}:raise ValueError('slot字段非法')
  if slot['slot_id'] in seen:raise ValueError('重复slot_id')
  seen.add(slot['slot_id']);validate_item(slot['item_id'],p,a)
  cr=slot['creative']
  if not isinstance(cr,dict) or not isinstance(cr.get('headline'),str) or not isinstance(cr.get('claims'),list):raise ValueError('文案结构不合法')
  if not isinstance(cr.get('notices'),list) or cr['notices']!=a['catalog'][slot['item_id']]['approved_creative']['notices']:raise ValueError('输入notice未经目录授权；新增说明须走受控动作')
 if not isinstance(p['candidate_ids'],list) or len(set(p['candidate_ids']))!=len(p['candidate_ids']):raise ValueError('候选池结构不合法')
 for item in p['candidate_ids']:validate_item(item,p,a)
 return p

def validate_item(item,p,a):
 if item not in a['catalog']:raise ValueError('未知商品ID')
 f=a['catalog'][item]['facts']
 if p['campaign_id'] not in f['allowed_campaigns']:raise ValueError('商品未获本活动授权')
 for key in ['price_cents','reference_price_cents','stock','prepay_cents','invite_count','discount_bps']:
  if type(f[key]) is not int or f[key]<0:raise ValueError('目录数值非法')
 for key in ['value_cents','threshold_cents']:
  if type(f['coupon'][key]) is not int or f['coupon'][key]<0:raise ValueError('券数值非法')
 if instant(f['start_at'])>=instant(f['end_at']):raise ValueError('目录时间窗口非法')
 return f

def materialize(p,a):
 validate_package(p,a);q=copy.deepcopy(p)
 for s in q['slots']:s['facts']=copy.deepcopy(a['catalog'][s['item_id']]['facts'])
 return q

def candidates_for(p,a):
 rows=[]
 for item in p['candidate_ids']:
  f=validate_item(item,p,a);ctx=p['context'];now=instant(ctx['as_of'])
  if f['stock']<=0 or not instant(f['start_at'])<=now<instant(f['end_at']):continue
  if f['city'] not in [ctx['city'],'all'] or f['audience'] not in ['all',ctx['audience']]:continue
  if ctx['mode']=='topic' and ctx.get('topic') and f['category']!=ctx['topic']:continue
  if ctx['immediate'] and f['lead_hours']>ctx['max_lead_hours']:continue
  rows.append(item)
 return rows

def validate_finding(f,dimension,package,a,retrieved):
 keys={'rule_id','location','confidence','evidence','case_refs','explanation'}
 if not isinstance(f,dict) or set(f)!=keys:raise ValueError('finding字段不合法')
 rules={r['rule_id']:r for r in a['rules']};r=rules.get(f['rule_id'])
 if r is None or (dimension!='all' and r['dimension']!=dimension):raise ValueError('规则不属于本分支')
 import re
 f=copy.deepcopy(f)
 ev=f.get('evidence')
 if isinstance(ev,dict) and isinstance(ev.get('path'),str):
  def canonical(s):return re.sub(r'\[(0|[1-9][0-9]*)\]',r'.\1',s)
  path=ev['path']=canonical(ev['path'])
  if path.startswith('slots.'):
   m=re.fullmatch(r'slots\.(0|[1-9][0-9]{0,7})(?:\..+)?',path)
   if not m or int(m[1])>=len(package['slots']):raise ValueError('证据槽位不存在')
   sid=package['slots'][int(m[1])]['slot_id']
   if isinstance(f['location'],str) and canonical(f['location'])==path:f['location']=sid
   if f['location'] not in ('campaign',sid):raise ValueError('location须与证据所指slot_id一致')
 if f['location'] not in ['campaign']+[s['slot_id'] for s in package['slots']]:raise ValueError('定位不存在')
 if type(f['confidence']) not in [int,float] or not math.isfinite(f['confidence']) or not 0<=f['confidence']<=1:raise ValueError('置信度非法')
 if not isinstance(f['case_refs'],list) or not set(f['case_refs'])<={x['case_id'] for x in retrieved}:raise ValueError('案例引用非本次检索结果')
 ev=f['evidence']
 if not isinstance(ev,dict) or set(ev)!={'path','value'} or not isinstance(ev.get('path'),str) or not ev['path']:raise ValueError('缺少合法输入字段证据路径')
 value=package
 try:
  for part in ev['path'].split('.'):
   value=value[int(part)] if isinstance(value,list) else value[part]
 except (KeyError,IndexError,ValueError,TypeError):raise ValueError('证据路径不存在')
 if type(value)!=type(ev['value']) or value!=ev['value']:raise ValueError('证据内容与输入不一致')
 if not isinstance(f['explanation'],str) or not f['explanation'].strip():raise ValueError('缺少问题解释')
 return {**copy.deepcopy(f),'dimension':r['dimension'],'priority':r['priority'],'human_required':r['human_required'],'origin':'model'}
