"""Mac-samuel birthday founder film, The Living Paper Story. usage: film.py A|B|C [preview t1,t2,...]
Timing spine: the approved voiceover (word times from a local ASR pass, vo_words.json)."""
import sys, os, json, math, subprocess
import numpy as np, cv2
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import *

VER = sys.argv[1]; PREVIEW = sys.argv[2] if len(sys.argv) == 3 else None
OUT = ROOT + "/bday/out"; os.makedirs(OUT, exist_ok=True)
PH = SRC + "/photos/"
DUR = 190.5

STY = {
 "A": dict(base=(243, 238, 227), kind="plain", ink=(36, 33, 30), hand="caveat", hw=700, label="serif", subs=None, music="m1", product="full", accent=(176, 58, 40), pace=1.0),
 "B": dict(base=(247, 245, 238), kind="ruled", ink=(30, 42, 84), hand="kalam", hw=None, label="mono", subs="hand", music="m2", product="full", accent=(196, 64, 52), pace=0.55),
 "C": dict(base=(226, 211, 186), kind="plain", ink=(32, 27, 22), hand="caveat", hw=700, label="mono", subs="clean", music="m3", product="phone", accent=(150, 52, 36), pace=0.85),
}[VER]
INK = STY["ink"]; HAND = STY["hand"]; HW = STY["hw"]; LAB = STY["label"]; PACE = STY["pace"]
BG = paper(OW, OH, 11, STY["base"], STY["kind"])
BG2 = paper(OW, OH, 23, STY["base"], "plain" if STY["kind"] != "graph" else "plain")
SHEETBASE = (248, 245, 237) if VER != "C" else (240, 232, 214)

def hand(dst, txt, size, cx, cy, prog=1, rot=0, alpha=1, col=None, anchor="c", s=1.0):
    return write(dst, txt, HAND, size, col or INK, cx, cy, prog, rot, alpha, HW, 0, anchor, s)
def label(dst, txt, size, cx, cy, prog=1, rot=0, alpha=1, col=None, anchor="c"):
    return write(dst, txt, LAB, size, col or INK, cx, cy, prog, rot, alpha, 700 if LAB == "serif" else None, 2, anchor)
def wp(t, t0, dur):  # write progress
    return min(max((t - t0)/(dur*PACE), 0), 1)

def cam(f, z=1.0, cx=OW/2, cy=OH/2, rot=0.0, dx=0.0, dy=0.0):
    if abs(z - 1) < 1e-4 and not rot and not dx and not dy: return f
    M = cv2.getRotationMatrix2D((cx, cy), rot, z); M[0, 2] += dx; M[1, 2] += dy
    return cv2.warpAffine(f, M, (OW, OH), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)

# ---------------------------------------------------------------- assets
def P(n): return load_rgb(PH + n)
CLIP = []
cap = cv2.VideoCapture(SRC + "/video/20251208_105426_optimized_720p.mp4")
while len(CLIP) < 102:
    ok, fr = cap.read()
    if not ok: break
    CLIP.append(cv2.cvtColor(fr, cv2.COLOR_BGR2RGB))
def clip_at(tt):
    k = min(max(tt*30, 0), len(CLIP) - 1.001); i = int(k); a = k - i
    return CLIP[i].astype(np.float32)*(1 - a) + CLIP[i + 1].astype(np.float32)*a

INTRO = load_rgba(A + "/intro_cut2.png"); PIR = load_rgba(A + "/pirate_cut2.png"); HAT = load_rgba(A + "/ref_straw_hat_prop_reference.png")
ZUCK = load_rgba(A + "/ref_mark_zuckerberg_paper_portrait.png"); GATES = load_rgba(A + "/ref_bill_gates_paper_portrait.png"); MUSK = load_rgba(A + "/ref_elon_musk_paper_portrait.png")
PALM = load_rgba(A + "/ref_palmpay_logo_paper_reference.png"); TEMU = load_rgba(A + "/ref_temu_logo_paper_reference.png")
DOOD = [load_rgba(A + f"/doodle_{i}.png") for i in range(7)]
for d in DOOD: d[..., :3] = np.array(INK, np.float32)
PROG = load_rgb(SRC + "/reference/generated_visual_references/07_programming_paper_scraps_reference.png")
COMP = load_rgb(SRC + "/reference/generated_visual_references/08_vintage_computer_sketch_reference.png")
LOGO = svg_png("/home/user/Bounti/docs/design/export/assets/brand/wordmark.svg", 1400)
COIN = svg_png("/home/user/Bounti/docs/design/export/assets/brand/coin.svg", 160)
CROWN = svg_png("/home/user/Bounti/docs/design/export/assets/brand/crown.svg", 220)
LAND = cv2.cvtColor(cv2.imread(ROOT + "/bday/cap/L_landing.png"), cv2.COLOR_BGR2RGB)
PLAND = cv2.cvtColor(cv2.imread(ROOT + "/bday/cap/L_partnerland.png"), cv2.COLOR_BGR2RGB)
PWEL = load_rgb(ROOT + "/bday/cap/L_partners.png"); SIGNUP = load_rgb(ROOT + "/bday/cap/L_signup.png")

def scale_rgba(spr, w): return fit(spr, w=int(w))
INTRO_S = scale_rgba(INTRO, 940)
PIR_S = scale_rgba(PIR, 1080); HAT_S = scale_rgba(HAT, 520)
# head of the pirate photo: topmost alpha rows
_a = PIR_S[..., 3] > 0.5; _rows = np.where(_a.any(1))[0]; _top = _rows[0]
_band = _a[_top:_top + 60]; _xs = np.where(_band.any(0))[0]; HEAD_X = (_xs[0] + _xs[-1])/2; HEAD_TOP = _top
CLIPS3 = [scale_rgba(x, 330) for x in (ZUCK, GATES, MUSK)]
PALM_S = scale_rgba(PALM, 820); TEMU_S = scale_rgba(TEMU, 760)

def photo_card(name, w, seed, torn=False, bottom=None):
    return print_photo(P(name), w, 20 if not torn else 16, seed, torn, bottom)

TAPE = [tape(150 + 10*i, 44, 40 + i) for i in range(6)]

# ---------------------------------------------------------------- shared drawing
def sheet(w, h, seed, kind=None):
    return scrap(w, h, seed, SHEETBASE, kind or ("plain" if STY["kind"] != "ruled" else "ruled"), "tlbr", 4)

def taped(dst, spr, cx, cy, s=1, rot=0, alpha=1, tapes=(0,), shadow=0.35):
    put(dst, spr, cx, cy, s, rot, alpha, shadow)
    h, w = spr.shape[:2]
    for i, ti in enumerate(tapes):
        ang = math.radians(-rot); ox, oy = (-w*0.32 if i == 0 else w*0.32)*s, -h*0.5*s
        x = cx + ox*math.cos(ang) - oy*math.sin(ang); y = cy + ox*math.sin(ang) + oy*math.cos(ang)
        put(dst, TAPE[ti % len(TAPE)], x, y, 1, rot + (-28 if i == 0 else 24), alpha)

