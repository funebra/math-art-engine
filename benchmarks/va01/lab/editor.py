"""Generate or verify the additive Geometry98 editor upgrade against the pinned HTML."""
from pathlib import Path
import base64, hashlib, sys
root=Path(__file__).resolve().parents[1]
src='https://funebra.github.io/math-art-engine/benchmarks/va01/native/render-va01.js'
base='e914552a7be7ac9a05ad415c25d44949767c2b7ca4e50fd786301b8542f883c9'
def tag():
    script=(root/'native'/'render-va01.js').read_bytes()
    sri=base64.b64encode(hashlib.sha384(script).digest()).decode('ascii')
    return f'<script id="g98-render-va01" defer src="{src}" crossorigin="anonymous" integrity="sha384-{sri}"></script>\n'.encode()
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
