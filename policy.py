from pathlib import Path
import csv,json
root=Path(__file__).parent
rules={r['rule_id']:r for r in json.loads((root/'data/rules.json').read_text(encoding='utf8'))}
allowed={k for k,v in rules.items() if v['dimension']=='diversity' and v['priority'] in ('P2','P3')}
with (root/'reports/holdout_review.csv').open(encoding='utf-8-sig') as f:
    records=list(csv.DictReader(f))
def labels(s):return set(s.split(','))-{'','—'}
def compare(version,hide):
    if not set(hide)<=allowed:raise ValueError('只允许模拟弱化低优先级重复提示')
    out=[]
    for row in records:
        if row['版本']!=version:continue
        ideal=labels(row['标准'])
        original=labels(row['输出'])
        failed=row['技术失败']=='True'
        current={x for x in original if x.split('@')[0] not in hide}
        out.append(dict(id=row['活动'],scene=row['场景'],gold=sorted(ideal),raw=sorted(original),
            error=failed,hit=not failed and current==ideal,old=row['整题完全匹配且无技术失败']=='True',
            extra=sorted(current-ideal),miss=sorted(ideal-current),newmiss=sorted((ideal&original)-current)))
    if len({x['id'] for x in out})!=80 or len(out)!=80:raise ValueError('样本不完整')
    return out
def score(version,hide):
    r=compare(version,hide)
    return dict(exact=sum(t['hit'] for t in r),gain=sum(t['hit'] and not t['old'] for t in r),
        loss=sum(t['old'] and not t['hit'] for t in r),extra=sum(len(t['extra']) for t in r),
        added_misses=sum(len(t['newmiss']) for t in r))
if __name__=='__main__':
    output=[]
    for k in [None,*sorted(allowed),'全部']:
        hide=[] if k is None else sorted(allowed) if k=='全部' else [k]
        output.append(dict(rule=k or '原版',**score('v2',hide)))
    print(output[0],output[-1])
    rows=compare('v2',[])
    for x,y in zip(rows,compare('v1',[])):
        assert x['id']==y['id']
        x['v1']=y['raw'];x['was']=y['hit']
    (root/'reports/policy.json').write_text(json.dumps(output,ensure_ascii=False,indent=2),encoding='utf8')
    template=root/'policy_template.html'
    if template.exists():
        bundle=dict(rows=rows,rules={k:v['criterion'] for k,v in rules.items() if k in allowed})
        (root/'policy_review.html').write_text(template.read_text(encoding='utf8').replace('DATA_HERE',json.dumps(bundle,ensure_ascii=False)),encoding='utf8')
