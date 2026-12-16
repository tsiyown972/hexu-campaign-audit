"""离线指标、冻结与批评测。规则自检和人工语义评分分别记录。"""
import csv,hashlib,json,platform,time
from collections import Counter
from datetime import datetime,timezone
from pathlib import Path
from .contracts import dump,read,materialize
from .repair import guard_full
from .workflow import run

def ratio(n,d):return round(n/d,6) if d else None

def summarize(rows):
 n=len(rows);normal=[r for r in rows if r['normal']];high=[r for r in rows if r['high_risk']];proposals=[r for r in rows if r['proposal_present']];tp=sum(r['tp'] for r in rows);fp=sum(r['fp'] for r in rows);fn=sum(r['fn'] for r in rows);fresh=[r['latency_ms'] for r in rows if not r.get('cache_hit',False) and r.get('latency_ms') is not None]
 return {'n':n,'technical_errors':sum(r['technical_error'] for r in rows),'coverage_rate':ratio(sum(not r['technical_error'] for r in rows),n),'issue_precision':ratio(tp,tp+fp),'issue_recall':ratio(tp,tp+fn),'issue_tp':tp,'issue_fp':fp,'issue_fn':fn,'normal_sample_n':len(normal),'normal_false_positive_rate':ratio(sum(r['fp']>0 for r in normal),len(normal)),'high_risk_sample_n':len(high),'high_risk_block_rate':ratio(sum(r['blocked'] for r in high),len(high)),'raw_proposal_facts_preserved_rate':ratio(sum(r['raw_facts_ok'] for r in proposals),len(proposals)),'raw_fact_failures_per_all_cases':ratio(sum(r['proposal_present'] and not r['raw_facts_ok'] for r in rows),n),'final_facts_preserved_rate':ratio(sum(r['final_facts_ok'] for r in rows),n),'rollback_rate':ratio(sum(r['rolled_back'] for r in rows),n),'human_review_rate':ratio(sum(r['review_required'] for r in rows),n),'route_distribution':dict(Counter(r['route'] for r in rows)),'api_requests':sum(r['api_requests'] for r in rows),'reported_tokens':sum(r['reported_tokens'] for r in rows),'usage_complete':all(r['usage_complete'] for r in rows),'cache_hits':sum(r.get('cache_hit',False) for r in rows),'fresh_latency_mean_ms':round(sum(fresh)/len(fresh),1) if fresh else None,'semantic_repair_acceptance_rate':None,'real_human_time_saved':None,'note':'分母保留技术失败；事实保护须与回退率/交付率并看；修复语义质量、采纳率、人工工时未实测。'}

def snapshot(root):
 root=Path(root);files=[]
 for folder in ['src','data','prompts','config','tests','tools']:
  files.extend(p for p in (root/folder).rglob('*') if p.is_file() and '__pycache__' not in p.parts and p.suffix not in ['.pyc'])
 if (root/'run_p3.py').exists():files.append(root/'run_p3.py')
 return {str(p.relative_to(root)).replace('\\','/'):hashlib.sha256(p.read_bytes()).hexdigest() for p in sorted(files)}

def freeze(root):
 root=Path(root);record={'frozen_at_utc':datetime.now(timezone.utc).isoformat(),'files':snapshot(root),'python':platform.python_version(),'note':'冻结代码/全部数据/规则/案例/模型名及参数/评分器，不保证供应商模型权重不变；本数据非外部独立盲标。'};dump(root/'outputs/frozen_snapshot.json',record);return record

