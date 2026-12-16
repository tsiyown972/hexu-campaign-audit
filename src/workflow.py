"""V1单Prompt与V2四分支+RAG；模型函数不接收任何gold。"""
import copy,json,time
from .control import select_actions,grouped
from concurrent.futures import ThreadPoolExecutor,as_completed
from .contracts import DIMENSIONS,ROOT,materialize,validate_finding,read,candidates_for
from .checks import deterministic_findings
from .repair import apply_actions,guard_full,plan_actions,render,validate_actions
from .retrieval import CaseRetriever

def merge_findings(rows):
 out={}
 for f in rows:
  k=(f['rule_id'],f['location'])
  if k not in out or f['origin']=='deterministic':out[k]=f
 return sorted(out.values(),key=lambda x:({'P0':0,'P1':1,'P2':2,'P3':3}[x['priority']],x['rule_id'],x['location']))

def run(package,variant,backend,assets):
 started=time.perf_counter();root=assets['root'];cfg=read(root/'config/runtime.json');original=materialize(package,assets)
 if variant not in ['v1','v2']:raise ValueError('variant非法')
 retriever=CaseRetriever(assets['cases']);detectors={};failures=[];all_findings=[];raw_proposal=None
 def task(dim):
  rules=[r for r in assets['rules'] if dim=='all' or r['dimension']==dim]
  hits=[] if dim=='all' else retriever.search(dim,json.dumps(original,ensure_ascii=False),cfg['retrieval_top_k'])
  system=(root/'prompts'/('baseline.txt' if dim=='all' else 'detector.txt')).read_text(encoding='utf-8')
  payload={'dimension':dim,'rules':rules,'package':original,'policy':assets['policies'][package['policy_id']],'retrieved_cases':hits,'approved_candidates':{i:assets['catalog'][i] for i in candidates_for(package,assets)}}
  if dim=='all':
   payload['package']=payload.pop('package')
  events=[];last=None;normalized=[]
  for attempt in range(cfg['max_attempts']):
   response=backend.call(dim,payload,system);events.append({k:v for k,v in response.items() if k not in ['value','raw']});last=response.get('value')
   try:
    if response.get('error'):raise ValueError(response['error'])
    expected={'findings','rewritten_package' if dim=='all' else 'suggested_actions'}
    if not isinstance(last,dict):raise ValueError('只返回一个JSON对象')
    if set(last)!=expected:raise ValueError('顶层多余字段 '+str(sorted(set(last)-expected))+'，缺失字段 '+str(sorted(expected-set(last))))
    if not isinstance(last['findings'],list):raise ValueError('findings必须为数组')
    normalized=[validate_finding(f,dim,original,assets,hits) for f in last['findings']]
    if dim!='all':validate_actions(package,last['suggested_actions'],assets)
    return {'status':'ok','findings':normalized,'raw_value':last,'retrieval':[{'case_id':h['case_id'],'score':h['score'],'label':h['label']} for h in hits],'events':events}
   except (ValueError,KeyError,TypeError) as e:
    events[-1]['validation_error']=str(e)
    if response.get('raw'):events[-1]['raw_response_excerpt']=str(response['raw'])[:2000]
    feedback=str(e)
    if response.get('json_error'):
     j=response['json_error']
     feedback+=f" at offset {j['offset']} ({j['message']})"
    if dim=='all':
     feedback+='。重新输出完整合法JSON，仅保留findings与rewritten_package。只复制或修订package内部，勿输出参考资料。'
    payload={'validation_feedback':feedback,**payload}
    # 网络/鉴权错误不自动重试，避免隐藏成本；只重试一次结构或引用失败。
    if response.get('error') not in [None,'INVALID_JSON','TRUNCATED_OUTPUT']:break
  return {'status':'error','findings':[],'raw_value':last,'retrieval':[{'case_id':h['case_id'],'score':h['score'],'label':h['label']} for h in hits],'events':events}
 if variant=='v1':detectors['all']=task('all')
 else:
  with ThreadPoolExecutor(max_workers=cfg['max_workers']) as executor:
   future={executor.submit(task,d):d for d in DIMENSIONS}
   for f in as_completed(future):
    d=future[f]
    try:detectors[d]=f.result()
    except Exception as e:detectors[d]={'status':'error','findings':[],'events':[{'error':type(e).__name__,'api_requests':0,'reported_tokens':0,'usage_complete':False}],'raw_value':None,'retrieval':[]}
 for dim,det in detectors.items():
  if det['status']!='ok':failures.append(dim)
  all_findings.extend(det['findings'])
 # V1检出基线不混入规则引擎；V2明确记录模型与规则贡献。
 hard=deterministic_findings(original,assets) if variant=='v2' else []
 findings=merge_findings(all_findings+hard);actions=[];skipped=[]
 if variant=='v1':
  raw_value=detectors['all'].get('raw_value');raw_proposal=raw_value.get('rewritten_package') if isinstance(raw_value,dict) else None
  guard=guard_full(package,raw_proposal,assets) if raw_proposal is not None else {'ok':False,'facts_ok':False,'errors':['无有效提案'],'fact_errors':[]}
  final=raw_proposal if guard['ok'] else original;rolled_back=not guard['ok'];changed=final!=original
 else:
  actions,skipped=select_actions(package,[] if failures else plan_actions(package,findings,assets),assets)
  # 模型动作是建议，单独留档；本版执行器仅执行按优先级生成并校验过的动作。
  tx=apply_actions(package,actions,assets);guard=tx['guard'];final=tx['final'];rolled_back=tx['rolled_back'];raw_proposal=copy.deepcopy(final);changed=bool(actions) and final!=original
 residual=deterministic_findings(final,assets)
 confirmed_high=any(x['human_required'] for x in merge_findings(findings+residual))
 semantic_pending=any(f['origin']=='model' and (f['rule_id'],f['location']) not in {(x['rule_id'],x['location']) for x in hard} for f in findings)
 low=any(f['confidence']<cfg['uncalibrated_confidence_review_below'] for f in findings if f['origin']=='model')
 if confirmed_high:route='BLOCKED'
 elif failures:route='TECHNICAL_ERROR'
 elif skipped or not guard['ok'] or residual or semantic_pending or low:route='HUMAN_REVIEW'
 elif changed:route='REPAIRED_PENDING_REVIEW'
 elif findings:route='HUMAN_REVIEW'
 else:route='PASS'
 events=[e for d in detectors.values() for e in d['events']]
 return {'review_groups':grouped(findings),'skipped':skipped,'campaign_id':package['campaign_id'],'input':copy.deepcopy(package),'original':original,'variant':variant,'mode':backend.mode,'route':route,'review_required':route!='PASS','review_status':'local_pending_review' if route!='PASS' else 'not_required_by_local_policy','detectors':detectors,'findings':findings,'model_findings':all_findings,'deterministic_findings':hard,'actions':actions,'raw_proposal':raw_proposal,'guard':guard,'rolled_back':rolled_back,'final':final,'rendered_cards':render(final,assets),'postcheck_findings':residual,'semantic_repair_verified':False,'technical_error':bool(failures),'failed_branches':failures,'execution':{'max_workers':1 if variant=='v1' else cfg['max_workers'],'retrieval':'character_bigram_tfidf','api_requests':sum(e.get('api_requests',0) for e in events),'reported_tokens':sum(e.get('reported_tokens',0) for e in events),'usage_complete':all(e.get('usage_complete',True) for e in events),'latency_ms':round((time.perf_counter()-started)*1000,1)},'limitations':['本地审校不等于已发布或法律裁决','自动复检不等于独立人工语义验收','模型自评置信度非校准概率']}
