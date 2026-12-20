"""轻量RAG：维度过滤+中文字符二元组TF-IDF余弦。无外部Embedding调用。"""
import math,re
from collections import Counter

def tokens(text):
 parts=re.findall(r'[\u4e00-\u9fff]+|[a-zA-Z0-9_]+',text.lower());out=[]
 for p in parts:out.extend(p[i:i+2] for i in range(max(1,len(p)-1)))
 return out
class CaseRetriever:
 def __init__(self,cases):
  self.cases=cases;self.counts=[Counter(tokens(x['text']+' '+x['rationale'])) for x in cases];df=Counter()
  for c in self.counts:df.update(c.keys())
  self.idf={k:math.log((1+len(cases))/(1+v))+1 for k,v in df.items()}
 def search(self,dimension,text,k=3):
  q=Counter(tokens(text));q={w:n*self.idf.get(w,1) for w,n in q.items()};qn=math.sqrt(sum(v*v for v in q.values()));rows=[]
  for c,count in zip(self.cases,self.counts):
   if c['dimension']!=dimension:continue
   v={w:n*self.idf[w] for w,n in count.items()};vn=math.sqrt(sum(n*n for n in v.values()));score=sum(n*v.get(w,0) for w,n in q.items())/(qn*vn) if qn*vn else 0
   if score>0:rows.append({**c,'score':round(score,6)})
  return sorted(rows,key=lambda r:(-r['score'],r['case_id']))[:k]
