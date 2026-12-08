"""Paper kit for the birthday film: textures, torn scraps, tape, ink write-on, strokes, sprite compositing (RGB float32)."""
import os, math, functools, io
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont
import resvg_py

OW, OH, FPS = 1080, 1920, 30
ROOT = "/tmp/claude-0/s/749624265718/scratchpad"
GF = ROOT + "/S/lib/gfonts/ofl"
ICONS = ROOT + "/S/lib/icons/package/icons"
A = ROOT + "/bday/assets"
SRC = ROOT + "/bday/in/birthday_film_handoff_updated"

def s_(x):  # smoothstep 0..1
    x = min(max(x, 0.0), 1.0); return x*x*(3 - 2*x)
def eout(x):
    x = min(max(x, 0.0), 1.0); return 1 - (1 - x)**3
def ein(x):
    x = min(max(x, 0.0), 1.0); return x**3
def spring(t, dur=0.5):
    if t <= 0: return 0.0
    if t >= dur*2.2: return 1.0
    x = t/dur; return 1 - math.exp(-4.2*x)*math.cos(5.2*x)
def lerp(a, b, k): return a + (b - a)*k

# ---------------------------------------------------------------- fonts
@functools.lru_cache(None)
def font(name, size, wght=None):
    P = {"caveat": GF + "/caveat/Caveat[wght].ttf", "kalam": GF + "/kalam/Kalam-Bold.ttf", "kalam_r": GF + "/kalam/Kalam-Regular.ttf",
         "mono": GF + "/spacemono/SpaceMono-Bold.ttf", "mono_r": GF + "/spacemono/SpaceMono-Regular.ttf",
         "serif": GF + "/librebaskerville/LibreBaskerville[wght].ttf", "inter": GF + "/inter/Inter[opsz,wght].ttf",
         "play": GF + "/playfairdisplay/PlayfairDisplay[wght].ttf"}
    f = ImageFont.truetype(P[name], size)
    if wght is not None:
        try:
            axes = f.get_variation_axes(); vals = []
            for ax in axes:
                nm = ax.get("name", b"")
                nm = nm.decode() if isinstance(nm, bytes) else str(nm)
                vals.append(wght if "eight" in nm or nm.lower().startswith("w") else ax.get("default", ax["minimum"]))
            f.set_variation_by_axes(vals)
        except Exception:
            pass
    return f

