"""匹配实验条件后生成方案对照；不冒称单模块因果贡献。"""
import csv
from pathlib import Path
from .contracts import read,dump
METRICS=['issue_precision','issue_recall','normal_false_positive_rate','high_risk_block_rate','raw_proposal_facts_preserved_rate','final_facts_preserved_rate','rollback_rate','human_review_rate','fresh_latency_mean_ms','reported_tokens','semantic_repair_acceptance_rate']
def compare_summaries(v1,v2):
 if v1['variant']!='v1' or v2['variant']!='v2':raise ValueError('需按V1/V2顺序选择')
 for key in ['mode','split','n','snapshot']:
  if v1[key]!=v2[key]:raise ValueError('对照条件不一致:'+key)
 metrics={}
 for key in METRICS:
  a,b=v1.get(key),v2.get(key);metrics[key]={'v1':a,'v2':b,'delta':round(b-a,6) if isinstance(a,(int,float)) and isinstance(b,(int,float)) else None}
 return {'mode':v1['mode'],'split':v1['split'],'n':v1['n'],'metrics':metrics,'model_quality_claim_allowed':v1['mode']=='live','note':'组合方案对照；原始提案任务不同、Token需同时看缓存命中、新调用和失败未知用量，不应将差值一概视为提升。'}
def compare_runs(dir1,dir2,destination):
 p1,p2=Path(dir1),Path(dir2);s1,s2=read(p1/'summary.json'),read(p2/'summary.json')
 def ids(path):
  with (path/'results.csv').open(encoding='utf-8-sig',newline='') as f:return [r['case_id'] for r in csv.DictReader(f)]
 if ids(p1)!=ids(p2):raise ValueError('两次测试case_id或顺序不一致')
 report=compare_summaries(s1,s2);destination=Path(destination);destination.mkdir(parents=True,exist_ok=True);dump(destination/'comparison.json',report)
 with (destination/'comparison.csv').open('w',encoding='utf-8-sig',newline='') as f:
  w=csv.DictWriter(f,fieldnames=['metric','v1','v2','delta']);w.writeheader();w.writerows({'metric':k,**v} for k,v in report['metrics'].items())
 return report