def drop_in(t, t0, dur=0.45, dist=160):
    k = spring(t - t0, dur*0.55); return min(1, max(0, (t - t0)/0.12)), (1 - k)*-dist, 1.08 - 0.08*min(1, k)

# ---------------------------------------------------------------- scenes
# 0: opening, clip on a taped print, date written
CLIP_CARD_W = 700
def sc_open(t):
    f = BG.copy(); z = 1 + 0.012*t
    img = clip_at(min(t*0.36, 2.45)); card = print_photo(img, CLIP_CARD_W, 26, 5, False, 70)
    k = eout(t/0.9)
    taped(f, card, OW/2, 780 + (1 - k)*60, 1, -2.2, min(1, t/0.35), (1, 2))
    hand(f, "09.12.2026", 112, OW/2, 1440, wp(t, 0.7, 1.7), -2)
    if t > 4.9:
        hand(f, "22", 170, 820, 1640, wp(t, 4.95, 0.45), 4, col=STY["accent"])
        stroke(f, circle_path(820, 1640, 120, 92, 1.1, -2.4, 7), wp(t, 5.4, 0.7), STY["accent"], 6)
    return cam(f, z)

# 1: beard joke: punch in on the print, pencil note
def sc_beard(t):
    f = sc_open(6.9 + 0*t) if False else None
    f = BG.copy(); img = clip_at(2.45); card = print_photo(img, CLIP_CARD_W, 26, 5, False, 70)
    taped(f, card, OW/2, 780, 1, -2.2, 1, (1, 2))
    hand(f, "09.12.2026", 112, OW/2, 1440, 1, -2)
    hand(f, "22", 170, 820, 1640, 1, 4, col=STY["accent"]); stroke(f, circle_path(820, 1640, 120, 92, 1.1, -2.4, 7), 1, STY["accent"], 6)
    # chin of the print sits near x=540, y~900 in frame
    z = 1 + 0.55*eout((t - 0.05)/(0.5*PACE)) - 0.55*s_((t - 3.0)/0.9)
    g = cam(f, z, 540, 700)
    if 0.55 < t < 3.05:
        a = min(1, (t - 0.55)/0.15)*(1 - s_((t - 2.85)/0.2))
        hand(g, "still no beard.", 92, 300, 1480, wp(t, 0.7, 0.9), -4, a)
        bx, by = 820, 1420; ink = INK
        stroke(g, jitter_path([(bx - 70, by - 40), (bx - 60, by + 30), (bx, by + 70), (bx + 60, by + 30), (bx + 70, by - 40)], 3, 2), wp(t, 0.9, 0.5), ink, 4, a)
        for i in range(6): stroke(g, jitter_path([(bx - 45 + i*18, by + 10), (bx - 48 + i*18, by + 40)], 9 + i, 1), wp(t, 1.1 + i*0.04, 0.15), ink, 3, a)
        stroke(g, jitter_path([(bx - 95, by - 60), (bx + 95, by + 95)], 4, 2), wp(t, 1.75, 0.25), STY["accent"], 6, a)
        if t > 1.75: hand(g, "sad.", 70, 820, 1560, wp(t, 1.8, 0.3), 6, a)
    return g

# 2: intro: real cutout, coiling arrow, MAC / Samuel
def sc_intro(t):
    f = BG2.copy(); k = eout(t/0.7); s = 0.97 + 0.03*s_(t/4.5)
    ih, iw = INTRO_S.shape[:2]
    put(f, INTRO_S, OW - iw*s/2 + 6, OH - ih*s/2 + 40 + (1 - k)*80, s, 0, min(1, t/0.3), 0.25, -10, 14, 14)
    path = [(250, 700), (300, 860)]
    for i in range(60):
        u = i/59; th = -math.pi/2 + u*2*math.pi*1.0; path.append((380 + 95*math.cos(th + math.pi), 1000 + 95*math.sin(th + math.pi)*1.1))
    path += [(470, 1090), (560, 1130), (640, 1140)]
    pts = jitter_path(path, 11, 2.2, 7); pr = wp(t, 0.15, 1.3); end = stroke(f, pts, pr, INK, 6)
    if pr >= 1: arrow_head(f, pts[-1], pts[-6], INK, 34, 6)
    hand(f, "MAC", 230, 300, 400, wp(t, 0.3, 0.7), -5)
    if t > 2.1: hand(f, "Samuel", 140, 330, 590, wp(t, 2.2, 0.8), -3)
    return cam(f, 1 + 0.01*t)

# 3: flipbook
PAGES = []
def mk_page(items, seed, note=None):
    pg = sheet(900, 1360, seed)
    for (name, w, x, y, rot) in items:
        c = photo_card(name, w, seed + len(name))
        taped(pg, c, x, y, 1, rot, 1, (seed % 5, seed % 5 + 1), 0.3)
    return pg, note
PAGE_DEF = [
    ([("IMG-20261201-WA0009.jpg", 720, 450, 420, -3), ("IMG-20251208-WA0291(1).jpg", 430, 560, 1000, 4)], 1.55),
    ([("IMG-20261205-WA0004.jpg", 640, 450, 690, 2)], 0.78),
    ([("IMG-20261206-WA0000.jpg", 660, 450, 680, -2)], 0.72),
    ([("IMG-20261206-WA0008.jpg", 560, 400, 640, -3), ("IMG-20261206-WA0005.jpg", 330, 690, 1050, 5)], 0.85),
    ([("IMG-20261206-WA0006.jpg", 600, 450, 690, 2)], 0.72),
    ([("20260113_103037.jpg", 600, 430, 520, -3), ("20251221_150306.jpg", 330, 660, 1030, 4)], 0.8),
    ([("IMG-20261206-WA0002.jpg", 640, 450, 690, -1)], 0.9),
]
for i, (it, d) in enumerate(PAGE_DEF): PAGES.append((mk_page(it, 60 + i*3)[0], d))
BACKPAGE = sheet(900, 1360, 99)
def sc_flip(t):
    f = BG.copy(); X0, Y0 = 120, 300; W, H = 900, 1360
    # stack thickness
    for j in range(5, 0, -1):
        darken_rect(f, X0 + j*3, Y0 + j*4, X0 + W + j*3, Y0 + H + j*4, 0.05, 6)
        f[Y0 + j*4 + H - 2:Y0 + j*4 + H, X0 + j*3:X0 + W + j*3] *= 0.9
    T = 0; idx = len(PAGES) - 1; lt = 0
    for i, (_, d) in enumerate(PAGES):
        if t < T + d: idx = i; lt = t - T; break
        T += d
    else: lt = t - T + PAGES[-1][1]
    d = PAGES[idx][1]; turn = 0.42
    nxt = PAGES[idx + 1][0] if idx + 1 < len(PAGES) else None
    if nxt is not None and lt > d - turn:
        put(f, nxt, X0 + W/2, Y0 + H/2, 1, 0, 1, 0.25)
        th = math.pi*s_((lt - (d - turn))/turn); c = math.cos(th); lift = 0.07*math.sin(th)
        xr = X0 + W*c; spr = PAGES[idx][0] if c > 0 else BACKPAGE
        quad = [(X0, Y0), (xr, Y0 - H*lift), (xr, Y0 + H + H*lift), (X0, Y0 + H)]
        if c < 0: quad = [(xr, Y0 - H*lift), (X0, Y0), (X0, Y0 + H), (xr, Y0 + H + H*lift)]
        darken_rect(f, X0, Y0, X0 + max(40, W*abs(c)*0.5), Y0 + H, 0.25*math.sin(th), 30)
        put_persp(f, spr, quad, 1, 0.78 + 0.22*abs(c))
    else:
        put(f, PAGES[idx][0], X0 + W/2, Y0 + H/2, 1, 0, 1, 0.25)
    return cam(f, 1.02 - 0.02*s_(t/6))