# ---------------------------------------------------------------- noise and paper
def fbm(h, w, seed, octaves=5, base=6):
    rng = np.random.default_rng(seed); out = np.zeros((h, w), np.float32); amp = 1.0; tot = 0
    for o in range(octaves):
        n = base*(2**o); g = rng.standard_normal((max(2, h*n//w + 2), n + 2)).astype(np.float32)
        out += amp*cv2.resize(g, (w, h), interpolation=cv2.INTER_CUBIC); tot += amp; amp *= 0.55
    return out/tot

def paper(w, h, seed=1, base=(243, 238, 227), kind="plain", ink=(40, 60, 120)):
    rng = np.random.default_rng(seed)
    n = fbm(h, w, seed, 6, 3); fine = cv2.GaussianBlur(rng.standard_normal((h, w)).astype(np.float32), (0, 0), 0.7)
    img = np.zeros((h, w, 3), np.float32) + np.array(base, np.float32)
    img *= (1 + 0.028*n[..., None] + 0.012*fine[..., None])
    fib = np.zeros((h, w), np.float32)
    for _ in range(int(w*h/700)):
        x, y = rng.uniform(0, w), rng.uniform(0, h); a = rng.uniform(0, math.pi); L = rng.uniform(6, 34)
        cv2.line(fib, (int(x), int(y)), (int(x + L*math.cos(a)), int(y + L*math.sin(a))), float(rng.choice([-1, 1])*rng.uniform(0.3, 1)), 1, cv2.LINE_AA)
    fib = cv2.GaussianBlur(fib, (0, 0), 0.6); img += 5.5*fib[..., None]
    if kind == "ruled":
        for y in range(230, h - 40, 66): img[y:y + 2] = img[y:y + 2]*0.82 + np.array([150, 175, 215], np.float32)*0.18
        img[:, 150:153] = img[:, 150:153]*0.75 + np.array([225, 120, 120], np.float32)*0.25
    if kind == "graph":
        for y in range(0, h, 48): img[y:y + 1] = img[y:y + 1]*0.9 + np.array([140, 170, 160], np.float32)*0.1
        for x in range(0, w, 48): img[:, x:x + 1] = img[:, x:x + 1]*0.9 + np.array([140, 170, 160], np.float32)*0.1
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32); d = ((xx/w - 0.5)**2 + (yy/h - 0.5)**2)
    img *= (1 - 0.10*d)[..., None]
    return np.clip(img, 0, 255)

def torn_mask(w, h, seed, rough=7.0, sides="tlbr", inset=10):
    rng = np.random.default_rng(seed); pts = []
    def edge(p0, p1, jag):
        n = max(8, int(math.hypot(p1[0] - p0[0], p1[1] - p0[1])/9)); out = []
        nx, ny = (p1[1] - p0[1]), -(p1[0] - p0[0]); L = math.hypot(nx, ny) + 1e-6; nx, ny = nx/L, ny/L
        walk = np.cumsum(rng.standard_normal(n))*0.35 + rng.standard_normal(n)*0.8
        walk -= np.linspace(walk[0], walk[-1], n)
        for i in range(n):
            k = i/n; j = walk[i]*rough/3 if jag else rng.standard_normal()*0.25
            out.append((p0[0] + (p1[0] - p0[0])*k + nx*j, p0[1] + (p1[1] - p0[1])*k + ny*j))
        return out
    c = [(inset, inset), (w - inset, inset), (w - inset, h - inset), (inset, h - inset)]
    for i, s in enumerate("trbl"):
        pts += edge(c[i], c[(i + 1) % 4], s in sides)
    m = np.zeros((h, w), np.uint8); cv2.fillPoly(m, [np.array(pts, np.int32)], 255, cv2.LINE_AA)
    return m.astype(np.float32)/255

def sprite(rgb, a):
    return np.dstack([rgb.astype(np.float32), a.astype(np.float32)])

def scrap(w, h, seed=3, base=(246, 242, 232), kind="plain", sides="tlbr", rough=7):
    pad = 12; P = paper(w + 2*pad, h + 2*pad, seed, base, kind); m = torn_mask(w + 2*pad, h + 2*pad, seed + 7, rough, sides, pad)
    er = cv2.erode((m > 0.5).astype(np.uint8), np.ones((5, 5), np.uint8)).astype(np.float32)
    rim = np.clip(m - er, 0, 1); P = P*(1 - 0.35*rim[..., None]) + 255*0.35*rim[..., None]
    return sprite(P, m)

def tape(w=150, h=46, seed=5, col=(232, 222, 196)):
    rng = np.random.default_rng(seed); m = torn_mask(w, h, seed, 3.5, "lr", 2)*0.58
    rgb = np.zeros((h, w, 3), np.float32) + np.array(col, np.float32)
    rgb *= (1 + 0.05*fbm(h, w, seed, 3, 4))[..., None]
    return sprite(rgb, m)

def load_rgb(path):
    return cv2.cvtColor(cv2.imread(path, cv2.IMREAD_COLOR), cv2.COLOR_BGR2RGB).astype(np.float32)

def load_rgba(path):
    im = cv2.imread(path, cv2.IMREAD_UNCHANGED)
    if im.shape[2] == 3: im = np.dstack([im, np.full(im.shape[:2], 255, np.uint8)])
    rgb = cv2.cvtColor(im[..., :3], cv2.COLOR_BGR2RGB).astype(np.float32)
    return np.dstack([rgb, im[..., 3].astype(np.float32)/255])

def fit(img, w=None, h=None):
    ih, iw = img.shape[:2]
    if w and not h: h = int(round(ih*w/iw))
    if h and not w: w = int(round(iw*h/ih))
    return cv2.resize(img, (w, h), interpolation=cv2.INTER_AREA if w < iw else cv2.INTER_CUBIC)

def cover(img, w, h, fx=0.5, fy=0.5):
    ih, iw = img.shape[:2]; s = max(w/iw, h/ih); r = cv2.resize(img, (int(math.ceil(iw*s)), int(math.ceil(ih*s))), interpolation=cv2.INTER_AREA)
    x0 = int((r.shape[1] - w)*fx); y0 = int((r.shape[0] - h)*fy); return r[y0:y0 + h, x0:x0 + w]

def print_photo(img, w, border=22, seed=9, torn=False, bottom=None):
    ph = fit(img, w=w - 2*border); h = ph.shape[0] + 2*border + (bottom or 0)
    rgb = np.zeros((h, w, 3), np.float32) + np.array([250, 248, 243], np.float32)
    rgb *= (1 + 0.01*fbm(h, w, seed, 3, 3))[..., None]
    rgb[border:border + ph.shape[0], border:border + ph.shape[1]] = ph
    a = torn_mask(w, h, seed, 5, "tlbr", 2) if torn else np.ones((h, w), np.float32)
    return sprite(rgb, a)

# ---------------------------------------------------------------- compositing
def put(dst, spr, cx, cy, s=1.0, rot=0.0, alpha=1.0, shadow=0.0, sdx=6, sdy=12, sblur=9):
    if alpha <= 0.003 or s <= 0.01: return
    h, w = spr.shape[:2]
    M = cv2.getRotationMatrix2D((w/2, h/2), rot, s); M[0, 2] += cx - w/2; M[1, 2] += cy - h/2
    c = M @ np.array([[0, w, 0, w], [0, 0, h, h], [1, 1, 1, 1]], np.float32)
    pad = int(sblur*2 + max(abs(sdx), abs(sdy))) if shadow else 2
    x0 = max(0, int(math.floor(c[0].min())) - pad); x1 = min(dst.shape[1], int(math.ceil(c[0].max())) + pad)
    y0 = max(0, int(math.floor(c[1].min())) - pad); y1 = min(dst.shape[0], int(math.ceil(c[1].max())) + pad)
    if x1 <= x0 or y1 <= y0: return
    M2 = M.copy(); M2[0, 2] -= x0; M2[1, 2] -= y0
    out = cv2.warpAffine(spr, M2, (x1 - x0, y1 - y0), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT, borderValue=(0, 0, 0, 0))
    reg = dst[y0:y1, x0:x1]
    if shadow:
        sh = cv2.GaussianBlur(out[..., 3], (0, 0), sblur); Ms = np.float32([[1, 0, sdx], [0, 1, sdy]])
        sh = cv2.warpAffine(sh, Ms, (sh.shape[1], sh.shape[0])); reg[..., :3] *= (1 - shadow*alpha*sh)[..., None]
    a = out[..., 3:4]*alpha; reg[..., :3] = reg[..., :3]*(1 - a) + out[..., :3]*a
    if reg.shape[2] == 4: reg[..., 3:4] = a + reg[..., 3:4]*(1 - a)

def put_persp(dst, spr, quad, alpha=1.0, shade=1.0):
    h, w = spr.shape[:2]; src = np.float32([[0, 0], [w, 0], [w, h], [0, h]]); q = np.float32(quad)
    x0 = max(0, int(q[:, 0].min()) - 2); x1 = min(dst.shape[1], int(q[:, 0].max()) + 2); y0 = max(0, int(q[:, 1].min()) - 2); y1 = min(dst.shape[0], int(q[:, 1].max()) + 2)
    if x1 <= x0 or y1 <= y0: return
    M = cv2.getPerspectiveTransform(src, q - np.float32([x0, y0]))
    out = cv2.warpPerspective(spr, M, (x1 - x0, y1 - y0), flags=cv2.INTER_LINEAR, borderValue=(0, 0, 0, 0))
    a = out[..., 3:4]*alpha; reg = dst[y0:y1, x0:x1]; reg[:] = reg*(1 - a) + out[..., :3]*shade*a

def darken_rect(dst, x0, y0, x1, y1, amt, blur=25):
    m = np.zeros(dst.shape[:2], np.float32); cv2.rectangle(m, (int(x0), int(y0)), (int(x1), int(y1)), 1.0, -1)
    m = cv2.GaussianBlur(m, (0, 0), blur); dst *= (1 - amt*m)[..., None]

# ---------------------------------------------------------------- ink text with write-on
@functools.lru_cache(None)
def text_sprite(txt, fname, size, col, wght=None, track=0):
    f = font(fname, size, wght); pad = int(size*0.35)
    d = ImageDraw.Draw(Image.new("L", (10, 10)))
    widths = []; x = 0
    for ch in txt:
        widths.append(x); x += d.textlength(ch, font=f) + track
    W = int(x) + 2*pad; asc, desc = f.getmetrics(); H = asc + desc + 2*pad
    im = Image.new("L", (W, H), 0); dd = ImageDraw.Draw(im)
    if track:
        for i, ch in enumerate(txt): dd.text((pad + widths[i], pad), ch, font=f, fill=255)
    else:
        dd.text((pad, pad), txt, font=f, fill=255)
    a = np.array(im, np.float32)/255
    rgb = np.zeros((H, W, 3), np.float32) + np.array(col, np.float32)
    return sprite(rgb, a), [pad + w for w in widths] + [pad + x], pad

def write(dst, txt, fname, size, col, cx, cy, prog=1.0, rot=0.0, alpha=1.0, wght=None, track=0, anchor="c", s=1.0):
    spr, xs, pad = text_sprite(txt, fname, size, tuple(col), wght, track)
    if prog <= 0: return spr.shape[1]
    if prog < 1:
        spr = spr.copy(); n = len(txt); k = prog*n; i = int(k); fr = k - i
        xr = xs[min(i, n)] + (xs[min(i + 1, n)] - xs[min(i, n)])*fr
        ramp = np.clip((xr - np.arange(spr.shape[1]))/14 + 0.5, 0, 1).astype(np.float32); spr[..., 3] *= ramp[None, :]
    w = spr.shape[1]*s
    if anchor == "l": cx = cx + w/2 - pad*s
    if anchor == "r": cx = cx - w/2 + pad*s
    put(dst, spr, cx, cy, s, rot, alpha); return spr.shape[1]

# ---------------------------------------------------------------- hand strokes
def jitter_path(pts, seed=1, amp=2.0, step=6):
    rng = np.random.default_rng(seed); out = []
    for (x0, y0), (x1, y1) in zip(pts[:-1], pts[1:]):
        n = max(2, int(math.hypot(x1 - x0, y1 - y0)/step))
        for i in range(n): k = i/n; out.append((x0 + (x1 - x0)*k, y0 + (y1 - y0)*k))
    out.append(pts[-1]); out = np.array(out, np.float32)
    nse = np.cumsum(rng.standard_normal((len(out), 2)), 0)*0.25; nse -= np.linspace(nse[0], nse[-1], len(out))
    return out + nse*amp/3

def stroke(dst, pts, prog, col, width=5, alpha=1.0, dash=0):
    if prog <= 0 or len(pts) < 2: return None
    seg = np.hypot(*np.diff(pts, axis=0).T); cum = np.concatenate([[0], np.cumsum(seg)]); L = cum[-1]*min(prog, 1)
    k = int(np.searchsorted(cum, L)); p = pts[:max(k, 1)].tolist()
    if 0 < k < len(pts):
        r = (L - cum[k - 1])/max(seg[k - 1], 1e-6); p.append(list(pts[k - 1] + (pts[k] - pts[k - 1])*r))
    p = np.array(p, np.float32)
    x0 = max(0, int(p[:, 0].min()) - width - 4); x1 = min(dst.shape[1], int(p[:, 0].max()) + width + 4)
    y0 = max(0, int(p[:, 1].min()) - width - 4); y1 = min(dst.shape[0], int(p[:, 1].max()) + width + 4)
    if x1 <= x0 or y1 <= y0: return p[-1]
    m = np.zeros((y1 - y0, x1 - x0), np.uint8); q = ((p - [x0, y0])*8).astype(np.int32)
    if dash:
        cum2 = np.concatenate([[0], np.cumsum(np.hypot(*np.diff(p, axis=0).T))])
        for i in range(len(q) - 1):
            if int(cum2[i]/dash) % 2 == 0: cv2.line(m, tuple(q[i]), tuple(q[i + 1]), 255, width, cv2.LINE_AA, 3)
    else:
        cv2.polylines(m, [q], False, 255, width, cv2.LINE_AA, 3)
    a = (m.astype(np.float32)/255*alpha)[..., None]; reg = dst[y0:y1, x0:x1, :3]; reg[:] = reg*(1 - a) + np.array(col, np.float32)*a
    return p[-1]

def arrow_head(dst, tip, prev, col, size=26, width=5, alpha=1.0):
    d = np.array(tip, np.float32) - np.array(prev, np.float32); d /= (np.linalg.norm(d) + 1e-6)
    for ang in (2.6, -2.6):
        c, s = math.cos(ang), math.sin(ang); v = np.array([d[0]*c - d[1]*s, d[0]*s + d[1]*c])
        stroke(dst, np.array([tip, tip + v*size], np.float32), 1, col, width, alpha)

def circle_path(cx, cy, rx, ry, turns=1.08, start=-2.2, seed=3):
    n = 90; th = np.linspace(start, start + 2*math.pi*turns, n); rng = np.random.default_rng(seed)
    w = 1 + 0.04*np.sin(th*2 + rng.uniform(0, 6))
    return jitter_path(np.stack([cx + rx*w*np.cos(th), cy + ry*w*np.sin(th)], 1), seed, 1.5)

# ---------------------------------------------------------------- icons (lucide, pen style)
@functools.lru_cache(None)
def icon(name, size=120, col=(34, 32, 30), sw=1.8):
    svg = open(os.path.join(ICONS, name + ".svg")).read().replace('stroke="currentColor"', 'stroke="#%02x%02x%02x"' % col)
    svg = svg.replace('width="24"', f'width="{size}"').replace('height="24"', f'height="{size}"').replace('stroke-width="2"', f'stroke-width="{sw}"')
    im = Image.open(io.BytesIO(bytes(resvg_py.svg_to_bytes(svg_string=svg)))).convert("RGBA"); a = np.array(im, np.float32)
    return np.dstack([a[..., :3], a[..., 3]/255])

def svg_png(path, width):
    s = open(path).read(); im = Image.open(io.BytesIO(bytes(resvg_py.svg_to_bytes(svg_string=s, width=width)))).convert("RGBA"); a = np.array(im, np.float32)
    return np.dstack([a[..., :3], a[..., 3]/255])
