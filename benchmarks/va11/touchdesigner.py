"""Optional native lane. Run this file once as a Text DAT in a NEW TouchDesigner project.
It creates a Script SOP in /project1 and saves an independent report in the project folder.
There is no GPU timing or browser cadence estimate here.
"""
import json, math, time, statistics, platform
from pathlib import Path
from datetime import datetime, timezone

CALLBACK = '''
import math
def onCook(scriptOp):
    n, frame = scriptOp.fetch("benchArgs", (36,0))
    phi = math.tau * frame / 36
    scriptOp.clear()
    for i in range(n):
        angle = math.tau * i / n
        pt = scriptOp.appendPoint()
        pt.x = 256 + 190 * math.sin(angle+phi)
        pt.y = 256 + 142 * math.sin(2*phi-2*angle)
        pt.z = 60 * math.cos(3*angle)
    return
'''
def run_td():
    root=op('/project1')
    if root is None: raise RuntimeError('Create a blank project with /project1')
    label='funebraBench'+str(time.time_ns())[-9:]
    if root.op(label) is not None: raise RuntimeError('Use a new empty project')
    target=Path(project.folder)/label
    target.mkdir(exist_ok=False)
    sop=root.create(scriptSOP,label)
    # Use the callbacks DAT attached to the newly created SOP, or a new one.
    cb=sop.par.callbacks.eval()
    if not cb:
        cb=root.create(textDAT,label+'Callbacks')
        sop.par.callbacks=cb
    cb.text=CALLBACK
    def cook(n,f):
        sop.store('benchArgs',(n,f))
        start=time.perf_counter_ns()
        sop.cook(force=True)
        elapsed=(time.perf_counter_ns()-start)/1e6
        if sop.numPoints!=n: raise RuntimeError('Script SOP cook failed: '+str(sop.errors()))
        return elapsed
    result=dict(engine='TouchDesigner',version=str(app.version),build=str(app.build),
                platform=platform.system(),protocol='va00-native-sop',
                timestamp=datetime.now(timezone.utc).isoformat(),cases=[])
    for n in (36,201,600):
        durations=[]
        for trial in range(3):
            for f in range(-18,0):cook(n,f)
            durations.append([cook(n,f%36) for f in range(72)])
        positions=[]
        for f in range(37):
            cook(n,f)
            positions.append([[float(pt.x),float(pt.y),float(pt.z)] for pt in sop.points])
        passed=0
        for f,row in enumerate(positions):
            for i,(x,y,z) in enumerate(row):
                dx=x-256-190*math.sin(math.tau*(i/n+f/36))
                dy=y-256-142*math.sin(math.tau*(2*f/36-2*i/n))
                passed+=int(max(abs(dx),abs(dy))<=.001)
        closed=sum(max(abs(x-u),abs(y-v))<=.001 for (x,y,z),(u,v,w) in zip(positions[0],positions[-1]))
        case=dict(n=n,cook_ms=durations,positions=positions,xyPct=100*passed/(37*n),
                  closurePct=100*closed/n,medianCookMs=statistics.median(sum(durations,[])))
        if n==201:
            fn=target/'touchdesigner.obj'
            with fn.open('w',encoding='ascii') as out:
                for x,y,z in positions[0]:out.write(f'v {x:.8f} {y:.8f} {z:.8f}\n')
                out.write('p '+' '.join(str(i+1) for i in range(n))+'\n')
            xyz=[list(map(float,row.split()[1:])) for row in fn.read_text().splitlines() if row.startswith('v ')]
            valid=0
            for i,(x,y,z) in enumerate(xyz):
                a=math.tau*i/n
                valid+=int(max(abs(x-(256+190*math.sin(a))),abs(y-(256-142*math.sin(2*a))),abs(z-60*math.cos(3*a)))<=.001)
            case['objPct']=100*valid/n
        result['cases'].append(case)
        print(n,case['xyPct'],'% XY,',case['closurePct'],'% closure,',case['medianCookMs'],'ms per forced SOP cook')
    (target/'touchdesigner.json').write_text(json.dumps(result,allow_nan=False),encoding='utf-8')
    print('Native SOP data saved in',target)
run_td()
