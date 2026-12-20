from src.contracts import load_assets,ROOT,read
from src.workflow import run
import csv,datetime,json,zipfile
class Past:
 mode='historical'
 def __init__(self,row):self.row=row
 def call(self,dim,payload,system):return dict(value=self.row['raw'][dim],api_requests=0,reported_tokens=0,error=None)
def main():
 a=load_assets();dev={q['case_id']:q['input'] for q in a['dev']}
 old=read(ROOT/'history.json')
 folder=ROOT/'outputs'/datetime.datetime.now().strftime('RC_review_%Y%m%d_%H%M%S_%f')
 folder.mkdir(parents=True)
 counts=[0]*5
 with (folder/'复盘.csv').open('w',encoding='utf-8-sig',newline='') as f:
  w=csv.writer(f);w.writerow('题号 原路线 新路线 原动作 保留动作 拒绝原因 复检残留 风险数 展示组数'.split())
  for cid,o in sorted(old.items()):
   t=run(dev[cid],'v2',Past(o),a)
   if t['technical_error'] or t['execution']['api_requests'] or o['risks']!=sorted(f['rule_id']+'@'+f['location'] for f in t['findings']):raise ValueError(cid+' 回放不一致')
   names=lambda rows:','.join(x['action'] for x in rows) or '无'
   reason=' / '.join(x['reason'] for x in t['skipped'])
   w.writerow([cid,o['route'],t['route'],names(o['actions']),names(t['actions']),reason,','.join(x['rule_id'] for x in t['postcheck_findings']),len(t['findings']),len(t['review_groups'])])
   if o['actions']:print(cid,names(o['actions']),'→',names(t['actions']),reason)
   counts=[x+len(y) for x,y in zip(counts,[o['actions'],t['actions'],t['skipped'],t['findings'],t['review_groups']])]
   (folder/(cid+'.json')).write_text(json.dumps(t,ensure_ascii=False),encoding='utf8')
 print('回放',len(old),'条，API 0，原动作/保留/拒绝/标签/展示组',counts)
 with zipfile.ZipFile(folder.with_suffix('.zip'),'w',8) as z:
  for p in folder.iterdir():z.write(p,p.name)
 print(folder.with_suffix('.zip'))
if __name__=='__main__':main()
