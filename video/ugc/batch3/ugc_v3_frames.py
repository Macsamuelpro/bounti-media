# ===== batch 2026-12-04 engines, exec'd inside ugc_render3.py (reuses every v2 engine and helper) =====
exec(open(os.path.join(S, "ugc_v2_frames.py")).read().replace("from ugc_styles2 import ST as _ST", "from ugc_styles3 import ST as _ST"))
import ugc_styles3
# --- remove burned-in AI text (white glyphs inside a box) by inpainting, per project ---
_raw_orig = raw; _cleaned = set()
def raw(c):
    fr = _raw_orig(c)
    if c not in _cleaned:
        _cleaned.add(c)
        for cc, t0, t1, (x0, y0, x1, y1) in CFG.get("clean", []):
            if cc != c: continue
            for k in range(int(t0*FPS), min(int(t1*FPS) + 1, len(fr))):
                f0 = fr[k]; H_, W_ = f0.shape[:2]; xa, ya, xb, yb = int(x0*W_), int(y0*H_), int(x1*W_), int(y1*H_)
                roi = f0[ya:yb, xa:xb]; hsv = cv2.cvtColor(roi, cv2.COLOR_BGR2HSV); m = ((hsv[..., 2] > 200) & (hsv[..., 1] < 50)).astype(np.uint8)*255
                m = cv2.dilate(m, np.ones((5, 5), np.uint8)); fr[k] = f0.copy(); fr[k][ya:yb, xa:xb] = cv2.inpaint(roi, m, 6, cv2.INPAINT_TELEA)
    return fr
def _big(lines, sz, col, stroke_col=None):
    imgs = [text_rgba(l, inter(sz, 900), col, stroke=8 if stroke_col else 0, scol=stroke_col or (0, 0, 0), shadow=0.6) for l in lines]
    W = max(i.shape[1] for i in imgs); H = sum(i.shape[0] for i in imgs) - 30*(len(imgs) - 1); out = np.zeros((H, W, 4), np.float32); y = 0
    for im in imgs:
        h_, w_ = im.shape[:2]; x = (W - w_)//2; a = im[..., 3:4]/255; reg = out[y:y + h_, x:x + w_]; reg[..., :3] = reg[..., :3]*(1 - a) + im[..., :3]*a; reg[..., 3:4] = np.maximum(reg[..., 3:4], im[..., 3:4]); y += h_ - 30
    return out
# --- UGC16: punch-in engine + strike-through hook timed to the hand push ---
def st_myth(t):
    f = st_punch(t)
    a = hook_alpha(t)
    if a:
        img = hook_img("myth", lambda: _big(SV["hook"], 150, (255, 255, 255), (0, 0, 0))); y = safe_y(t, "below", 300)
        fx.composite(f, img, OW/2, y, 0.92 + 0.08*spring(t - H0, 0.3), a)
        p = s_((t - SV["strike_t"])/0.22)
        if p > 0:
            w = img.shape[1]*0.95; x0 = OW/2 - w/2; yy = y + 10
            cv2.line(f, (int(x0), int(yy + 40)), (int(x0 + w*p), int(yy - 40)), (40, 40, 230), 22, cv2.LINE_AA)
    return f
# --- UGC17: get-ready-with-me: soft warm look, small lowercase hook, phone pops in as a small tilted card beside her ---
def st_grwm(t):
    f, m = footage(t); f = np.clip(f*np.array([0.97, 1.0, 1.04], np.float32) + 6, 0, 255)
    fxb, fyb, fw, fh = face_box(t); x = app_at(t)
    if x:
        k = kin(x, t, 0.3); ph = phone(None, 0, None, cv2.resize(app_frame(x, t), (SW_, SH_), interpolation=cv2.INTER_AREA))
        side = 870 if fxb + fw/2 < OW/2 else 210; fx.composite(f, ph, side + (1 - eout(k))*(400 if side > 540 else -400), OH*0.62, 0.5, 1.0, 5 if side > 540 else -5)
    a = hook_alpha(t)
    if a: fx.composite(f, hook_img("h", lambda: text_rgba(SV["hook"][0], inter(46, 600), (255, 255, 255), shadow=0.8)), OW/2, 150, 1.0, a)
    caps(f, t, x=(OW*0.3 if (x and fxb + fw/2 >= OW/2) else (OW*0.7 if x else None)), maxw=520 if x else 900); logo_moments(f, t); url_moment(f, t); return f
# --- UGC18: mini-documentary: b-roll covers most of the talking, lower-third captions, rapid opening montage ---
_BR = None
def _broll_at(t):
    global _BR
    if _BR is None:
        _BR = []
        for item in SV["broll"]:
            trig, kind, spec = item[:3]; _BR.append([at(trig) - 0.1, None, kind, spec, item[3] if len(item) > 3 else None])
        for i in range(len(_BR)): _BR[i][1] = _BR[i][0] + _BR[i][4] if _BR[i][4] else (_BR[i + 1][0] if i + 1 < len(_BR) else MAIN)
    for t0, t1, kind, spec, _ in _BR:
        if t0 <= t < t1 and kind: return t0, t1, kind, spec
    return None
