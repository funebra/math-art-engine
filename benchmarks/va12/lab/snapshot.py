"""Recompute the report, including each balanced round and the pooled raw intervals."""
from pathlib import Path
import math, io, statistics, csv, json
root=Path(__file__).resolve().parents[1]
def data(path):return json.loads((root/path).read_text(encoding='utf-8'))
def frames(path):
    with (root/path).open() as f:return list(csv.DictReader(f))
def metrics(rows):
    gaps=[float(r['raf_ms']) for r in rows]
    sub=[float(r['submit_ms']) for r in rows]
    passed=sum(t<=20 for t in gaps)
    return dict(count=passed,total=len(rows),onTime=100*passed/len(rows),fps=1000*len(rows)/sum(gaps),
        submit=statistics.median(sub),mean=statistics.mean(sub),p95=sorted(gaps)[math.ceil(.95*len(rows))-1])
def primary(rows,kind,n,check):
    r=[t for t in rows if t['engine']==kind and int(t['n'])==n]
    if [(int(t['trial']),int(t['frame'])) for t in r]!=[(j,i) for j in range(1,4) for i in range(72)]:raise ValueError('incomplete trials')
    m=metrics(r)
    if (m['count'],round(m['fps'],3),round(m['submit'],4))!=(check['onTimeCount'],check['fps'],check['submit']):raise ValueError('primary mismatch')
    return m
def comparison(a,b):
    return dict(pp=b['onTime']-a['onTime'],rateGain=100*(b['fps']/a['fps']-1),
        saved=100*(1-b['submit']/a['submit']) if a['submit'] else None,ratio=b['fps']/a['fps'],
        relative=100*(b['onTime']/a['onTime']-1) if a['onTime'] else None)
def outcome(a,b):
    return 'win' if a>b else 'loss' if a<b else 'tie'
def tally(a,b):
    result=[outcome(x,y) for x,y in zip(a,b,strict=True)]
    return [result.count(t) for t in ['win','tie','loss']]
names=dict(geometry98='Geometry98 va12 editable',motion='Geometry98 va12 WebGL',pixels='Geometry98 va12 Canvas 2D',
    baseline='Geometry98 va11 editable',basegl='Geometry98 va11 WebGL',atari='FUNEBRA Atari',three='Three.js',p5='p5.js',geogebra='GeoGebra Classic')
new=('geometry98','motion','pixels')
controls={'geometry98':('geometry98','baseline'),'motion':('motion','basegl'),'pixels':('motion','basegl'),'three':('three','three')}
def round_total(rows,saved):
    m=metrics(rows)
    if len(rows)!=288:raise ValueError('Round length')
    m['blocks']=[sum(float(t['raf_ms'])<=20 for t in rows[j:j+72]) for j in range(0,288,72)]
    for i,k in [('count','count'),('onTime','pct'),('fps','rate'),('submit','median'),('blocks','blocks')]:
        if m[i]!=saved[k]:raise ValueError('Round mismatch '+i)
    return m
