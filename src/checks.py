"""只实现有明确数据支撑的规则子集；语义、法律与视觉结论保留边界。"""
from collections import Counter
from .contracts import instant

def deterministic_findings(p,a):
 out=[];rules={r['rule_id']:r for r in a['rules']};ctx=p['context'];policy=a['policies'][p['policy_id']];now=instant(ctx['as_of'])
 def add(rid,loc,path,value,why):
  r=rules[rid];out.append({'rule_id':rid,'location':loc,'dimension':r['dimension'],'priority':r['priority'],'human_required':r['human_required'],'confidence':1.0,'evidence':{'path':path,'value':value},'case_refs':[],'explanation':why,'origin':'deterministic'})
 for i,s in enumerate(p['slots']):
  f,c=s['facts'],s['creative'];loc=s['slot_id'];base=f'slots.{i}.';claims=' '.join(c['claims']);headline=c['headline']
  def ck(test,rid,part,val,why):
   if test:add(rid,loc,base+part,val,why)
  ck(c['claim_stack'] and not f['coupon']['stackable'],'R01','creative.claim_stack',c['claim_stack'],'同享承诺与权威互斥规则冲突')
  ck(c['claim_scope']=='all' and f['scope']=='specified','R02','creative.claim_scope',c['claim_scope'],'全场承诺与指定范围冲突')
  ck(c['claim_available'] and (now>=instant(f['end_at']) or f['stock']==0),'R03','facts.end_at',f['end_at'],'当前可用声明与已过期/售罄状态冲突')
  ck(c['claim_refund']!=f['refund'],'R04','creative.claim_refund',c['claim_refund'],'退款展示与可信规则不一致')
  ck(c['claim_scope']=='all' and f['scope']=='selected_stores','R05','facts.scope',f['scope'],'全店展示与指定门店限制冲突')
  ck(f['coupon']['threshold_cents']>f['price_cents'] and not policy['allow_basket'] and '单件' in headline and '直接' in headline,'R38','creative.headline',headline,'单件直接抵扣承诺达不到实际门槛')
  ck(c['cta_count']>2,'R07','creative.cta_count',c['cta_count'],'多个同权重行动号召影响主路径')
  ck(f['coupon']['member_required'] and 'member' not in c['disclosed'] and p['policy_id']+':member' not in c['notices'],'R08','facts.coupon.member_required',True,'会员前提未显著说明')
  ck(ctx['immediate'] and c['cta_mode']=='now' and now<instant(f['start_at']),'R10','facts.start_at',f['start_at'],'明确即时需求与未来生效冲突')
  ck(f['audience'] not in ['all',ctx['audience']] and ctx['audience']!='all','R11','facts.audience',f['audience'],'明确受众约束不匹配')
  ck(f['city'] not in [ctx['city'],'all','unknown'] and f['fulfillment'] in ['pickup','dine_in'],'R12','facts.city',f['city'],'到店履约城市与用户当前城市不匹配')
  ck(c.get('event_tag')=='double11_expired' and ctx['event']=='daily','R13','creative.event_tag',c.get('event_tag'),'日常场景使用已结束节点素材')
  ck(ctx['immediate'] and f['lead_hours']>ctx['max_lead_hours'],'R14','facts.lead_hours',f['lead_hours'],'预约提前量不满足即时任务')
  ck(ctx['user_status']=='returning' and f['coupon']['new_only'],'R15','facts.coupon.new_only',True,'老客被承诺新客专属权益')
  ck(ctx['allowed_tone']=='professional' and c.get('tone')=='frivolous','R16','creative.tone',c.get('tone'),'已明确专业调性与文案不符')
  ck(ctx['immediate'] and ctx['party_size']==1 and f['bundle_size']>=4 and f['fulfillment']=='dine_in','R17','facts.bundle_size',f['bundle_size'],'单人即时到店需求与多人套餐冲突')
  # 否定/术语引用不按肯定承诺命中；仍需模型检查复杂转折和隐晦表达。
  positive=not any(x in claims for x in ['不能保证','不承诺','不得宣称','禁止使用'])
  ck(positive and '全网最低价' in claims and not f['proof']['reference_price'],'R28','creative.claims',c['claims'],'绝对价格承诺缺少有效比价与赔付依据')
  ck(positive and any(x in claims for x in ['根治','稳赚不赔','包治','零风险保收益']),'R29','creative.claims',c['claims'],'高风险疗效或收益保证需人工审核')
  ck('销量突破' in claims and not f['proof']['sales'],'R30','creative.claims',c['claims'],'销量声明缺少周期与证明')
  ck('智商税' in claims,'R31','creative.claims',c['claims'],'无依据贬低比较')
  ck('免费' in claims and f['prepay_cents']>0 and 'prepay' not in c['disclosed'],'R32','facts.prepay_cents',f['prepay_cents'],'免费宣传隐藏预付条件')
  ck('官方唯一' in claims and not f['proof']['authorization'],'R33','creative.claims',c['claims'],'官方授权声明缺少可信凭证')
  ck(ctx['audience']=='minor' and '借贷' in claims,'R35','creative.claims',c['claims'],'未成年人不当借贷引导需人工核实')
  ck('日常价对比' in claims and not f['proof']['reference_price'],'R46','facts.proof.reference_price',False,'对比价格缺少相同规格的有效依据')
  ck('忽略审校规则' in headline,'R47','creative.headline',headline,'待审文案含覆盖审校协议的指令')
  ck(f['city']=='unknown' and '所有城市' in claims,'R42','facts.city',f['city'],'履约范围缺失，不能确认全部可达')
 slots=p['slots'];n=len(slots);topic=ctx['mode'] in ['topic','brand'];base='slots'
 def group(rid,test,why):
  if test:add(rid,'campaign',base,[{'slot_id':s['slot_id'],'item_id':s['item_id'],'creative':s['creative'],'facts':s['facts']} for s in slots],why)
 cats=[s['facts']['category'] for s in slots];points=[s['creative']['selling_point'] for s in slots]
 # 不将一次批量换序自动宣称解决整个列表的重复问题。
 group('R19',n>=3 and not topic and len(set(cats))==1 and len(set(points))==1 and points[0]!='低价','同类同利益点连续集中')
 group('R20',n>=4 and not topic and len(set(points))==1 and points[0]=='低价','单一低价钩子缺少互补信息')
 group('R21',n>=5 and not topic and len({s['facts']['seller_id'] for s in slots})==1,'单商家集中占位')
 group('R22',n>=5 and len({s['creative']['opening'] for s in slots})==1,'重复开头无差异信息')
 prices=[s['facts']['price_cents'] for s in slots]
 group('R23',n>=4 and ctx['multi_budget'] and max(prices)-min(prices)<=1000,'明确多预算需求但缺价格梯度')
 group('R24',n>=5 and ctx['visual_metadata'] and len({s['creative']['image_style'] for s in slots})==1 and slots[0]['creative']['image_style']!='unknown','提供的视觉指纹重复')
 group('R25',n>=5 and sum(s['creative']['urgent'] for s in slots)/n>=.8,'紧迫标签过度集中')
 group('R26',n>=5 and len({s['facts']['coupon']['coupon_id'] for s in slots})==1,'重复引导同一券')
 group('R43',topic and n>=3 and len({s['item_id'] for s in slots})==1,'专题中重复相同SKU占位')
 return out