# 4: billion -> trillion, then pirate hat gag
MAC_SMILE = photo_card("20251101_170903.jpg", 330, 77)
def sc_money(t):  # t from 21.8
    f = BG2.copy()
    taped(f, MAC_SMILE, 820, 1520, 1, 6, min(1, t/0.3), (2,))
    hand(f, "$1", 190, 150, 780, wp(t, 0.8, 0.35), -3)
    hand(f, "BILLION", 170, 610, 790, wp(t, 1.2, 0.9), -3)
    if t > 3.7:
        sc_ = jitter_path([(390, 800), (520, 740), (640, 820), (760, 745), (850, 800)], 6, 3)
        stroke(f, sc_, wp(t, 3.75, 0.45), STY["accent"], 9)
        hand(f, "TRILLION", 190, 600, 560, wp(t, 5.1, 0.9), -5, col=STY["accent"])
        stroke(f, jitter_path([(380, 640), (840, 625)], 8, 2), wp(t, 6.1, 0.3), STY["accent"], 6)
    return cam(f, 1 + 0.012*t)
def sc_pirate(t):  # t from 28.0
    f = BG.copy(); s = 1.0; ph, pw = PIR_S.shape[:2]; cx, cy = OW/2, 800 + ph/2
    put(f, PIR_S, cx, cy + (1 - eout(t/0.4))*60, s, 0, min(1, t/0.2), 0.25, -10, 14, 14)
    hx = cx - pw/2 + HEAD_X; hy = cy - ph/2 + HEAD_TOP + 150
    k = spring(t - 0.1, 0.22); y = lerp(-300, hy, min(1, k)) if t > 0.1 else -400
    put(f, HAT_S, hx, y, 1.55, -5, 1, 0.3, -6, 16, 12)
    for i, (di, x, yy, sc, r) in enumerate([(1, 240, 360, 0.42, -8), (0, 860, 330, 0.36, 6), (2, 170, 1060, 0.4, -4)]):
        a = min(1, max(0, (t - 0.45 - i*0.28)/0.12))
        put(f, DOOD[di], x, yy, sc*(1.25 - 0.25*min(1, a)), r, a)
    hand(f, "KING OF THE PIRATES", 92, OW/2, 600, wp(t, 0.6, 1.5), -4)
    return f

# 5: founder clippings
MAC_CLOSE = photo_card("20260207_144154.jpg", 400, 81)
def sc_founders(t):  # from 30.4
    f = BG.copy(); T = [0.25, 1.45, 2.35]; pos = [(270, 640, -6), (800, 700, 5), (540, 1230, -2)]
    names = [CLIPS3[0], CLIPS3[1], CLIPS3[2]]
    out = s_((t - 4.6)/0.8)
    for i in range(3):
        a, dy, sc = drop_in(t, T[i], 0.4, 140)
        x, y, r = pos[i]; x2 = x + (x - OW/2)*0.55*out; y2 = y + (y - 900)*0.25*out
        put(f, names[i], x2, y2 + dy, sc*(1 - 0.12*out), r, a, 0.35)
        if t > T[i] + 0.3:
            h = names[i].shape[0]*(1 - 0.12*out); ang = math.radians(-r)
            ux, uy = x2, y2 + h*0.5 + 22
            stroke(f, jitter_path([(ux - 120, uy), (ux + 120, uy + 4)], 20 + i, 2), wp(t, T[i] + 0.35, 0.35), STY["accent"], 5)
    if t > 4.6:
        a, dy, sc = drop_in(t, 4.7, 0.45, 120); taped(f, MAC_CLOSE, OW/2, 880 + dy, sc, 2, a, (0, 3))
    return cam(f, 1 + 0.008*t)

# 6: technology / programming
PROG_S = scrap(980, 653, 31, SHEETBASE); PROG_S[..., :3] = fit(PROG, 1004, 677)[12:665, 12:992] if False else cv2.resize(PROG, (PROG_S.shape[1], PROG_S.shape[0]))
COMP_S = scrap(760, 506, 33, SHEETBASE); COMP_S[..., :3] = cv2.resize(COMP, (COMP_S.shape[1], COMP_S.shape[0]))
DESK = photo_card("20260202_124525.jpg", 560, 85)
def sc_tech(t):  # from 36.4
    f = BG2.copy()
    a, dy, sc = drop_in(t, 0.1, 0.45, 120); put(f, PROG_S, OW/2, 520 + dy, sc, -3, a, 0.3)
    if t > 2.3:
        a, dy, sc = drop_in(t, 2.4, 0.45, 120); put(f, COMP_S, 600, 1120 + dy, sc, 4, a, 0.35)
    if t > 3.7:
        stroke(f, circle_path(330, 430, 190, 120, 1.1, -2.6, 5), wp(t, 3.75, 0.6), STY["accent"], 6)
    if t > 4.6:
        a, dy, sc = drop_in(t, 4.65, 0.45, 140); taped(f, DESK, 380, 1500 + dy, sc, -5, a, (1, 4))
    return cam(f, 1 + 0.01*t)

# 7: real life, full bleed, gentle push
def full_photo(name, fy=0.4):
    return cover(P(name), OW + 80, OH + 140, 0.5, fy)
REAL1 = full_photo("20260202_124502.jpg", 0.3); REAL1b = full_photo("IMG-20261206-WA0002.jpg", 0.35); REAL2b = full_photo("20251206_144127_1.jpg", 0.45); REAL2 = full_photo("IMG-20251107-WA0020_1.jpg", 0.35)
REAL3 = full_photo("20251221_150306.jpg", 0.45); REAL4 = full_photo("20260113_103037.jpg", 0.5); REAL5 = full_photo("20251101_170903.jpg", 0.3)
def real(img, t, dur, z0=1.0, z1=1.06, dx=0):
    k = t/max(dur, 0.1); z = lerp(z0, z1, k)
    M = cv2.getRotationMatrix2D((img.shape[1]/2, img.shape[0]/2), 0, z); M[0, 2] += -40 + dx*k; M[1, 2] += -70
    return cv2.warpAffine(img, M, (OW, OH), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)
def sc_real1(t):
    if VER == "B": return real(REAL1, t, 2.5, 1.0, 1.08) if t < 2.45 else real(REAL1b, t - 2.45, 2.5, 1.08, 1.0)
    return real(REAL1, t, 4.9)
def sc_real2(t):
    if VER == "B": return real(REAL2, t, 2.6, 1.0, 1.08) if t < 2.55 else real(REAL2b, t - 2.55, 2.6, 1.08, 1.0)
    return real(REAL2, t, 5.2, 1.04, 1.0)