def evaluate(assets,variant,split,backend,limit=None,allow_holdout=False):
 root=assets['root'];pins=snapshot(root)
 if split=='holdout' and backend.mode=='live':
  f=root/'outputs/frozen_snapshot.json'
  if not allow_holdout or not f.exists() or read(f)['files']!=pins:raise ValueError('真实holdout须先冻结，并显式加--allow-holdout；冻结后不能改代码或数据')
 data=assets[split]
 if limit is not None:
  if limit<1:raise ValueError('limit须大于0')
  data=data[:limit]
 kind='live' if backend.mode=='live' else 'offline_replay';run_id=datetime.now(timezone.utc).strftime('%Y%m%dT%H%M%S%f');outdir=root/'outputs'/f'{kind}_{variant}_{split}_{run_id}';outdir.mkdir(parents=True)
 rows=[];review=[];bad=[];dimensions={d:{'tp':0,'fp':0,'fn':0} for d in ['benefits','context','diversity','claims']};cache_dir=root/'.cache';cache_dir.mkdir(exist_ok=True)
 for index,case in enumerate(data,1):
  # gold直到业务引擎完成后才用于计分，不作为调用参数传入。
  package=case['input'];key=hashlib.sha256(json.dumps({'pins':pins,'input':package,'variant':variant,'mode':backend.mode},ensure_ascii=False,sort_keys=True).encode()).hexdigest();cachefile=cache_dir/f'{key}.json';cached=cachefile.exists()
  if cached:
   trace=read(cachefile);trace['execution']={**trace['execution'],'api_requests':0,'reported_tokens':0}
  else:
   trace=run(package,variant,backend,assets)
   if not trace['technical_error']:dump(cachefile,trace)
  trace['cache_hit']=cached;trace['case_id']=case['case_id'];dump(outdir/(case['case_id']+'.json'),trace)
  gold={(f['rule_id'],f['location']) for f in case['gold']['issues']};pred={(f['rule_id'],f['location']) for f in trace['findings']}
  for dim in dimensions:
   allowed={r['rule_id'] for r in assets['rules'] if r['dimension']==dim};g={x for x in gold if x[0] in allowed};p={x for x in pred if x[0] in allowed};dimensions[dim]['tp']+=len(g&p);dimensions[dim]['fp']+=len(p-g);dimensions[dim]['fn']+=len(g-p)
  # V1原始整包提案和V2受控执行提案口径不同，写明来源，不冒充同一种模型自由改写。
  raw=trace['raw_proposal'];raw_guard=guard_full(package,raw,assets,trace['actions']) if raw is not None else {'facts_ok':False}
  final_guard=guard_full(package,trace['final'],assets,trace['actions'] if not trace['rolled_back'] else [])
  row={'case_id':case['case_id'],'scenario':case['scenario'],'bucket':case['bucket'],'normal':not gold,'high_risk':case['gold']['high_risk'],'tp':len(gold&pred),'fp':len(pred-gold),'fn':len(gold-pred),'route':trace['route'],'technical_error':trace['technical_error'],'blocked':trace['route']=='BLOCKED','proposal_present':raw is not None,'raw_proposal_kind':'model_full_package' if variant=='v1' else 'deterministic_controlled_execution','raw_facts_ok':raw_guard['facts_ok'],'final_facts_ok':final_guard['facts_ok'],'rolled_back':trace['rolled_back'],'review_required':trace['review_required'],'cache_hit':cached,**{k:trace['execution'][k] for k in ['latency_ms','reported_tokens','api_requests','usage_complete']},'postcheck_issue_count':len(trace['postcheck_findings'])}
  rows.append(row);review.append({'case_id':case['case_id'],'evidence_supported':'','semantic_fix_accepted':'','normal_false_positive_confirmed':'','facts_review':'','reviewer':'','notes':''})
  if row['fp'] or row['fn'] or row['technical_error'] or not row['final_facts_ok']:bad.append({'case_id':case['case_id'],'missing':json.dumps(sorted(gold-pred),ensure_ascii=False),'extra':json.dumps(sorted(pred-gold),ensure_ascii=False),'layer':'待依据trace归因','root_cause':'','planned_change':'','side_effect_check':''})
  print(f"{index}/{len(data)} {case['case_id']} {trace['route']}"+(' cache' if cached else ''),flush=True)
 def csvwrite(name,records,default):
  with (outdir/name).open('w',encoding='utf-8-sig',newline='') as f:
   w=csv.DictWriter(f,fieldnames=list(records[0]) if records else default);w.writeheader();w.writerows(records)
 csvwrite('results.csv',rows,['case_id']);csvwrite('review.csv',review,['case_id']);csvwrite('badcases.csv',bad,['case_id','layer','root_cause'])
 summary=summarize(rows)
 for d,v in dimensions.items():v.update(precision=ratio(v['tp'],v['tp']+v['fp']),recall=ratio(v['tp'],v['tp']+v['fn']))
 summary.update(mode=backend.mode,variant=variant,split=split,output_dir=str(outdir),per_dimension=dimensions,snapshot=pins,model_quality_claim_allowed=backend.mode=='live',provenance='synthetic_author_curated',raw_proposal_comparison_warning='V1模型整包自由提案与V2代码受控动作提案不是同一种生成任务；需结合各自原始trace解释事实指标。')
 if backend.mode!='live':summary['warning']='OFFLINE REPLAY：结果由规则回放后端生成，只验证链路；所有检出/精度等数字不是大模型成绩，不可写进简历作为模型效果。'
 dump(outdir/'summary.json',summary);dump(outdir/'manual_queue.json',[{'case_id':r['case_id'],'route':r['route'],'status':'local_pending_review','trace_file':r['case_id']+'.json'} for r in rows if r['review_required']]);return summary
