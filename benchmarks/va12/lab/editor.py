"""Generate or verify the va12 Geometry98 editor upgrade against the pinned HTML."""
from pathlib import Path
import base64, hashlib, sys
root=Path(__file__).resolve().parents[1]
src='https://funebra.github.io/math-art-engine/benchmarks/va12/native/render-va12.js'
base='4d2c4b4fba7af33c102ffd0a962dbbe005e14dbaa7b9a82b65136027873acb61'
def tag(version='va12'):
    script=(root/'native'/('render-'+version+'.js')).read_bytes()
    sri=base64.b64encode(hashlib.sha384(script).digest()).decode('ascii')
    url=src.replace("va12",version)
    return f'<script id="g98-render-{version}" defer src="{url}" crossorigin="anonymous" integrity="sha384-{sri}"></script>\n'.encode()
def original(html):
    if html.count(tag())==1:html=html.replace(tag(),tag('va11'))
    if hashlib.sha256(html).hexdigest()!=base:raise ValueError("Unexpected editor revision")
    return html
def upgrade(html):
    marker=tag('va11')
    body=original(html)
    if body.count(marker)!=1:raise ValueError("No insertion point")
    return body.replace(marker,tag())
if __name__=='__main__':
    source=Path(sys.argv[1]).read_bytes()
    candidate=upgrade(source)
    if len(sys.argv)>2:
        with Path(sys.argv[2]).open('xb') as f:f.write(candidate)
    print(tag().decode().strip())
    print('editor SHA-256',hashlib.sha256(candidate).hexdigest())
