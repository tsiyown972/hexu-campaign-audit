"""本地单人演示。仅开放开发题。打开网页不触发付费请求。"""
from pathlib import Path
import json,os,sys,threading,webbrowser
from copy import deepcopy
from fastapi import FastAPI, HTTPException, Request
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from starlette.middleware.trustedhost import TrustedHostMiddleware
from pydantic import BaseModel
from src.contracts import ROOT,load_assets
from src.workflow import run
from tests.support import ReplayBackend
from src.backend import LiveBackend
from review import Past,read
history=read(ROOT/"history.json")

a=load_assets()
templates={r['case_id']:r['input'] for r in a['dev']}
names={'T019':'宠物玩具限时优惠','T024':'会员专享热汤面','T038':'鲜奶周配推广','T027':'到家收纳体验','T031':'宠物好物推荐','T002':'时令水果特惠','T037':'双杯冷萃特价','T020':'产品分析精品课'}
def label(k):
    return names.get(k,a['catalog'][templates[k]['slots'][0]['item_id']]['facts']['product_name']+' · '+k)

def audit(k,stack=None,backend=None,headline=None,claim=None):
    p=deepcopy(templates[k])
    c=p['slots'][0]['creative']
    if stack is not None:c['claim_stack']=stack
    if headline is not None:c['headline']=headline
    if claim is not None:c['claims']=[claim] if claim else []
    t=run(p,'v2',backend or ReplayBackend(a),a)
    old={s['slot_id']:s['facts']['category'] for s in t['original']['slots']}
    cross=any(old[s['slot_id']]!=s['facts']['category'] for s in t['final']['slots'])
    return dict(id=k,name=label(k),cross=cross,**{key:t[key] for key in ('skipped','review_groups','route','original','final','rendered_cards','guard','findings','actions','postcheck_findings','execution','technical_error','failed_branches','mode','rolled_back','semantic_repair_verified')})

def allowed(row,decision):
    if decision=='accept':
        return row['route']=='REPAIRED_PENDING_REVIEW' and not row['cross'] and row['guard']['ok'] and not row['postcheck_findings'] and not row['technical_error']
    return decision in ('reject','escalate') and row['route']!='PASS'

names.update(T045='门槛与同质化',T098='会员与退款',T190='家政服务重复',T186='绘画体验叠加',T129='新人礼叠加',T089='地域与叠加')
seed=[audit(k,backend=Past(history[k]) if k in history else None) for k in ['T045','T098','T190','T186','T129','T089','T019','T038','T002']]
live=None
app=FastAPI(docs_url=None,redoc_url=None,openapi_url=None)
app.add_middleware(TrustedHostMiddleware,allowed_hosts=['127.0.0.1','localhost','testserver'])
app.mount('/web',StaticFiles(directory=ROOT/'web'),name='web')
@app.get('/')
def home():return FileResponse(ROOT/'web/index.html')
@app.get('/start')
def start():
    return dict(seed=seed,rules=a['rules'],templates={k:label(k) for k in templates},live=bool(live))
class Draft(BaseModel):
    key:str
    stack:bool|None=None
    headline:str|None=None
    claim:str|None=None
    paid:bool=False
@app.post('/audit')
def inspect(d:Draft,request:Request):
    if request.headers.get('x-local-ui')!='1' or request.headers.get('origin') not in (None,str(request.base_url).rstrip('/')):raise HTTPException(403)
    if d.key not in templates or max(len(d.headline or ''),len(d.claim or ''))>120:raise HTTPException(400,'请选开发集模板并限制文案在120字以内')
    if d.paid and live is None: raise HTTPException(403,'未开启模型')
    return audit(d.key,d.stack,live if d.paid else None,d.headline,d.claim)
if __name__=='__main__':
    import uvicorn
    if '--live' in sys.argv:
        live=LiveBackend()
    print('http://127.0.0.1:8766   Ctrl+C 停止服务')
    if '--no-browser' not in sys.argv:threading.Timer(1.5,webbrowser.open,args=['http://127.0.0.1:8766']).start()
    uvicorn.run(app,host='127.0.0.1',port=8766)
