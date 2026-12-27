"""Pack both sets of scores for an offline as well as a hosted report."""
import json
from pathlib import Path
root=Path(__file__).resolve().parents[1]
obj={}
for k in ('data','canvas'):
    src=json.loads((root/k/'observations.json').read_text(encoding='utf-8'))
    obj[k]=json.loads((root/k/'scores.json').read_text(encoding='utf-8'))
    obj[k]['delays']={r['engine']:r['paced']['elapsedMs'] for r in src['cases'] if 'paced' in r}
(root/'snapshot.js').write_text('const snapshot = '+json.dumps(obj,allow_nan=False,indent=1)+';\n',encoding='utf-8')
import csv
with (root/'FUNEBRA-va00-results.csv').open('w',encoding='utf-8-sig',newline='') as f:
    writer=csv.writer(f,lineterminator='\n')
    writer.writerow(['canvas_setting','engine','build','points','on_time_pct','on_time_count','intervals',
        'trial_1_pct','trial_2_pct','trial_3_pct','callbacks_per_s','gap_p95_ms','median_submit_ms',
        'js_heap_delta_MiB','xy_pass_pct','xy_points_checked','closure_pct','screen_hit_pct',
        'max_xy_error_px','shared_obj_xyz_pct','status'])
    names=dict(geometry98='FUNEBRA Geometry98',atari='FUNEBRA Atari',three='Three.js',p5='p5.js',geogebra='GeoGebra Classic')
    for key,setting in [('data','Default Canvas 2D'),('canvas','CPU Canvas 2D')]:
        for r in sorted(obj[key]['rows'],key=lambda t:(t['n'],-t['onTime'])):
            writer.writerow([setting,names[r['engine']],r['version'],r['n'],r['onTime'],r['onTimeCount'],216,
                *r['trialPct'],r['fps'],r['p95'],r['submit'],r['heap'],r['positions'],37*r['n'],r['closure'],r['screen'],
                r['maxError'],r['obj'],'Measured'])
    writer.writerow(['Native Script SOP','TouchDesigner','2025.33550 target']+['']*17+['Unmeasured - requires a supported Windows or macOS GPU host'])
