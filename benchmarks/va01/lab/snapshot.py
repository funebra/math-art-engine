"""Generate offline report data and two CSV tables from stored measurements."""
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
        saved=100*(1-b['submit']/a['submit']),ratio=b['fps']/a['fps'])
def generate():
    obj={}
    names=dict(geometry98='FUNEBRA Geometry98 va01',baseline='FUNEBRA Geometry98 va00 rerun',atari='FUNEBRA Atari',three='Three.js',p5='p5.js',geogebra='GeoGebra Classic')
    scores=io.StringIO(newline='')
    changes=io.StringIO(newline='')
    writer=csv.writer(scores,lineterminator='\n')
    comp=csv.writer(changes,lineterminator='\n')
    writer.writerow(['canvas_setting','engine','build','points','on_time_pct','on_time_count','intervals',
        'trial_1_pct','trial_2_pct','trial_3_pct','callbacks_per_s','gap_p95_ms','median_submit_ms',
        'js_heap_delta_MiB','xy_pass_pct','xy_points_checked','closure_pct','screen_hit_pct',
        'max_xy_error_px','shared_obj_xyz_pct','status'])
    comp.writerow(['canvas_setting','points','reference','va00_on_time_count','va01_on_time_count','intervals_each',
        'va00_on_time_pct','va01_on_time_pct','change_percentage_points','va00_callbacks_per_s','va01_callbacks_per_s',
        'callback_rate_gain_pct','rate_ratio','va00_median_submit_ms','va01_median_submit_ms','submit_time_reduction_pct',
        'va00_xy_pct','va01_xy_pct','va01_max_error_px','xy_positions'])
    for key,setting,ref in [('data','Default Canvas 2D','default'),('canvas','CPU Canvas 2D','cpu')]:
        src=data(key+'/observations.json')
        obj[key]=data(key+'/scores.json')
        obj[key]['delays']={r['engine']:r['paced']['elapsedMs'] for r in src['cases'] if 'paced' in r}
        rows=obj[key]['rows']
        for r in sorted(rows,key=lambda t:(t['n'],-t['onTime'])):
            writer.writerow([setting,names[r['engine']],r['version'],r['n'],r['onTime'],r['onTimeCount'],216,
                *r['trialPct'],r['fps'],r['p95'],r['submit'],r['heap'],r['positions'],37*r['n'],r['closure'],r['screen'],
                r['maxError'],r['obj'],'Measured'])
        old=read_frames('reference/va00-'+ref+'-frames.csv')
        fresh=read_frames(key+'/frames.csv')
        archived=data('reference/va00-'+ref+'.json')['rows']
        obj[key]['changes']={}
        for n in (36,201,600):
            b=metrics(fresh,'geometry98',n)
            newrow=next(r for r in rows if r['n']==n and r['engine']=='geometry98')
            result={'current':b}
            for label,source,kind,collection in [('published',old,'geometry98',archived),('rerun',fresh,'baseline',rows)]:
                a=metrics(source,kind,n)
                prev=next(r for r in collection if r['engine']==kind and r['n']==n)
                if (a['count'],round(a['fps'],3),round(a['submit'],4))!=(prev['onTimeCount'],prev['fps'],prev['submit']):raise ValueError('bad baseline')
                d=comparison(a,b)
                result[label]={**a,**d}
                comp.writerow([setting,n,'va00 '+label,a['count'],b['count'],216,*[round(x,6) for x in
                    [a['onTime'],b['onTime'],d['pp'],a['fps'],b['fps'],d['rateGain'],d['ratio'],a['submit'],b['submit'],d['saved']]],
                    prev['positions'],newrow['positions'],newrow['maxError'],37*n])
            obj[key]['changes'][str(n)]=result
    writer.writerow(['Native Script SOP','TouchDesigner','2025.33550 target']+['']*17+['Unmeasured - requires a supported Windows or macOS GPU host'])
    return {'snapshot.js':('const snapshot = '+json.dumps(obj,allow_nan=False,indent=1)+';\n').encode('utf-8'),
            'FUNEBRA-va01-results.csv':scores.getvalue().encode('utf-8-sig'),
            'FUNEBRA-va01-vs-va00.csv':changes.getvalue().encode('utf-8-sig')}
if __name__=='__main__':
    for name,value in generate().items():(root/name).write_bytes(value)