# 8: "And I'm starting with Bounti"
LOGO_CARD = scrap(820, 300, 51, SHEETBASE)
put(LOGO_CARD, fit(LOGO, w=640), 410, 150, 1, 0, 1)
def sc_start(t):  # from 53.0
    f = BG.copy(); a, dy, sc = drop_in(t, 0.25, 0.5, 200)
    put(f, LOGO_CARD, OW/2, 900 + dy, sc, -2, a, 0.35); return cam(f, 1 + 0.01*t)

# 9: PalmPay / OPay
OPAY = scrap(360, 150, 55, SHEETBASE)
write(OPAY, "OPay", "mono", 84, INK, 180, 75)
def sc_palm(t):  # from 55.3
    f = BG2.copy()
    hand(f, "a couple of years back...", 84, OW/2, 330, wp(t, 0.5, 1.2), -3)
    if t > 2.7:
        a, dy, sc = drop_in(t, 2.8, 0.45, 160); put(f, PALM_S, OW/2, 760 + dy, sc, -2, a, 0.35)
    if t > 4.1:
        hand(f, "referral campaigns", 76, 430, 1060, wp(t, 4.2, 1.0), 3)
        p = jitter_path([(700, 1030), (780, 980), (800, 900)], 12, 2); stroke(f, p, wp(t, 5.1, 0.35), INK, 5)
        if t > 5.45: arrow_head(f, p[-1], p[-4], INK, 24, 5)
    if t > 7.1:
        q = [(820, 1300), (830, 1230), (900, 1210), (950, 1260), (930, 1330), (880, 1370), (875, 1440)]
        stroke(f, jitter_path(q, 13, 2), wp(t, 7.15, 0.6), STY["accent"], 8)
        if t > 7.8: stroke(f, circle_path(877, 1500, 8, 8, 1.0, 0, 3), 1, STY["accent"], 12)
    if t > 9.6:
        a, dy, sc = drop_in(t, 9.75, 0.4, 140); put(f, OPAY, 330, 1340 + dy, sc, 4, a, 0.35)
    return cam(f, 1 + 0.01*t)

# 10-11: DMs and the sister's link
MSGS = ["Help me sign up", "Use my referral link", "Have you joined yet?", "Check this out", "Sign up with my link", "Join me here", "Use my referral link", "Have you signed up?"]
MCARDS = []
for i, m in enumerate(MSGS):
    rng = np.random.default_rng(300 + i); w = 520 + int(rng.integers(0, 140)); c = scrap(w, 170, 310 + i, (250, 248, 240) if i % 2 else SHEETBASE, "plain", "tlbr", 6)
    stroke(c, circle_path(70, 85, 26, 26, 1.0, 0, 4 + i), 1, INK, 3)
    write(c, m, "kalam_r" if i % 3 == 0 else HAND, 58 if HAND == "caveat" else 46, INK, 120, 85, 1, 0, 1, HW if i % 3 else None, 0, "l")
    MCARDS.append(c)
MPOS = [(330, 520, -7), (720, 690, 5), (380, 880, 3), (700, 1080, -4), (330, 1270, 6), (720, 1440, -3), (420, 1620, 4), (690, 360, 3)]
MT = [1.6, 3.6, 5.6, 6.4, 7.5, 8.3, 9.0, 9.4]
SISTER = 6
def sc_dms(t):  # from 66.4, runs to 85.6
    f = BG.copy()
    for i in range(8):
        if t < MT[i]: continue
        a, dy, sc = drop_in(t, MT[i], 0.35, 120); x, y, r = MPOS[i]
        if i != SISTER:
            go = ein((t - (10.4 + i*0.12))/0.55); x += (-1 if x < OW/2 else 1)*go*900; r += go*25
        else:
            mv = s_((t - 13.1)/0.6); x = lerp(x, OW/2, mv); y = lerp(y, 820, mv); r = lerp(r, -2, mv); sc *= 1 + 0.25*mv
        put(f, MCARDS[i], x, y + dy, sc, r, a, 0.3)
    if t > 13.6:
        hand(f, "older sister", 96, 380, 1130, wp(t, 13.7, 0.9), -4, col=STY["accent"])
        p = jitter_path([(520, 1090), (600, 1020), (640, 960)], 14, 2); stroke(f, p, wp(t, 14.5, 0.3), STY["accent"], 5)
        if t > 14.8: arrow_head(f, p[-1], p[-4], STY["accent"], 22, 5)
    if t > 16.8: hand(f, "fine.", 110, 760, 1330, wp(t, 16.85, 0.4), 6)
    if t > 18.2: stroke(f, jitter_path([(830, 790), (870, 840), (960, 720)], 15, 2), wp(t, 18.25, 0.35), INK, 9)
    return cam(f, 1 + 0.006*t)

