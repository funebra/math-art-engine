"""Re-extract the original, publicly served FUNEBRA paint code with no changes."""
from pathlib import Path
import hashlib,sys,urllib.request
ROOT=Path(__file__).resolve().parents[1]
PAGES={
 'geometry98':('https://plabsfill.com/engine/geometry98/', 'e914552a7be7ac9a05ad415c25d44949767c2b7ca4e50fd786301b8542f883c9'),
 'atari':('https://plabsfill.com/bluetooth/theme/LS110600/atari2026va12.htm','e7d276142b61d0163c973a1b0b2d27bb00a80e1fd2b430c670f4815a6ef2f5c4')
}
def extract(name,data):
    if name=='geometry98':
        from editor import original, tag
        if hashlib.sha256(data).hexdigest()!=PAGES[name][1]:
            data=original(data).replace(tag('va11'),b'')
            first=data.index(b'<script id="g98-render-va01" ')
            data=data[:first]+data[data.index(b'\n',first)+1:]
    if hashlib.sha256(data).hexdigest()!=PAGES[name][1]:
        raise ValueError(f"{name} source differs from the December 27 build. Keep the archived fragments.")
    s=data.decode('utf8','replace')
    if name=='atari':
        begin=s.index('function mvx()')
        body=s[begin:s.index('/*',begin)].strip()
    else:
        props=s.index('(function () {',s.index('FUNEBRA™ BN-PROPERTIES-0001 v0.3.2'))
        cyc=s.index('const g98Cycles =')
        mvx=s.index('function mvx()',s.index('id="fnRC012Integration"'))
        body='\n\n'.join([s[props:s.index('</script>',props)].strip(),
                          s[cyc:s.index('// Geometry98 phases',cyc)].strip(),
                          s[mvx:s.index('return mvx;})();',mvx)].strip()])
    return '// Source: '+PAGES[name][0]+'\n'+body+'\n'
if __name__=='__main__':
    for i,(name,(url,digest)) in enumerate(PAGES.items()):
        src=Path(sys.argv[i+1]).read_bytes() if len(sys.argv)>i+1 else urllib.request.urlopen(url,timeout=60).read()
        result=extract(name,src).encode()
        dst=ROOT/'native'/(name+'.js.txt')
        if dst.exists() and dst.read_bytes()!=result: raise ValueError('Mismatch: '+name)
        if not dst.exists(): dst.write_bytes(result)
        print(name,hashlib.sha256(result).hexdigest())
