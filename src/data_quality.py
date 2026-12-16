"""数据结构、重复与分层审计；显式分组隔离不是语义独立性的证明。"""
import hashlib,json
from collections import Counter
from difflib import SequenceMatcher
from .contracts import validate_package,DIMENSIONS

def audit(assets):
 errors=[];d=assets['dev'];h=assets['holdout'];rules=assets['rules'];cases=assets['cases']
 if [len(rules),len(cases),len(d),len(h)]!=[48,72,120,80]:errors.append('数据规模不符合manifest')
 if len({r['rule_id'] for r in rules})!=48:errors.append('规则ID重复')
 if len({c['case_id'] for c in cases})!=72:errors.append('案例ID重复')
 rulemap={r['rule_id']:r for r in rules}
 for c in cases:
  if c['label'] not in ['clean','issue'] or any(r not in rulemap or rulemap[r]['dimension']!=c['dimension'] for r in c['rule_ids']):errors.append('案例标签/规则维度不符:'+c['case_id'])
 if {x['scenario_family'] for x in d}&{x['scenario_family'] for x in h}:errors.append('dev与holdout显式家族重叠')
 if {x['scenario_family'] for x in cases}&{x['scenario_family'] for x in h}:errors.append('案例与holdout显式家族重叠')
 for x in d+h:
  try:validate_package(x['input'],assets)
  except (KeyError,TypeError,ValueError) as e:errors.append(x['case_id']+':'+str(e))
  for g in x['gold']['issues']:
   if g['rule_id'] not in rulemap or rulemap[g['rule_id']]['dimension']!=g['dimension']:errors.append('gold引用错误:'+x['case_id'])
 # 去除ID和数值后的同机制重复不能冒称完全独立holdout。
 devsc={x['scenario'] for x in d};heldsc={x['scenario'] for x in h};overlap=sorted(devsc&heldsc)
 # 对可读业务描述和文案做近重复核查，显式暴露合成构造相似性。
 def sketch(x):
  return x['description']+' '+ ' '.join(z['creative']['headline']+' '+' '.join(z['creative']['claims']) for z in x['input']['slots'])
 def grams(t):return {t[i:i+2] for i in range(max(1,len(t)-1))}
 left=[(x['case_id'],grams(sketch(x))) for x in d];right=[(x['case_id'],grams(sketch(x))) for x in h];near=[]
 for i,g1 in left:
  for j,g2 in right:
   score=len(g1&g2)/len(g1|g2) if g1|g2 else 0
   if score>=.85:near.append({'dev_id':i,'holdout_id':j,'jaccard':round(score,4)})
 exact=Counter(json.dumps(x['input'],ensure_ascii=False,sort_keys=True) for x in d+h)
 return {'status':'pass' if not errors else 'fail','errors':errors,'counts':{'rules':len(rules),'cases':len(cases),'dev':len(d),'holdout':len(h),'catalog':len(assets['catalog']),'policies':len(assets['policies'])},'rules_per_dimension':dict(Counter(r['dimension'] for r in rules)),'cases_per_dimension':dict(Counter(c['dimension'] for c in cases)),'label_counts':dict(Counter(c['label'] for c in cases)),'buckets':{s:dict(Counter(x['bucket'] for x in rows)) for s,rows in [('dev',d),('holdout',h)]},'near_duplicate_pairs_ge_0_85':len(near),'near_duplicate_examples':near[:20],'near_duplicate_interpretation':'相似阈值是人工复核线索，既不证明抄题，也不证明语义独立；当前保留用户原始基准映射，正式简历需说明合成数据限制。','exact_input_duplicates':sum(v-1 for v in exact.values() if v>1),'shared_error_mechanisms_across_splits':overlap,'warning':'显式投放场景家族已隔离，但分区共享规则和部分构造机制。合成holdout不能代表独立真实流量泛化；应增补外部人工样本。','api_calls':0}
