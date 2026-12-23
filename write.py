"""python write.py text.txt out.pdf [seed]  -> A4 pages in the handwriting stored in glyphs.npz"""
import cv2, numpy as np, random, sys
from pathlib import Path
from PIL import Image

DPI = 300
W, H = 2480, 3508
XH = 40                       # x-height in px (3.4 mm)
LINE = 128                    # line pitch in px
LEFT, RIGHT, TOP, BOTTOM = 210, 150, 230, 200
INK = np.array([34, 30, 30], np.float32)
SWAP = {'“': '"', '”': '"', '‘': "'", '’': "'", '–': '-', '—': '-', '−': '-', '…': '...', '\t': ' ', '\u00a0': ' '}

def load():
    """-> {text: [(ink image 0..1 with x-height 100px, baseline row), ...]}"""
    d, out, at = np.load(Path(__file__).with_name('glyphs.npz')), {}, 0
    pixels = d['pixels'].astype(np.float32)/255
    for text, (h, w), base in zip(d['text'], d['shape'], d['baseline']):
        out.setdefault(str(text), []).append((pixels[at:at+h*w].reshape(h, w), float(base)))
        at += h*w
    return out

G = load()
JOINS = sorted((k for k in G if len(k) > 1), key=len, reverse=True)
WHOLE = {'my', 'and', 'to', 'They', 'are', 'very', 'their', 'the', 'The'}   # only as complete words

def split(word):
    """word -> pieces that exist as glyphs, sometimes using a joined form instead of single letters"""
    core = word.strip('.,;:?!()[]"\'')
    out, i = [], 0
    while i < len(word):
        for j in JOINS:
            if word.startswith(j, i) and (j not in WHOLE or core == j) and random.random() < .6:
                break
        else:
            j = word[i]
        out.append(j); i += len(j)
    return out

RESIZE = {'.': .72, ',': .8, 'the': 1.12}   # drawn too big / small in the sample compared with running text
last = {}
def glyph(ch, scale):
    """a random version of ch (never the same twice in a row), slightly bent, turned and resized"""
    opts = [i for i in range(len(G[ch])) if i != last.get(ch)] or [0]
    last[ch] = random.choice(opts)
    img, base = G[ch][last[ch]]
    p = 30
    img = np.pad(img, p); h, w = img.shape; base += p
    s = scale/100*RESIZE.get(ch, 1)
    sx, sy = s*random.gauss(1, .035), s*random.gauss(1, .035)
    a, sh = np.radians(random.gauss(0, 1.3)), random.gauss(0, .025)
    nw, nh = int(w*sx)+12, int(h*sy)+12
    M = np.array([[sx*np.cos(a), -sx*np.sin(a)-sh*sx], [sy*np.sin(a), sy*np.cos(a)]])
    inv = np.linalg.inv(M)
    X, Y = np.meshgrid(np.arange(nw, dtype=np.float32), np.arange(nh, dtype=np.float32))
    cx, cy = nw/2, nh/2
    u = inv[0,0]*(X-cx)+inv[0,1]*(Y-cy)+w/2
    v = inv[1,0]*(X-cx)+inv[1,1]*(Y-cy)+h/2
    f = [random.uniform(.010, .022) for _ in range(4)]; q = [random.uniform(0, 6.3) for _ in range(4)]
    u += 1.8*np.sin(f[0]*v*2+q[0])+1.2*np.sin(f[1]*u*2+q[1])
    v += 1.8*np.sin(f[2]*u*2+q[2])+1.2*np.sin(f[3]*v*2+q[3])
    src = cv2.GaussianBlur(img, (0, 0), .35/s)   # avoid aliasing when shrinking
    out = cv2.remap(src, u.astype(np.float32), v.astype(np.float32), cv2.INTER_LINEAR)
    out = np.clip((out-.12)*1.45, 0, 1)
    return out, (base-h/2)*sy+cy

def edges(img, base):
    """left and right ink edge per row between ascender and baseline (relative to baseline)"""
    n = int(2.4*XH); L, R = np.full(n, 1e6), np.full(n, -1e6)
    for k in range(n):
        y = int(base)+int(.15*XH)-k
        if 0 <= y < img.shape[0]:
            xs = np.flatnonzero(img[y] > .3)
            if len(xs): L[k], R[k] = xs[0], xs[-1]
    return L, R