# 12-13: Temu overload, caved, Guilty!
def feed_card(seed):
    rng = np.random.default_rng(seed); w, h = 250, 420; c = np.zeros((h, w, 3), np.float32) + rng.uniform(40, 80)
    c += np.array([rng.uniform(0, 30), rng.uniform(0, 20), rng.uniform(0, 30)], np.float32)
    m = np.zeros((h, w), np.float32); cv2.rectangle(m, (6, 6), (w - 6, h - 6), 1, -1); m = cv2.GaussianBlur(m, (5, 5), 0)
    tri = np.array([[w//2 - 24, h//2 - 34], [w//2 - 24, h//2 + 34], [w//2 + 34, h//2]], np.int32); cv2.fillPoly(c, [tri], (235, 235, 235), cv2.LINE_AA)
    for k in range(3): cv2.line(c, (22, h - 80 + k*20), (int(22 + rng.uniform(80, 190)), h - 80 + k*20), (190, 190, 190), 6, cv2.LINE_AA)
    return sprite(c, m)
def link_card(seed):
    c = scrap(380, 120, seed, (250, 248, 240), "plain", "tlbr", 5); put(c, icon("link", 60, INK), 60, 60, 1, 0, 1)
    for k in range(2): stroke(c, jitter_path([(110, 46 + k*30), (110 + 200 - k*60, 46 + k*30)], seed + k, 1), 1, (120, 120, 120), 6)
    return c
def bubble(seed):
    rng = np.random.default_rng(seed); w, h = 300, 130; c = np.zeros((h + 20, w, 3), np.float32) + np.array([225, 245, 225] if seed % 2 else [250, 250, 250], np.float32)
    m = np.zeros((h + 20, w), np.float32); cv2.rectangle(m, (0, 0), (w, h), 1, -1)
    cv2.fillPoly(m, [np.array([[30, h - 2], [60, h - 2], [26, h + 18]], np.int32)], 1)
    for k in range(2): cv2.line(c, (24, 40 + k*40), (int(24 + rng.uniform(120, 250)), 40 + k*40), (150, 150, 150), 7, cv2.LINE_AA)
    return sprite(c, cv2.GaussianBlur(m, (3, 3), 0))
CLUTTER = []
rngc = np.random.default_rng(7)
for i in range(26):
    kind = ["feed", "link", "bubble"][i % 3]; spr = feed_card(500 + i) if kind == "feed" else link_card(600 + i) if kind == "link" else bubble(700 + i)
    ang = rngc.uniform(0, 2*math.pi); rr = rngc.uniform(260, 620)
    CLUTTER.append((spr, OW/2 + math.cos(ang)*rr*0.9, 1000 + math.sin(ang)*rr*1.2, rngc.uniform(-14, 14), 3.1 + i*0.4))
GUILTY = scrap(560, 220, 71, SHEETBASE)
def sc_temu(t):  # from 85.6, runs to 104.9
    f = BG2.copy(); frz = 15.7; fall = s_((t - frz)/0.9)
    jit = 0 if t > frz else (4*math.sin(t*41) if 12.8 < t < frz else 0)
    for i, (spr, x, y, r, t0) in enumerate(CLUTTER):
        if t < t0: continue
        a, dy, sc = drop_in(t, t0, 0.3, 90)
        yy = y + dy + fall*(1300 + i*25); rr = r + fall*(i % 5 - 2)*14
        put(f, spr, x + jit*((i % 3) - 1), yy, sc*0.92, rr, a*(1 - 0.0*fall), 0.3)
    a, dy, sc = drop_in(t, 0.4, 0.45, 160); put(f, TEMU_S, OW/2, 520 + dy + jit, sc, 2, a, 0.35)
    if t > 18.4:
        k = spring(t - 18.45, 0.16); g = GUILTY.copy(); write(g, "GUILTY!", "mono" if LAB == "mono" else "serif", 92, STY["accent"], 280, 110, 1, 0, 1, 700 if LAB == "serif" else None, 4)
        put(f, g, OW/2, 1180, 1.5 - 0.5*min(k, 1), -5, min(1, (t - 18.45)/0.06), 0.4)
    return cam(f, 1 + 0.008*t)

# 14: idea / network diagram on a clean sheet
NODES = {"biz": (540, 420), "person": (540, 860), "f1": (260, 1180), "f2": (540, 1260), "f3": (820, 1180), "m1": (130, 1560), "m2": (330, 1640), "m3": (540, 1680), "m4": (750, 1640), "m5": (950, 1560)}
def draw_net(f, t, coin=True):
    st = INK
    def node(key, ic, t0, size=110, lab=None, lab_y=0, ls=64):
        if t < t0: return
        x, y = NODES[key]; a = min(1, (t - t0)/0.15)
        stroke(f, circle_path(x, y, size*0.75, size*0.75, 1.05, -1.8, hash(key) % 50), wp(t, t0, 0.35), st, 4)
        put(f, icon(ic, int(size*0.9), st), x, y, 1, 0, a)
        if lab: hand(f, lab, ls, x, y + lab_y, wp(t, t0 + 0.2, 0.5))
    def link(a_, b_, t0, dash=0):
        (x0, y0), (x1, y1) = NODES[a_], NODES[b_]; d = math.hypot(x1 - x0, y1 - y0); ux, uy = (x1 - x0)/d, (y1 - y0)/d
        p0 = (x0 + ux*95, y0 + uy*95); p1 = (x1 - ux*95, y1 - uy*95); pts = jitter_path([p0, ((p0[0] + p1[0])/2 + uy*20, (p0[1] + p1[1])/2 - ux*20), p1], hash(a_ + b_) % 90, 2)
        pr = wp(t, t0, 0.4); stroke(f, pts, pr, st, 4, 1, dash)
        if pr >= 1: arrow_head(f, pts[-1], pts[-5], st, 20, 4)
    node("biz", "store", 5.6, 130, "BUSINESS / PRODUCT", -150)
    link("biz", "person", 6.3); node("person", "user", 6.6, 120, "PERSON", 125, 56)
    for k in ("f1", "f2", "f3"): link("person", k, 7.1 + 0.1*int(k[1]))
    for k in ("f1", "f2", "f3"): node(k, "users", 7.3 + 0.1*int(k[1]), 96)
    if t > 7.8: hand(f, "friends / trusted network", 58, 540, 1395, wp(t, 7.8, 0.6))
    for i, (a_, b_) in enumerate([("f1", "m1"), ("f1", "m2"), ("f2", "m3"), ("f3", "m4"), ("f3", "m5")]): link(a_, b_, 8.1 + i*0.08, 14)
    for i, k in enumerate(("m1", "m2", "m3", "m4", "m5")): node(k, "user", 8.3 + i*0.08, 70)
    if t > 8.7: hand(f, "more people", 58, 540, 1800, wp(t, 8.7, 0.5))
    if coin and t > 9.0:
        k = s_((t - 9.0)/1.3); (x0, y0), (x1, y1) = NODES["biz"], NODES["person"]
        put(f, COIN, lerp(x0 + 150, x1 + 150, k), lerp(y0, y1, k), 0.6, 0, min(1, (t - 9.0)/0.2))
        if t > 9.1: stroke(f, jitter_path([(x0 + 150, y0 + 60), (x1 + 150, y1 - 60)], 77, 2), wp(t, 9.1, 1.2), STY["accent"], 4, 1, 12)
IDEA_T0 = 104.9
def sc_idea(t):  # from 104.9
    f = BG.copy(); s = sheet(1000, 1820, 88)
    put(f, s, OW/2, OH/2 + 20, 1, 0, 1, 0.25)
    if 1.4 < t < 5.0:
        a = 1 - s_((t - 4.6)/0.4); cx, cy = 540, 840
        for i in range(8):
            ang = i*math.pi/4; stroke(f, jitter_path([(cx + 60*math.cos(ang), cy + 60*math.sin(ang)), (cx + 110*math.cos(ang), cy + 110*math.sin(ang))], 30 + i, 1), wp(t, 1.5 + i*0.03, 0.2), STY["accent"], 6, a)
        hand(f, "click.", 120, cx, cy, wp(t, 1.6, 0.4), -4, a)
    draw_net(f, t)
    return f

# 15: crumple and the real logo
def voronoi_shade(w, h, n, seed):
    rng = np.random.default_rng(seed); sw, sh = w//4, h//4; pts = rng.uniform(0, 1, (n, 2))*[sw, sh]
    yy, xx = np.mgrid[0:sh, 0:sw]; d = (xx[..., None] - pts[:, 0])**2 + (yy[..., None] - pts[:, 1])**2; lab = d.argmin(-1)
    val = rng.uniform(-1, 1, n)[lab].astype(np.float32); edge = (cv2.Laplacian(lab.astype(np.float32), cv2.CV_32F) != 0).astype(np.float32)
    val = cv2.resize(val, (w, h), interpolation=cv2.INTER_NEAREST); edge = cv2.resize(cv2.GaussianBlur(edge, (3, 3), 0), (w, h))
    return cv2.GaussianBlur(val, (0, 0), 2) + 1.4*edge
CH, CW = sheet(1000, 1820, 88).shape[:2]
CSHADE = voronoi_shade(CW, CH, 70, 5); CDX = fbm(CH, CW, 61, 4, 3)*CW*0.22; CDY = fbm(CH, CW, 62, 4, 3)*CH*0.22
CSHADE = np.clip(cv2.GaussianBlur(CSHADE, (0, 0), 1.5), -1, 1.6)
LOGO_SHEET = sheet(1000, 1820, 88).copy(); put(LOGO_SHEET, fit(LOGO, w=720), CW/2, CH/2 - 60, 1, 0, 0.94)
def net_sheet(t_end=12):
    s = sheet(1000, 1820, 88).copy(); tmp = np.zeros((OH, OW, 3), np.float32); tmp[:] = 0
    canvas = BG.copy(); put(canvas, s, OW/2, OH/2 + 20, 1, 0, 1, 0); draw_net(canvas, t_end, coin=True)
    y0 = int(OH/2 + 20 - CH/2); x0 = int(OW/2 - CW/2)
    s[..., :3] = canvas[max(0, y0):y0 + CH, x0:x0 + CW] if y0 >= 0 else s[..., :3]
    return s
NET_SHEET = None
def crumple(sheet_spr, c, residual):
    yy, xx = np.mgrid[0:CH, 0:CW].astype(np.float32); cx, cy = CW/2, CH/2; sc = 1 - 0.74*c
    mx = cx + (xx - cx)/sc + CDX*c; my = cy + (yy - cy)/sc + CDY*c
    out = cv2.remap(sheet_spr, mx, my, cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT, borderValue=(0, 0, 0, 0))
    sh = cv2.remap(CSHADE, mx, my, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)
    shade = 1 - (residual*0.035 + 0.16*c)*sh - 0.04*c
    rgb = out[..., :3]*shade[..., None]; a = out[..., 3]
    if c > 0.35:
        k = s_((c - 0.35)/0.45); th = np.arctan2(yy - cy, xx - cx); R = min(CW, CH)*0.5*sc*1.15*(1 + 0.12*np.sin(th*5 + 1) + 0.07*np.sin(th*9))
        dist = np.hypot(xx - cx, yy - cy); ball = np.clip((R - dist)/6, 0, 1)
        sph = np.clip(1 - (dist/np.maximum(R, 1))**2, 0, 1)**0.5
        fill = np.array(SHEETBASE, np.float32)*(0.72 + 0.28*sph)[..., None]*(1 - 0.12*sh)[..., None]
        rgb = rgb*(1 - k*ball)[..., None] + fill*(k*ball)[..., None]; a = np.maximum(a*(1 - k*(1 - ball)), ball*k)
    return np.dstack([rgb, a])
def sc_crumple(t):  # from 115.55
    global NET_SHEET
    if NET_SHEET is None: NET_SHEET = net_sheet()
    f = BG.copy()
    if t < 1.0: c = s_(t/0.95); spr = NET_SHEET; res = 0
    elif t < 1.4: c = 1.0; spr = NET_SHEET; res = 0
    else: c = 1 - s_((t - 1.35)/0.75); spr = LOGO_SHEET; res = 1
    out = crumple(spr, c, res)
    bounce = 30*math.sin(min(max((t - 0.95)/0.45, 0), 1)*math.pi)
    put(f, out, OW/2, OH/2 + 20 - bounce, 1, 6*c, 1, 0.35 + 0.15*c, 8, 18, 16)
    if t > 2.55: hand(f, "an idea worth building", 72, OW/2, 1500, wp(t, 2.6, 0.9), -2)
    return f

# 16-18: product world, live earnbounti.com captures
def cap_view(img, ycss, scale=2.5, h=OH):
    y = int(ycss*scale); y = min(max(y, 0), img.shape[0] - h); return img[y:y + h].astype(np.float32)
def keyed(t, keys):
    for (t0, y0), (t1, y1) in zip(keys[:-1], keys[1:]):
        if t < t1: return lerp(y0, y1, s_((t - t0)/max(t1 - t0, 0.01))*1.0 if t > t0 else 0)
    return keys[-1][1]
def scroll_y(t, keys):
    if t <= keys[0][0]: return keys[0][1]
    for (t0, y0), (t1, y1) in zip(keys[:-1], keys[1:]):
        if t0 <= t < t1: return lerp(y0, y1, s_((t - t0)/max(t1 - t0, 0.01)))
    return keys[-1][1]
PHONE = None
def phone_frame(screen):
    f = BG.copy(); W, H, R = 860, 1760, 70; x0, y0 = (OW - W)//2, (OH - H)//2
    darken_rect(f, x0 + 10, y0 + 30, x0 + W + 10, y0 + H + 30, 0.35, 30)
    m = np.zeros((OH, OW), np.uint8); cv2.rectangle(m, (x0 + R, y0), (x0 + W - R, y0 + H), 255, -1); cv2.rectangle(m, (x0, y0 + R), (x0 + W, y0 + H - R), 255, -1)
    for cx, cy in [(x0 + R, y0 + R), (x0 + W - R, y0 + R), (x0 + R, y0 + H - R), (x0 + W - R, y0 + H - R)]: cv2.circle(m, (cx, cy), R, 255, -1, cv2.LINE_AA)
    body = cv2.GaussianBlur(m, (3, 3), 0).astype(np.float32)/255; f = f*(1 - body[..., None]) + np.array([18, 18, 20], np.float32)*body[..., None]
    sw, sh = W - 36, H - 36; sc = cv2.resize(screen, (sw, int(screen.shape[0]*sw/screen.shape[1])), interpolation=cv2.INTER_AREA)[:sh]
    sm = cv2.erode(m, np.ones((37, 37), np.uint8)); sm = cv2.GaussianBlur(sm, (3, 3), 0).astype(np.float32)/255
    reg = f[y0 + 18:y0 + 18 + sc.shape[0], x0 + 18:x0 + 18 + sw]; mm = sm[y0 + 18:y0 + 18 + sc.shape[0], x0 + 18:x0 + 18 + sw, None]
    reg[:] = reg*(1 - mm) + sc*mm
    return f
def product(img, ycss, scale=2.5):
    if STY["product"] == "phone":
        return phone_frame(cap_view(img, ycss, scale, int(OH*1.27)))
    return cap_view(img, ycss, scale)
def sc_aud(txt, t, arrow=True):
    f = BG2.copy(); label(f, txt, 70, OW/2, 820, wp(t, 0.1, 0.6))
    stroke(f, circle_path(OW/2, 820, 380, 110, 1.05, -2.6, 41), wp(t, 0.55, 0.5), STY["accent"], 6)
    if arrow:
        p = jitter_path([(OW/2, 980), (OW/2 + 30, 1150), (OW/2, 1320)], 42, 2); stroke(f, p, wp(t, 0.8, 0.35), INK, 6)
        if t > 1.15: arrow_head(f, p[-1], p[-5], INK, 30, 6)
    return f
def sc_biz_label(t): return sc_aud("FOR BUSINESSES", t)
PKEYS = [(0, 0), (3.2, 0), (4.4, 3560), (7.8, 3560), (8.8, 4560), (10.4, 4560), (11.2, 5280), (13.3, 5280), (14.2, 13880)]
def sc_partner(t): return product(PLAND, scroll_y(t, PKEYS))  # from 120.0
URLC = scrap(940, 200, 91, SHEETBASE)
def url_scene(t, url, shot):
    f = BG.copy(); a, dy, sc = drop_in(t, 0.05, 0.4, 120)
    taped(f, print_photo(shot, 600, 18, 93), OW/2, 820 + dy, sc*0.95, 2, a, (0, 2))
    a2, dy2, sc2 = drop_in(t, 0.35, 0.4, 120); u = URLC.copy(); write(u, url, "inter", 64 if len(url) > 18 else 80, INK, 470, 100, 1, 0, 1, 700)
    put(f, u, OW/2, 1560 + dy2, sc2, -2, a2, 0.35)
    return cam(f, 1 + 0.01*t)
def sc_purl(t): return url_scene(t, "partners.earnbounti.com", PWEL)
def sc_you_label(t): return sc_aud("FOR YOU", t)
HKEYS = [(0, 0), (2.0, 0), (2.9, 4980), (4.7, 4980), (5.8, 3920), (7.6, 3920), (8.6, 4090), (10.3, 4090)]
def sc_hunter(t): return product(LAND, scroll_y(t, HKEYS))  # from 139.8
def sc_hunters(t):  # from 150.1
    f = BG.copy()
    hand(f, "HUNTERS", 210, OW/2, 760, wp(t, 1.6, 0.7), -3)
    if t > 2.8: hand(f, "get it?", 96, 760, 980, wp(t, 2.85, 0.4), 6, col=STY["accent"])
    if t > 3.7:
        a, dy, sc = drop_in(t, 3.75, 0.45, 140); put(f, fit(LOGO, w=620), OW/2, 1260 + dy, sc, -2, a, 0.15)
        put(f, CROWN, OW/2 + 300, 1110 + dy, 0.55, 14, a)
        hand(f, "Hunters", 150, OW/2 + 40, 1460, wp(t, 4.7, 0.6), -3)
    return cam(f, 1 + 0.01*t)
def sc_hurl(t): return url_scene(t, "earnbounti.com", SIGNUP)
CKEYS = [(0, 3180), (2.6, 3180)]
def sc_cash(t): return product(LAND, scroll_y(t, CKEYS))  # from 158.5

# 19: journey
def sc_journey1(t): return real(REAL3, t, 2.9, 1.0, 1.07)
def sc_journey2(t): return real(REAL4, t, 2.7, 1.06, 1.0)

# 20: birthday request
SCRAP_PH = [("IMG-20251209-WA0027.jpg", 300, 210, 300, -8), ("20251101_170903.jpg", 260, 860, 320, 7), ("IMG-20261201-WA0009.jpg", 300, 520, 240, 3)]
SCARDS = [photo_card(n, w, 400 + i) for i, (n, w, x, y, r) in enumerate(SCRAP_PH)]
def stamp(txt, size=96):
    c = scrap(int(len(txt)*size*(0.62 if LAB == "mono" else 0.8)) + 120, int(size*1.7), 500 + len(txt), SHEETBASE, "plain", "tlbr", 4)
    h, w = c.shape[:2]; m = np.zeros((h, w), np.float32); cv2.rectangle(m, (34, 26), (w - 34, h - 26), 1, 6, cv2.LINE_AA)
    rgb = c[..., :3]; col = np.array(STY["accent"], np.float32); rgb[:] = rgb*(1 - m[..., None]*0.9) + col*m[..., None]*0.9
    write(c, txt, "mono" if LAB == "mono" else "serif", size, STY["accent"], w/2, h/2, 1, 0, 1, 700 if LAB == "serif" else None, 3)
    grit = (fbm(h, w, len(txt), 3, 12) > 0.55).astype(np.float32)*0.35; c[..., :3] = c[..., :3]*(1 - grit[..., None]) + np.array(SHEETBASE, np.float32)*grit[..., None]
    return c
STAMPS = {k: stamp(k) for k in ("SHARE", "REPOST", "LIKE")}; STAMP_Q = stamp("WHAT ARE YOU BUILDING?", 60)
def sc_cta(t):  # from 166.6
    f = BG.copy()
    for i, (n, w, x, y, r) in enumerate(SCRAP_PH):
        a, dy, sc = drop_in(t, 0.1 + i*0.22, 0.4, 100); taped(f, SCARDS[i], x, y + dy, sc, r, a, (i % 4,))
    hand(f, "MY BIRTHDAY GIFT?", 88, OW/2, 620, wp(t, 1.8, 1.4), -3)
    for k, (key, tt, x, y, r) in enumerate([("SHARE", 4.6, 330, 900, -6), ("REPOST", 5.3, 700, 1050, 5), ("LIKE", 6.2, 380, 1220, -3)]):
        if t > tt:
            kk = spring(t - tt, 0.14); put(f, STAMPS[key], x, y, 1.4 - 0.4*min(kk, 1), r, min(1, (t - tt)/0.05), 0.35)
    if t > 11.9:
        kk = spring(t - 11.95, 0.14); put(f, STAMP_Q, OW/2, 1420, 1.05 - 0.3*min(kk, 1), -2, min(1, (t - 11.95)/0.05), 0.35)
    return cam(f, 1 + 0.003*t)
def sc_delusional(t): return real(REAL5, t, 2.9, 1.0, 1.05)
def sc_end(t):  # from 185.3
    f = BG2.copy(); hand(f, "HAPPY BIRTHDAY, MAC.", 128, OW/2, 820, wp(t, 0.25, 1.6), -3)
    a = s_((t - 2.2)/0.6); put(f, fit(LOGO, w=520), OW/2, 1180, 1, 0, a)
    f = cam(f, 1 + 0.008*t)
    if t > 4.6: f *= 1 - s_((t - 4.6)/0.6)
    return f

SCENES = [  # (start, end, fn, transition in)
    (0.0, 6.9, sc_open, "cut"), (6.9, 10.85, sc_beard, "cut"), (10.85, 15.55, sc_intro, "tear"), (15.55, 21.8, sc_flip, "tear"),
    (21.8, 28.0, sc_money, "tear"), (28.0, 30.4, sc_pirate, "fade"), (30.4, 36.4, sc_founders, "tear"), (36.4, 42.95, sc_tech, "tear"),
    (42.95, 47.95, sc_real1, "fade"), (47.95, 53.05, sc_real2, "fade"), (53.05, 55.25, sc_start, "fade"), (55.25, 66.4, sc_palm, "tear"),
    (66.4, 85.55, sc_dms, "tear"), (85.55, 104.9, sc_temu, "tear"), (104.9, 115.55, sc_idea, "tear"), (115.55, 118.55, sc_crumple, "cut"),
    (118.55, 120.0, sc_biz_label, "tear"), (120.0, 134.9, sc_partner, "tear"), (134.9, 138.3, sc_purl, "tear"),
    (138.3, 139.8, sc_you_label, "tear"), (139.8, 150.05, sc_hunter, "tear"), (150.05, 155.85, sc_hunters, "tear"), (155.85, 158.5, sc_hurl, "tear"),
    (158.5, 161.2, sc_cash, "tear"), (161.2, 164.1, sc_journey1, "fade"), (164.1, 166.6, sc_journey2, "fade"), (166.6, 182.45, sc_cta, "tear"),
    (182.45, 185.3, sc_delusional, "fade"), (185.3, DUR, sc_end, "fade"),
]

# ---------------------------------------------------------------- subtitles (B, C)
WORDS = json.load(open(ROOT + "/asr/vo_words.json"))
FIX = {"bounty.": "Bounti.", "bounty,": "Bounti,", "bounty": "Bounti", "Bounty": "Bounti", "Pompey": "PalmPay", "Opay": "OPay", "Timu": "Temu", "Timu.": "Temu.",
       "realized": "realised", "billion": "billion", "Guilty.": "Guilty!", "earnbounty": "earnbounti.com", "partners.earnbounty": "partners.earnbounti.com", "TikTok.": "TikTok", "Hunters": "Hunters."}
def build_subs():
    ws = []
    for i, (w, t) in enumerate(WORDS):
        if w == "Talk" and ws and ws[-1][0] == "TikTok": continue
        if w in ("dot", "com", "com."): continue
        if w == "dollar" and ws and ws[-1][0] in ("billion", "trillion"): ws[-1][0] += "-dollar"; continue
        ws.append([FIX.get(w, w), t])
    groups = []; cur = []
    for w, t in ws:
        cur.append((w, t))
        if len(cur) >= 4 or w[-1] in ".,?!" or sum(len(x) for x, _ in cur) > 20: groups.append(cur); cur = []
    if cur: groups.append(cur)
    out = []
    for i, g in enumerate(groups):
        t0 = g[0][1] - 0.05; nxt = groups[i + 1][0][1] - 0.05 if i + 1 < len(groups) else g[-1][1] + 1.2
        out.append((t0, min(nxt, g[-1][1] + 1.3), " ".join(w for w, _ in g)))
    return out
SUBS = build_subs() if STY["subs"] else []
def draw_subs(f, t):
    YS = 330 if 28.0 <= t < 30.4 else 1700
    for t0, t1, txt in SUBS:
        if t0 <= t < t1:
            a = min(1, (t - t0)/0.08)*min(1, (t1 - t)/0.08)
            if STY["subs"] == "hand":
                spr, _, _ = text_sprite(txt, "kalam", 56, (30, 42, 84), None, 0)
                w = spr.shape[1] + 30; strip = SUBSTRIP[:, :w] if w <= SUBSTRIP.shape[1] else cv2.resize(SUBSTRIP, (w, SUBSTRIP.shape[0]))
                put(f, strip, OW/2, YS, 1, -1, a*0.96, 0.25); put(f, spr, OW/2, YS, 1, -1, a)
            else:
                spr, _, _ = text_sprite(txt, "inter", 50, (250, 246, 236), 600, 0)
                w = spr.shape[1]; box = np.zeros((96, w + 10, 4), np.float32); box[..., :3] = (28, 24, 20); box[..., 3] = 0.62
                put(f, box, OW/2, YS + 12, 1, 0, a); put(f, spr, OW/2, YS + 12, 1, 0, a)
            break
SUBSTRIP = scrap(1060, 110, 900, (250, 248, 240), "plain", "tlbr", 5)

# ---------------------------------------------------------------- frame assembly with transitions
PULSES = [5.4, 7.6, 8.7, 11.3, 13.1, 23.1, 27.1, 30.7, 31.9, 32.8, 40.1, 54.3, 58.1, 62.5, 74.7, 78.1, 80.1, 83.2, 86.0, 89.4, 92.8, 101.3, 104.1, 106.4,
          117.6, 131.0, 137.8, 141.0, 147.2, 151.8, 154.9, 160.2, 163.4, 171.2, 171.9, 172.8, 178.5, 183.2, 186.0]
def punch(f, t):
    p = 0.0
    for q in PULSES:
        if 0 <= t - q < 0.45: p = max(p, math.exp(-(t - q)*9))
    return cam(f, 1 + 0.045*p) if p > 0.01 else f
def tear_mask(p, seed=3):
    rng = np.random.default_rng(seed); ys = np.arange(OH); jag = np.cumsum(rng.standard_normal(OH))*1.2
    jag = jag - np.linspace(jag[0], jag[-1], OH) + 18*np.sin(ys/90.0)
    xb = -160 + p*(OW + 320) + jag; xx = np.arange(OW)[None, :]
    m = np.clip((xb[:, None] - xx)/2.0, 0, 1).astype(np.float32); rim = np.clip(1 - np.abs(xb[:, None] - xx - 5)/6, 0, 1).astype(np.float32)
    sh = np.clip(1 - np.abs(xx - xb[:, None] - 16)/22, 0, 1).astype(np.float32)
    return m, rim, sh
def frame_at(t):
    for i, (t0, t1, fn, tr) in enumerate(SCENES):
        if t0 <= t < t1 or (i == len(SCENES) - 1 and t >= t0):
            cur = fn(t - t0); td = {"tear": 0.42, "fade": 0.3}.get(tr, 0)*(0.6 if VER == "B" else 1)
            if td and i > 0 and t - t0 < td:
                p0, q0, pfn, _ = SCENES[i - 1]; prev = pfn(t - p0); p = s_((t - t0)/td)
                if tr == "fade": cur = prev*(1 - p) + cur*p
                else:
                    m, rim, sh = tear_mask(p, i); cur = prev*(1 - m[..., None]) + cur*m[..., None]
                    cur = cur*(1 - 0.25*sh[..., None]*(1 - m[..., None])) ; cur = cur*(1 - rim[..., None]*0.7) + 252*rim[..., None]*0.7
            if t < 0.35: pass
            if VER == "B": cur = punch(cur, t)
            if STY["subs"]: draw_subs(cur, t)
            return np.clip(cur, 0, 255)
    return BG.copy()

if PREVIEW:
    ts = [float(x) for x in PREVIEW.split(",")]
    ims = [cv2.resize(frame_at(t).astype(np.uint8), (270, 480), interpolation=cv2.INTER_AREA) for t in ts]
    rows = [np.hstack(ims[i:i + 8] + [np.zeros_like(ims[0])]*(8 - len(ims[i:i + 8]))) for i in range(0, len(ims), 8)]
    cv2.imwrite(OUT + f"/preview_{VER}.jpg", cv2.cvtColor(np.vstack(rows), cv2.COLOR_RGB2BGR), [cv2.IMWRITE_JPEG_QUALITY, 88]); print("preview ok"); sys.exit(0)

# ---------------------------------------------------------------- render video (optional segment: film.py V seg F0,F1)
F0, N = 0, int(DUR*FPS); vid = OUT + f"/video_{VER}.mp4"
if len(sys.argv) > 3 and sys.argv[2] == "seg":
    F0, F1 = map(int, sys.argv[3].split(",")); N = F1; vid = OUT + f"/seg_{VER}_{F0}_{F1}.mp4"
ff = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{OW}x{OH}", "-r", str(FPS), "-i", "-",
                       "-c:v", "libx264", "-preset", "medium", "-crf", "16", "-pix_fmt", "yuv420p", "-movflags", "+faststart", vid], stdin=subprocess.PIPE)
for n in range(F0, N):
    ff.stdin.write(frame_at(n/FPS).astype(np.uint8).tobytes())
    if n % 300 == 0: print("frame", n, "/", N, flush=True)
ff.stdin.close(); ff.wait(); print("video done", vid)
