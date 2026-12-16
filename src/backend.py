"""标准库HTTP接口。Key只在内存读取；不写入trace、缓存或报告。"""
import json,os,time,urllib.request,urllib.error
from getpass import getpass
from .contracts import read,ROOT
class LiveBackend:
 mode='live'
 def __init__(self,config=None,key=None):
  self.config=config or read(ROOT/'config/runtime.json');self.key=key or os.environ.get('DEEPSEEK_API_KEY')
  if not self.key:self.key=getpass('请粘贴DeepSeek API Key（输入不显示），回车：').strip()
  if not self.key:raise ValueError('未提供Key，未执行真实接口调用')
 def call(self,role,payload,system):
  body={'model':self.config['model'],'messages':[{'role':'system','content':system},{'role':'user','content':json.dumps(payload,ensure_ascii=False)}],'temperature':self.config['temperature'],'max_tokens':self.config['max_tokens'],'response_format':{'type':'json_object'},'thinking':{'type':'disabled'}}
  req=urllib.request.Request(self.config['base_url'].rstrip('/')+'/chat/completions',data=json.dumps(body,ensure_ascii=False).encode(),headers={'Content-Type':'application/json','Authorization':'Bearer '+self.key})
  started=time.perf_counter()
  try:
   with urllib.request.urlopen(req,timeout=self.config['timeout_seconds']) as response:data=json.load(response)
  except urllib.error.HTTPError as e:
   return {'value':None,'raw':None,'error':f'HTTP_{e.code}','api_requests':1,'reported_tokens':0,'usage_complete':False,'latency_ms':round((time.perf_counter()-started)*1000,1)}
  except (json.JSONDecodeError,UnicodeDecodeError):return {'value':None,'raw':None,'error':'MALFORMED_HTTP_BODY','api_requests':1,'reported_tokens':0,'usage_complete':False,'latency_ms':round((time.perf_counter()-started)*1000,1)}
  except (urllib.error.URLError,TimeoutError,OSError):return {'value':None,'raw':None,'error':'NETWORK_OR_TIMEOUT','api_requests':1,'reported_tokens':0,'usage_complete':False,'latency_ms':round((time.perf_counter()-started)*1000,1)}
  if not isinstance(data,dict):return {'value':None,'raw':None,'error':'MALFORMED_API_ENVELOPE','api_requests':1,'reported_tokens':0,'usage_complete':False,'latency_ms':round((time.perf_counter()-started)*1000,1)}
  usage=data.get('usage') or {};usage=usage if isinstance(usage,dict) else {};total=usage.get('total_tokens');choices=data.get('choices')
  if not isinstance(choices,list) or not choices or not isinstance(choices[0],dict) or not isinstance(choices[0].get('message'),dict):return {'value':None,'raw':None,'error':'MALFORMED_CHOICES','api_requests':1,'reported_tokens':total if isinstance(total,int) else 0,'usage_complete':isinstance(total,int),'latency_ms':round((time.perf_counter()-started)*1000,1)}
  content=choices[0]['message'].get('content','');finish=choices[0].get('finish_reason')
  diagnostic={'finish_reason':finish,'response_chars':len(content) if isinstance(content,str) else None}
  try:value=json.loads(content);error=None
  except json.JSONDecodeError as exc:
   value=None;error='INVALID_JSON'
   diagnostic['json_error']={'message':exc.msg,'offset':exc.pos,'line':exc.lineno,'column':exc.colno,
                            'near':content[max(0,exc.pos-75):exc.pos+75],'tail':content[-150:]}
  except TypeError:value=None;error='INVALID_JSON'
  if finish=='length':error='TRUNCATED_OUTPUT'
  return {**diagnostic,'value':value,'raw':content,'error':error,'response_model':data.get('model'),'api_requests':1,'reported_tokens':total if isinstance(total,int) else 0,'usage_complete':isinstance(total,int),'latency_ms':round((time.perf_counter()-started)*1000,1)}
