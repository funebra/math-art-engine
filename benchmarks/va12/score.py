"""Recompute the published percentages from the original observations, without a browser."""
import csv, gzip, json, math, statistics, sys
from pathlib import Path
from collections import defaultdict

def require(condition,message):
    if not condition: raise ValueError(message)
def xy(i,n,f):
    angle=math.tau*i/n
    phase=math.tau*f/36
    return (256+190*math.sin(phase+angle),256+142*math.sin(2*(phase-angle)))
def delta(p,q):
    require(len(p)==len(q) and all(math.isfinite(x) for x in p),'bad point')
    return max(abs(x-y) for x,y in zip(p,q))
def pct(a,b):
    require(0<=a<=b and b>0,'bad percentage inputs')
    return round(100*a/b,4)
def compute(root):
    source=json.loads((root/'observations.json').read_text(encoding='utf-8'))
    require(source['protocol']=='va12' and not source['smoke'] and 'end' in source,'incomplete run')
    groups=defaultdict(list)
    for r in csv.DictReader((root/'frames.csv').open()):
        t=float(r['raf_ms']); w=float(r['submit_ms'])
        require(math.isfinite(t) and t>0 and math.isfinite(w) and w>=0,'invalid time')
        groups[r['engine'],int(r['n'])].append((int(r['trial']),int(r['frame']),t,w))
    want={(engine,n) for engine in ('geometry98','atari','p5','three','geogebra','baseline','motion','basegl','pixels') for n in (36,201,600)}
    require(set(groups)==want and len(source['cases'])==len(want),'missing frame rows')
    rows=[]
    for c in source['cases']:
        k,n=c['engine'],c['n']
        want.remove((k,n))
        samples=groups[k,n]
        require([(a,b) for a,b,*_ in samples]==[(a,b) for a in range(1,4) for b in range(72)],'missing or duplicated frame')
        gaps=[a[2] for a in samples];work=[a[3] for a in samples]
        passes=sum(d<=20 for d in gaps)
        trials=[pct(sum(t<=20 for a,_,t,_ in samples if a==trial),72) for trial in range(1,4)]
        frames=json.loads(gzip.decompress((root/f'{k}-{n}.json.gz').read_bytes()))
        require(len(frames)==len(c['checks'])==37 and all(len(row)==n for row in frames),'position count')
        passed=0
        for f,points in enumerate(frames):
            errs=[delta(pt,xy(i,n,f)) for i,pt in enumerate(points)]
            hits=sum(e<=.001 for e in errs)
            expected=c['checks'][f]
            require(expected[:2]==[f,hits] and abs(expected[2]-max(errs))<1e-9,'position check mismatch')
            passed+=hits
        closed=sum(delta(p,q)<=.001 for p,q in zip(frames[0],frames[-1]))
        require(closed==c['closed'],'closure mismatch')
        require([z['frame'] for z in c['screens']]==[0,5],'missing image observation')
        pixels=sum(z['hits'] for z in c['screens'])
        export=None
        if n==201 and k!='atari':
            obj=(root/(k+'.obj')).read_text().splitlines()
            pts=[list(map(float,l.split()[1:])) for l in obj if l.startswith('v ')]
            require(len(pts)==n and obj[-1].split()==['p']+list(map(str,range(1,n+1))),'bad OBJ')
            recovered=sum(delta(p,(*xy(i,n,0),60*math.cos(3*math.tau*i/n)))<=.001 for i,p in enumerate(pts))
            require(c['export']['passed']==recovered,'invalid export observation')
            export=pct(recovered,n)
        rows.append(dict(engine=k,n=n,version=c['version'],onTime=pct(passes,len(gaps)),onTimeCount=passes,
                         trialPct=trials,fps=round(1000*len(gaps)/sum(gaps),3),
                         p95=sorted(gaps)[math.ceil(.95*len(gaps))-1],submit=round(statistics.median(work),4),
                         heap=round((c['retainedBytes']-c['baselineBytes'])/2**20,4),
                         positions=pct(passed,37*n),positionCount=passed,closure=pct(closed,n),
                         maxError=max(t[2] for t in c['checks']),screen=pct(pixels,2*n),obj=export))
    return dict(protocol='va12',start=source['start'],end=source['end'],chromium=source['chromium'],
                platform=source['platform'],rows=rows,unmeasured=['touchdesigner'])
def main():
    root=Path(sys.argv[1]) if len(sys.argv)>1 else Path(__file__).parent/'data'
    summary=compute(root)
    expected=json.dumps(summary,indent=2,ensure_ascii=False,allow_nan=False)+'\n'
    if '--check' in sys.argv:
        require((root/'scores.json').read_text(encoding='utf-8')==expected,'saved scores differ')
    else:
        (root/'scores.json').write_text(expected,encoding='utf-8')
        with (root/'scores.csv').open('w',encoding='utf-8',newline='') as f:
            writer=csv.DictWriter(f,fieldnames=summary['rows'][0].keys(),lineterminator='\n')
            writer.writeheader()
            for row in summary['rows']:writer.writerow({**row,'trialPct':'|'.join(map(str,row['trialPct']))})
    for a in summary['rows']:
        print('{engine:<11} {n:>3}  {onTime:6.2f}% on time  {fps:5.2f} callbacks/s  {positions:6.2f}% XY  {screen:6.2f}% screen'.format(**a))
if __name__=='__main__':main()