def _scene(kind, spec, lt, dur):
    out = np.empty((OH, OW, 3), np.float32)
    if kind == "logo":
        out[:] = PAPER; k = s_(lt/0.5); fx.composite(out, logo_rgba(620), OW/2, OH/2, 1.15 - 0.15*k, k); return out
    spd = min(max(sum(e - s for _, s, e in spec)/max(dur, 0.5), 0.8), 1.5); fr = live_img(spec, spd, lt, (860, 1864) if kind != "desk" else (1440, 900))
    if kind == "full": return blurfill(fr)
    if kind == "phone3d":
        out[:] = PAPER; dev3d.phone3d(out, fr, dict(x=OW/2, y=OH*0.52, s=1.75 + 0.1*s_(lt/dur), yaw=-24 + 30*s_(lt/dur), pitch=6, roll=-3)); return out
    out[:] = PAPER; z = 1.0 + 0.12*s_(lt/dur); dw = int(OW*1.55*z); dh = int(dw*900/1440); sc = cv2.resize(fr, (dw, dh), interpolation=cv2.INTER_AREA).astype(np.float32)
    x0 = int((OW - dw)/2 - (dw - OW)*0.25*(s_(lt/dur) - 0.5)); paste(out, sc, x0, (OH - dh)/2); return out
_MONT = [("d_landing", 1.0, "desk"), ("browse_feed", 2.0, "full"), ("partner_create", 4.0, "full"), ("d_missions", 2.0, "desk"), ("watch", 2.0, "full"), ("d_feed", 1.0, "desk")]
def st_doc(t):
    f, m = footage(t); a = hook_alpha(t)
    if t < H1:
        i = min(int(t/0.45), len(_MONT) - 1); rec, rt, kind = _MONT[i]; f = _scene(kind, [(rec, rt, rt + 2.0)], t - i*0.45, 0.45)
        fx.composite(f, hook_img("h", lambda: _big(SV["hook"], 120, (255, 255, 255), (0, 0, 0))), OW/2, OH*0.42, 0.95 + 0.05*spring(t - H0, 0.3), a)
        caps(f, t, y=OH - 260); return f
    b = _broll_at(t)
    if b:
        t0, t1, kind, spec = b; k = min(s_((t - t0)/0.14), s_((t1 - t)/0.14)); f = f*(1 - k) + _scene(kind, spec, t - t0, t1 - t0)*k
        caps(f, t, y=OH - 260)
    else: caps(f, t, y=OH - 260)
    url_moment(f, t, OH - 420); return f
# --- UGC19: before vs after: split-screen opener, desaturated BEFORE with the b-roll, whip into colour, phone on the side ---
def _clipframe(c, sec):
    fr = raw(c); return cv2.resize(fr[min(int(sec*FPS), len(fr) - 1)], (OW, OH), interpolation=cv2.INTER_LANCZOS4).astype(np.float32)