def generate():
    obj={'balanced':{},'latency':{}}
    scores=io.StringIO(newline='')
    changes=io.StringIO(newline='')
    writer=csv.writer(scores,lineterminator='\n')
    comp=csv.writer(changes,lineterminator='\n')
    writer.writerow(['test','canvas_setting','engine','build','points','on_time_pct','on_time_count','intervals',
        'trial_1_pct','trial_2_pct','trial_3_pct','callbacks_per_s','gap_p95_ms','median_submit_ms','mean_submit_ms',
        'js_heap_delta_MiB','xy_pass_pct','xy_points_checked','closure_pct','screen_hit_pct',
        'max_xy_error_px','shared_obj_xyz_pct','block_hits_per_72','status'])
    comp.writerow(['test','canvas_setting','points','build','reference','ref_on_time_count','ref_intervals','va12_on_time_count','va12_intervals',
        'ref_on_time_pct','va12_on_time_pct','change_percentage_points','relative_on_time_gain_pct','ref_callbacks_per_s','va12_callbacks_per_s',
        'callback_rate_gain_pct','rate_ratio','ref_median_submit_ms','va12_median_submit_ms','submit_time_reduction_pct',
        'va12_xy_pct','va12_max_error_px','va12_xy_positions','on_time_outcome'])
    def emit(test,setting,n,kind,label,a,b,check):
        d=comparison(a,b)
        metrics=[a['onTime'],b['onTime'],d['pp'],d['relative'],a['fps'],b['fps'],d['rateGain'],d['ratio'],a['submit'],b['submit'],d['saved']]
        comp.writerow([test,setting,n,names[kind]+(' low latency' if test.startswith('Low latency') and kind=='motion' else ''),label,a['count'],a['total'],b['count'],b['total'],
            *[round(x,6) if x is not None else '' for x in metrics],check['positions'],check['maxError'],check['positionCount'],outcome(b['onTime'],a['onTime'])])
        return {**a,**d,'title':label}
    for key,setting in [('data','Default Canvas 2D'),('canvas','CPU Canvas 2D')]:
        for folder,section,prefix in [('pair','balanced','Balanced'),('low','latency','Low latency follow-up')]:
            # Preserve the three independently balanced sequences. Pool all intervals
            # only for descriptive summaries. Never average rates or medians.
            history=frames('reference/va11-paired-frames.csv')
            rsets=[frames(folder+'%d/frames.csv'%i) for i in (1,2,3)]
            obs=[data(folder+'%d/observations.json'%i)['cases'] for i in (1,2,3)]
            saved=[data(folder+'%d/scores.json'%i)[key] for i in (1,2,3)]
            paired=obj[section][key]={}
            for kind in (*new,'three'):
                prior,control=controls[kind]
                base=round_total([r for r in history if r['engine']==prior and r['mode']==key],data('reference/va11-paired.json')[key][prior])
                inputs=[[r for r in v if r['mode']==key and r['engine']==kind] for v in rsets]
                runs=[round_total(r,ss[kind]) for r,ss in zip(inputs,saved)]
                current=metrics(sum(inputs,[]))
                current['blocks']=[z for t in runs for z in t['blocks']]
                grouped=[[c for c in seq if c['engine']==kind and c['mode']==key] for seq in obs]
                for i,(m,cases) in enumerate(zip(runs+[current],grouped+[sum(grouped,[])])):
                    m['positions']=sum(c['xy'] for c in cases)*100/(22200*len(cases))
                    m['positionCount']=22200*len(cases)
                    m['maxError']=max(c['worst'] for c in cases)
                    m['screen']=100*sum(c['screen']['hits'] for c in cases)/(600*len(cases))
                    m['closure']=100*sum(c['closed'] for c in cases)/(600*len(cases))
                    test=prefix+(' round '+str(i+1) if i<3 else ' pooled')
                    writer.writerow([test,setting,names[kind]+(' low latency' if section=='latency' and kind=='motion' else ''),cases[0]['version'],600,round(m['onTime'],6),m['count'],m['total'],
                        '','','',round(m['fps'],6),m['p95'],m['submit'],round(m['mean'],6),'',m['positions'],m['positionCount'],m['closure'],
                        m['screen'],m['maxError'],'','|'.join(map(str,m['blocks'])),'Measured' if i<3 else 'Summary of rounds 1 to 3'])
                paired[kind]={'runs':runs,'current':current,'previous':base,'vsPrevious':comparison(base,current),'previousName':names[control] if kind!='three' else 'Three.js in va11'}
            for kind in (*new,'three'):
                p=paired[kind]
                target=paired['three']
                p['rounds']=tally([t['count'] for t in p['runs']],[t['count'] for t in target['runs']])
                p['blocks']=tally(p['current']['blocks'],target['current']['blocks'])
                p['vsThree']=comparison(target['current'],p['current'])
                for j,m in enumerate(p['runs']+[p['current']]):
                    test=prefix+(' round '+str(j+1) if j<3 else ' pooled')
                    emit(test,setting,600,kind,p['previousName']+' published',p['previous'],m,m)
                    if kind!='three':
                        t=target['runs'][j] if j<3 else target['current']
                        emit(test,setting,600,kind,'Three.js r188 same test',t,m,m)
        src=data(key+'/observations.json')
        obj[key]=data(key+'/scores.json')
        obj[key]['delays']={r['engine']:r['paced']['elapsedMs'] for r in src['cases'] if 'paced' in r}
        rows=obj[key]['rows']
        old=frames('reference/va11-'+key+'-frames.csv')
        fresh=frames(key+'/frames.csv')
        archived=data('reference/va11-'+key+'.json')['rows']
        for r in sorted(rows,key=lambda t:(t['n'],-t['onTime'])):
            m=primary(fresh,r['engine'],r['n'],r)
            writer.writerow(['Primary',setting,names[r['engine']],r['version'],r['n'],round(m['onTime'],6),r['onTimeCount'],216,
                *r['trialPct'],round(m['fps'],6),r['p95'],r['submit'],round(m['mean'],6),r['heap'],r['positions'],37*r['n'],r['closure'],r['screen'],
                r['maxError'],r['obj'],'','Measured'])
        obj[key]['changes']={}
        for n in (36,201,600):
            obj[key]['changes'][str(n)]={}
            for kind in new:
                prior,control=controls[kind]
                newrow=next(r for r in rows if r['n']==n and r['engine']==kind)
                b=primary(fresh,kind,n,newrow)
                result={'current':b}
                for label,source,engine,collection,ref in [('published',old,prior,archived,names[control]+' published'),('rerun',fresh,control,rows,names[control]+' rerun'),('three',fresh,'three',rows,'Three.js r188')]:
                    prev=next(r for r in collection if r['engine']==engine and r['n']==n)
                    a=primary(source,engine,n,prev)
                    result[label]=emit('Primary',setting,n,kind,ref,a,b,newrow)
                obj[key]['changes'][str(n)][kind]=result
    writer.writerow(['Native','Script SOP','TouchDesigner','2025.33550 target']+['']*19+['Unmeasured on this Linux host'])
    return {'snapshot.js':('const snapshot = '+json.dumps(obj,allow_nan=False,indent=1)+';\n').encode('utf-8'),
            'FUNEBRA-va12-results.csv':scores.getvalue().encode('utf-8-sig'),
            'FUNEBRA-va12-comparisons.csv':changes.getvalue().encode('utf-8-sig')}
if __name__=='__main__':
    for name,value in generate().items():(root/name).write_bytes(value)
