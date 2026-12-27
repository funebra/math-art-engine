"""Generate or verify the additive Geometry98 editor upgrade against the pinned HTML."""
from pathlib import Path
import base64, hashlib, sys
root=Path(__file__).resolve().parents[1]
src='https://funebra.github.io/math-art-engine/benchmarks/va11/native/render-va11.js'
base='9f9d565386b84034a36655d61eddaac2191bb660522b2db4dd41563012526cf3'
def tag():
    script=(root/'native'/'render-va11.js').read_bytes()
    sri=base64.b64encode(hashlib.sha384(script).digest()).decode('ascii')
    return f'<script id="g98-render-va11" defer src="{src}" crossorigin="anonymous" integrity="sha384-{sri}"></script>\n'.encode()
def original(html):
    if html.count(tag())==1:html=html.replace(tag(),b'')
    if hashlib.sha256(html).hexdigest()!=base:raise ValueError("Unexpected editor revision")
    return html
def upgrade(html):
    marker=b'</body>\n</html>'
    body=original(html)
    if body.count(marker)!=1:raise ValueError("No insertion point")
    return body.replace(marker,tag()+marker)
if __name__=='__main__':
    source=Path(sys.argv[1]).read_bytes()
    candidate=upgrade(source)
    if len(sys.argv)>2:
        with Path(sys.argv[2]).open('xb') as f:f.write(candidate)
    print(tag().decode().strip())
    print('editor SHA-256',hashlib.sha256(candidate).hexdigest())