def spread(E, sign):
    # neighbouring rows count too, so strokes at slightly different heights do not collide
    r = 7; P = np.pad(E, r, constant_values=1e6*sign)
    w = np.lib.stride_tricks.sliding_window_view(P, 2*r+1)
    return w.min(1) if sign > 0 else w.max(1)

def set_word(word):
    """-> list of (img, x, y offset), width"""
    placed, x, prev = [], 0, None
    for ch in split(word):
        img, base = glyph(ch, XH)
        L, R = edges(img, base); L, R = spread(L, 1), spread(R, -1)
        if L.min() > 1e5: L[:] = np.flatnonzero((img > .3).any(0))[0]
        if prev is not None:
            gap = max(2, random.gauss(.17, .05)*XH)
            if ch.isalpha() and prev[2].isalpha(): x = max(prev[1]+gap-L.min()-.45*XH, (prev[0]-L).max()+gap)
            else: x = prev[1]+gap-L.min()+(.08*XH if ch in '()[]' or prev[2] in '()[]' else 0)
        if R.max() < -1e5: R[:] = np.flatnonzero((img > .3).any(0))[-1]
        placed.append((img, x, -base+random.gauss(0, .035)*XH))
        prev = (np.where(R < -1e5, -1e6, R+x), R.max()+x, ch)
        if len(placed) == 1: first = L.min()
    return [(i, a-first, b) for i, a, b in placed], prev[1]-first

def paste(page, img, x, y, dark):
    fx, fy = x-np.floor(x), y-np.floor(y)
    img = cv2.warpAffine(img, np.float32([[1, 0, fx], [0, 1, fy]]), (img.shape[1]+1, img.shape[0]+1))
    x, y = int(np.floor(x)), int(np.floor(y))
    x0, y0 = max(x, 0), max(y, 0); x1, y1 = min(x+img.shape[1], W), min(y+img.shape[0], H)
    if x1 > x0 and y1 > y0:
        page[y0:y1, x0:x1] = np.maximum(page[y0:y1, x0:x1], img[y0-y:y1-y, x0-x:x1-x]*dark)

def render(text):
    for a, b in SWAP.items(): text = text.replace(a, b)
    missing = sorted({c for c in text if not c.isspace() and c not in G})
    if missing: sys.exit(f'No handwriting sample for: {" ".join(missing)}')
    pages = [np.zeros((H, W), np.float32)]; y = TOP
    def newline(gap):
        nonlocal y
        y += gap*random.gauss(1, .025)
        if y > H-BOTTOM: pages.append(np.zeros((H, W), np.float32)); y = TOP
        return LEFT+random.gauss(0, 9), random.gauss(-.004, .004), random.uniform(0, 6.3)
    x, slope, ph = newline(0); fresh = True
    for line in text.split('\n'):
        if not fresh: x, slope, ph = newline(LINE)
        fresh = False
        for word in line.split():
            placed, w = set_word(word)
            if x+w > W-RIGHT+random.uniform(-40, 30) and x > LEFT+60: x, slope, ph = newline(LINE)
            dark = np.clip(random.gauss(.95, .03), .85, 1)
            for img, gx, gy in placed:
                X = x+gx
                paste(pages[-1], img, X, y+gy+slope*(X-LEFT)+3.0*np.sin(X/310+ph), dark)
            x += w+max(.8, random.gauss(1.25, .2))*XH
    out = []
    for a in pages:
        a = a[..., None]*(1+.05*cv2.resize(np.random.randn(H//40, W//40).astype(np.float32), (W, H)))[..., None]
        out.append(Image.fromarray(np.clip(255*(1-a)+INK*a, 0, 255).astype(np.uint8)))
    return out

if __name__ == '__main__':
    if len(sys.argv) < 3: sys.exit(__doc__)
    seed = int(sys.argv[3]) if len(sys.argv) > 3 else 1
    random.seed(seed); np.random.seed(seed)
    pages = render(open(sys.argv[1], encoding='utf-8-sig').read().strip())
    pages[0].save(sys.argv[2], save_all=True, append_images=pages[1:], resolution=DPI, quality=95)
    print(len(pages), 'page(s) ->', sys.argv[2])