def _gray(f, s): g = cv2.cvtColor(np.clip(f, 0, 255).astype(np.uint8), cv2.COLOR_BGR2GRAY).astype(np.float32)[..., None]; return g*(1 - s) + f*s
def st_beforeafter(t):
    if t < H1:
        L_ = _gray(_clipframe("c6", 0.5 + t), 0.15); R_ = _clipframe("c7", 0.5 + t); out = np.empty_like(L_)
        out[:, :OW//2] = L_[:, OW//4:OW//4 + OW//2]; out[:, OW//2:] = R_[:, OW//4:OW//4 + OW//2]; out[:, OW//2 - 4:OW//2 + 4] = 255
        for lab, xx in (("BEFORE", OW*0.25), ("AFTER", OW*0.75)): fx.composite(out, hook_img("l" + lab, lambda: big_text([lab], 64, (13, 13, 13), box=(255, 255, 255))), xx, 230)
        caps(out, t, y=OH - 300); return out
    f, m = footage(t); turn = at(SV["turn"]) - 0.1; b0, b1 = at(SV["before"][0]) - 0.1, at(SV["turn"]) - 0.1
    if at(SV["before"][1]) - 0.1 <= t < b1: f = _clipframe("c6", 0.3 + (t - at(SV["before"][1]))*0.9)        # BEFORE b-roll fills the screen
    if t < turn: f = _gray(f, 0.2)*0.95
    if turn <= t < turn + 0.22:
        k = (t - turn)/0.22; f = cv2.blur(np.roll(f, int((1 - k)*OW*0.4), 1), (int(70*(1 - k)) + 1, 1))
    x = app_at(t)
    if x:
        k = kin(x, t, 0.3); lt = t - x["a"]; dur = x["b"] - x["a"]; fxb, fyb, fw, fh = face_box(t); side = 0.80 if fxb + fw/2 < OW/2 else 0.20
        card = f.copy(); dev3d.phone3d(card, app_frame(x, t), dict(x=OW*side + (1 - eout(k))*OW*0.6*(1 if side > 0.5 else -1), y=max(OH*0.70, fyb + fh + 420), s=0.82, yaw=(-18 if side > 0.5 else 18) + 8*s_(lt/dur), pitch=5)); f = card
    caps(f, t); logo_moments(f, t); url_moment(f, t); return f
# --- extra hooks layered on reused engines ---
def _points(f, t):
    for trig, num in SV.get("points", []):
        t0 = at(trig) - 0.05
        if t0 <= t < t0 + 2.2:
            k = spring(t - t0, 0.3); al = s_((t0 + 2.2 - t)/0.25); c = np.zeros((150, 150, 4), np.float32); cv2.circle(c, (75, 75), 72, (13, 13, 13, 255), -1, cv2.LINE_AA)
            tx = text_rgba(num, inter(96, 900), (255, 255, 255)); fx.composite(c[..., :3], tx, 75, 78); fx.composite(f, c[..., [2, 1, 0, 3]], 120, 190, k, min(1, k)*al)
def _slide_hook(f, t):
    lines, t1, cards_ = SV["slide_hook"]
    if t >= t1: return f
    out = np.empty_like(f); out[:] = CREAM
    for i, (rec, rt) in enumerate(cards_):
        k = eout((t - 0.15 - i*0.25)/0.45); ph = phone(None, 0, None, cv2.resize(live_img([(rec, rt, rt + 0.1)], 1.0, 0.0, (860, 1864)), (SW_, SH_), interpolation=cv2.INTER_AREA))
        fx.composite(out, ph, OW*(0.2 + 0.3*i) + (1 - k)*OW, OH*0.6, 0.46, 1.0, (i - 1)*6)
    fx.composite(out, hook_img("sh", lambda: _big(lines, 84, (13, 13, 13))), OW/2, OH*0.2, 1.0, s_(t/0.25))
    k = s_((t1 - t)/0.25); return out*k + f*(1 - k)
def _freeze_hook(f, t):
    lines, tf, t1, cuts = SV["freeze_hook"]
    if t >= t1: return f
    i = min(int(t/0.22), len(cuts) - 1) if t < tf else len(cuts) - 1; rec, rt = cuts[i]
    fr = blurfill(live_img([(rec, rt, rt + 0.3)], 1.0, 0.0 if t >= tf else (t - i*0.22), (860, 1864)))
    if t >= tf:
        fr = fr*0.75; fx.composite(fr, hook_img("fz", lambda: _big(lines, 92, (255, 255, 255), (0, 0, 0))), OW/2, OH*0.45, 1.0 + 0.04*(t - tf), 1.0)
    k = s_((t1 - t)/0.2); return fr*k + f*(1 - k)
def _big_hook(f, t):
    lines, t0, t1 = SV["big_hook"]
    if t0 <= t < t1:
        k = spring(t - t0, 0.25); fx.composite(f, hook_img("bh", lambda: big_text(lines, 96, (13, 13, 13), box=(255, 214, 10))), OW/2, safe_y(t, "below", 380), 0.8 + 0.2*k, min(1, k)*s_((t1 - t)/0.2), -3)
    return f
_ENG = dict(ENGINES); _ENG.update(myth=st_myth, grwm=st_grwm, doc=st_doc, beforeafter=st_beforeafter)
END_T = SV.get("end", ugc_styles3.HUNTER_END); END_INK = STY in ("cinema", "contrast", "doc")
def frame_at(t):
    if t >= MAIN:
        u = t - MAIN; f = np.empty((OH, OW, 3), np.float32); f[:] = (13 if END_INK else PAPER); col = (241, 240, 236) if END_INK else INK
        imgs = (logo_rgba(600, col), text_rgba(END_T[0], inter(64, 900), col, track=-0.05), text_rgba(END_T[1], inter(48, 700), (150, 150, 150)))
        for img, y, d0 in zip(imgs, (820, 1000, 1090), (0.1, 0.35, 0.55)): fx.composite(f, img, OW/2, y + 14*(1 - out_((u - d0)/0.4)), 1.0, s_((u - d0)/0.3))
        if u < 0.3: g = frame_at(MAIN - 0.02); f = g*(1 - u/0.3) + f*(u/0.3)
        return f
    t = max(t, 0.0); f = _ENG[STY](t)
    if "points" in SV: _points(f, t)
    if "slide_hook" in SV: f = _slide_hook(f, t)
    if "freeze_hook" in SV: f = _freeze_hook(f, t)
    if "big_hook" in SV: f = _big_hook(f, t)
    return f
