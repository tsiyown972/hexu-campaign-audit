"""项目三入口：检查/演示/离线全链路/真实评测/冻结。"""
import argparse,json,sys,unittest
from pathlib import Path
from src.contracts import ROOT,load_assets,dump,read
from src.workflow import run
from src.evaluation import evaluate,freeze
from src.data_quality import audit

def main():
 for stream in [sys.stdout,sys.stderr]:
  if hasattr(stream,'reconfigure'):stream.reconfigure(encoding='utf-8')
 p=argparse.ArgumentParser(description=__doc__);g=p.add_mutually_exclusive_group(required=True)
 for flag in ['check','demo','offline-e2e','eval','freeze','guard-tests','compare']:g.add_argument('--'+flag,action='store_true')
 p.add_argument('--backend',choices=['live','replay'],default='replay');p.add_argument('--variant',choices=['v1','v2'],default='v2');p.add_argument('--split',choices=['dev','holdout'],default='dev');p.add_argument('--limit',type=int);p.add_argument('--allow-holdout',action='store_true');p.add_argument('--v1-dir',type=Path);p.add_argument('--v2-dir',type=Path);args=p.parse_args();assets=load_assets()
 try:
  if args.compare:
   from src.comparison import compare_runs
   if args.v1_dir is None or args.v2_dir is None:raise ValueError('compare需提供--v1-dir与--v2-dir')
   r=compare_runs(args.v1_dir,args.v2_dir,ROOT/'outputs/comparison');print(json.dumps(r,ensure_ascii=False,indent=2));return 0
  if args.check:
   report=audit(assets);dump(ROOT/'outputs/data_check.json',report);print(json.dumps(report,ensure_ascii=False,indent=2));return int(report['status']!='pass')
  if args.freeze:
   if audit(assets)['status']!='pass':raise ValueError('数据检查失败，不能冻结')
   f=freeze(ROOT);print('已冻结文件数量：',len(f['files']));return 0
  if args.guard_tests:
   from tests.guard_harness import exercise
   r=exercise(assets);dump(ROOT/'outputs/guard_fault_report.json',r);print(json.dumps(r,ensure_ascii=False,indent=2));return int(r['failed']>0)
  if args.offline_e2e:
   from tests.support import ReplayBackend
   from tests.guard_harness import exercise
   suite=unittest.defaultTestLoader.discover(str(ROOT/'tests'));r=unittest.TextTestRunner(verbosity=1).run(suite)
   if not r.wasSuccessful():return 1
   if audit(assets)['status']!='pass':raise ValueError('数据检查失败')
   summaries=[]
   for v in ['v1','v2']:
    for split in ['dev','holdout']:summaries.append(evaluate(assets,v,split,ReplayBackend(assets)))
   guards=exercise(assets);dump(ROOT/'outputs/offline_verification.json',{'mode':'offline_replay_NOT_MODEL_EVALUATION','unit_tests':r.testsRun,'workflow_cases':sum(s['n'] for s in summaries),'branch_technical_errors':sum(s['technical_errors'] for s in summaries),'guard_tests':guards,'runs':[{k:s[k] for k in ['variant','split','n','output_dir']} for s in summaries],'api_requests':0,'live_model_evaluation':'not_run_no_key','warning':'回放输出不可当成模型检出率/提升数据。'});print('离线验证完成；真实API调用0次；不产生模型质量结论。');return int(guards['failed']>0)
  if args.backend=='live':
   from src.backend import LiveBackend
   backend=LiveBackend()
  else:
   from tests.support import ReplayBackend
   backend=ReplayBackend(assets)
  if args.demo:
   wanted=['clean_preview','stack','region','duplicate','medical_claim','injection'];items=[]
   for scenario in wanted:
    c=next(x for x in assets['dev'] if x['scenario']==scenario);trace=run(c['input'],args.variant,backend,assets);items.append(trace);print(c['case_id'],scenario,trace['route'])
   target=ROOT/'outputs'/f'demo_{args.backend}_{args.variant}.json';dump(target,{'mode':backend.mode,'items':items});print('演示文件：',target);return int(any(x['technical_error'] for x in items))
  if args.eval:
   s=evaluate(assets,args.variant,args.split,backend,args.limit,args.allow_holdout);print(json.dumps({k:v for k,v in s.items() if k!='snapshot'},ensure_ascii=False,indent=2));return int(s['technical_errors']>0)
 except (ValueError,KeyError,OSError,TypeError) as e:print('未完成：'+str(e));return 1
if __name__=='__main__':raise SystemExit(main())
