"""Generate offline report data and tables from primary and matched-repeat observations."""
import csv, io, json, statistics
from pathlib import Path
root=Path(__file__).resolve().parents[1]
def data(path):return json.loads((root/path).read_text(encoding='utf-8'))
def read_frames(path):
    with (root/path).open(encoding='utf-8') as f:return list(csv.DictReader(f))
def metrics(rows,engine,n):
    t=[r for r in rows if r['engine']==engine and int(r['n'])==n]
    if [(int(r['trial']),int(r['frame'])) for r in t]!=[(j,i) for j in range(1,4) for i in range(72)]:raise ValueError('incomplete timing data')
    gaps=[float(r['raf_ms']) for r in t]
    passed=sum(g<=20 for g in gaps)
    return dict(count=passed,onTime=100*passed/len(t),fps=1000*len(t)/sum(gaps),submit=statistics.median(float(r['submit_ms']) for r in t))
def comparison(a,b):
    return dict(pp=b['onTime']-a['onTime'],rateGain=100*(b['fps']/a['fps']-1),
        saved=100*(1-b['submit']/a['submit']) if a['submit'] else None,ratio=b['fps']/a['fps'])
names=dict(geometry98='Geometry98 va11 editable',motion='Geometry98 va11 WebGL',baseline='Geometry98 va01 rerun',atari='FUNEBRA Atari',three='Three.js',p5='p5.js',geogebra='GeoGebra Classic')
def generate():
    obj={'paired':data('paired/scores.json')}
    scores=io.StringIO(newline='')
    changes=io.StringIO(newline='')
    writer=csv.writer(scores,lineterminator='\n')
    comp=csv.writer(changes,lineterminator='\n')
    writer.writerow(['canvas_setting','engine','build','points','on_time_pct','on_time_count','intervals',
        'trial_1_pct','trial_2_pct','trial_3_pct','callbacks_per_s','gap_p95_ms','median_submit_ms',
        'js_heap_delta_MiB','xy_pass_pct','xy_points_checked','closure_pct','screen_hit_pct',
        'max_xy_error_px','shared_obj_xyz_pct','status'])
    comp.writerow(['test','canvas_setting','points','build','reference','ref_on_time_count','va11_on_time_count','intervals_each',
        'ref_on_time_pct','va11_on_time_pct','change_percentage_points','ref_callbacks_per_s','va11_callbacks_per_s',
        'callback_rate_gain_pct','rate_ratio','ref_median_submit_ms','va11_median_submit_ms','submit_time_reduction_pct',
        'ref_xy_pct','va11_xy_pct','va11_max_error_px','xy_positions'])
    def emit(test,setting,n,kind,label,a,b,m,reference_check,check):
        d=comparison(a,b)
        metrics=[a['onTime'],b['onTime'],d['pp'],a['fps'],b['fps'],d['rateGain'],d['ratio'],a['submit'],b['submit'],d['saved']]
        comp.writerow([test,setting,n,names[kind],label,a['count'],b['count'],m,
            *[round(x,6) if x is not None else '' for x in metrics],reference_check['positions'],check['positions'],check['maxError'],check['positionCount']])
        return {**a,**d}
    for key,setting in [('data','Default Canvas 2D'),('canvas','CPU Canvas 2D')]:
        src=data(key+'/observations.json')
        obj[key]=data(key+'/scores.json')
        obj[key]['delays']={r['engine']:r['paced']['elapsedMs'] for r in src['cases'] if 'paced' in r}
        rows=obj[key]['rows']
        for r in sorted(rows,key=lambda t:(t['n'],-t['onTime'])):
            writer.writerow([setting,names[r['engine']],r['version'],r['n'],r['onTime'],r['onTimeCount'],216,
                *r['trialPct'],r['fps'],r['p95'],r['submit'],r['heap'],r['positions'],37*r['n'],r['closure'],r['screen'],
                r['maxError'],r['obj'],'Measured'])
        old=read_frames('reference/va01-'+key+'-frames.csv')
        fresh=read_frames(key+'/frames.csv')
        archived=data('reference/va01-'+key+'.json')['rows']
        obj[key]['changes']={}
        for n in (36,201,600):
            obj[key]['changes'][str(n)]={}
            for kind in ['geometry98','motion']:
                b=metrics(fresh,kind,n)
                newrow=next(r for r in rows if r['n']==n and r['engine']==kind)
                result={'current':b}
                for label,source,engine,collection,ref in [('published',old,'geometry98',archived,'va01 published'),('rerun',fresh,'baseline',rows,'va01 rerun'),('three',fresh,'three',rows,'Three.js r188')]:
                    a=metrics(source,engine,n)
                    prev=next(r for r in collection if r['engine']==engine and r['n']==n)
                    if (a['count'],round(a['fps'],3),round(a['submit'],4))!=(prev['onTimeCount'],prev['fps'],prev['submit']):raise ValueError('bad baseline')
                    result[label]=emit('Primary',setting,n,kind,ref,a,b,216,prev,newrow)
                obj[key]['changes'][str(n)][kind]=result
        cases=[c for c in data('paired/observations.json')['cases'] if c['mode']==key]
        def repeat(engine):
            p=obj['paired'][key][engine]
            return dict(count=p['count'],onTime=p['pct'],fps=p['rate'],submit=p['median'])
        for kind in ['geometry98','motion']:
            tests=[c for c in cases if c['engine']==kind]
            chk=dict(positions=100*sum(c['xy'] for c in tests)/(4*37*600),maxError=max(c['worst'] for c in tests),positionCount=4*37*600)
            for other in ['baseline','three']:
                emit('Balanced repeat',setting,600,kind,names[other],repeat(other),repeat(kind),288,dict(positions=100*sum(c['xy'] for c in cases if c['engine']==other)/(4*37*600)),chk)
    writer.writerow(['Native Script SOP','TouchDesigner','2025.33550 target']+['']*17+['Unmeasured - requires a supported Windows or macOS GPU host'])
    return {'snapshot.js':('const snapshot = '+json.dumps(obj,allow_nan=False,indent=1)+';\n').encode('utf-8'),
            'FUNEBRA-va11-results.csv':scores.getvalue().encode('utf-8-sig'),
            'FUNEBRA-va11-comparisons.csv':changes.getvalue().encode('utf-8-sig')}
if __name__=='__main__':
    for name,value in generate().items():(root/name).write_bytes(value)
