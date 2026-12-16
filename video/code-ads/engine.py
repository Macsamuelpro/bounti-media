"""Small motion-graphics engine: cairo frames -> ffmpeg. 1080x1920 @30fps."""
import math, os, subprocess, wave, struct
import numpy as np
import cairocffi as cairo

W, H, FPS = 1080, 1920, 30
ASSETS = '/home/user/pack/png'
INK = (0.05, 0.05, 0.05)
WHITE = (1, 1, 1)
GREY = (0.74, 0.74, 0.74)
MUTED = (0.42, 0.42, 0.42)
CREAM = (0.949, 0.925, 0.875)
GREEN = (0.20, 0.78, 0.42)
GOLD = (0.89, 0.71, 0.29)

# ---------- easing ----------
def clamp(x, a=0.0, b=1.0): return max(a, min(b, x))
def prog(t, a, b): return clamp((t - a) / (b - a)) if b > a else (1.0 if t >= a else 0.0)
def eo(x): return 1 - (1 - x) ** 3
def eio(x): return 4 * x ** 3 if x < .5 else 1 - (-2 * x + 2) ** 3 / 2
def eback(x, s=1.6):
    x -= 1
    return x * x * ((s + 1) * x + s) + 1
def lerp(a, b, x): return a + (b - a) * x

# ---------- primitives ----------
def rr(c, x, y, w, h, r):
    r = min(r, w / 2, h / 2)
    c.new_sub_path()
    c.arc(x + w - r, y + r, r, -math.pi / 2, 0)
    c.arc(x + w - r, y + h - r, r, 0, math.pi / 2)
    c.arc(x + r, y + h - r, r, math.pi / 2, math.pi)
    c.arc(x + r, y + r, r, math.pi, 3 * math.pi / 2)
    c.close_path()

def col(c, rgb, a=1.0):
    c.set_source_rgba(rgb[0], rgb[1], rgb[2], a)

def fill_rr(c, x, y, w, h, r, rgb, a=1.0):
    rr(c, x, y, w, h, r); col(c, rgb, a); c.fill()

def stroke_rr(c, x, y, w, h, r, rgb, lw, a=1.0):
    rr(c, x, y, w, h, r); col(c, rgb, a); c.set_line_width(lw); c.stroke()

def circle(c, x, y, r, rgb, a=1.0):
    c.new_sub_path(); c.arc(x, y, r, 0, 2 * math.pi); col(c, rgb, a); c.fill()

FONTS = {
    'regular': ('Inter', cairo.FONT_WEIGHT_NORMAL),
    'medium': ('Inter Medium', cairo.FONT_WEIGHT_NORMAL),
    'bold': ('Inter', cairo.FONT_WEIGHT_BOLD),
    'xbold': ('Inter ExtraBold', cairo.FONT_WEIGHT_NORMAL),
    'black': ('Inter Display Black', cairo.FONT_WEIGHT_NORMAL),
    'dxbold': ('Inter Display ExtraBold', cairo.FONT_WEIGHT_NORMAL),
    'kalam': ('Kalam', cairo.FONT_WEIGHT_NORMAL),
}

def setf(c, size, weight='bold'):
    fam, w = FONTS[weight]
    c.select_font_face(fam, cairo.FONT_SLANT_NORMAL, w)
    c.set_font_size(size)

def tw(c, s, size, weight='bold'):
    setf(c, size, weight)
    return c.text_extents(s)[4]

def text(c, s, x, y, size, weight='bold', rgb=INK, a=1.0, align='left', spacing=0):
    """y is the baseline. Returns the advance width."""
    setf(c, size, weight)
    if spacing:
        wsum = sum(c.text_extents(ch)[4] for ch in s) + spacing * (len(s) - 1)
    else:
        wsum = c.text_extents(s)[4]
    if align == 'center': x -= wsum / 2
    elif align == 'right': x -= wsum
    col(c, rgb, a)
    if spacing:
        cx = x
        for ch in s:
            c.move_to(cx, y); c.show_text(ch); cx += c.text_extents(ch)[4] + spacing
    else:
        c.move_to(x, y); c.show_text(s)
    return wsum

def wrap(c, s, size, weight, maxw):
    words, lines, cur = s.split(), [], ''
    for w_ in words:
        t = (cur + ' ' + w_).strip()
        if tw(c, t, size, weight) <= maxw or not cur: cur = t
        else: lines.append(cur); cur = w_
    if cur: lines.append(cur)
    return lines

_img = {}
def surf(name):
    if name not in _img:
        _img[name] = cairo.ImageSurface.create_from_png(os.path.join(ASSETS, name + '.png'))
    return _img[name]

def img(c, name, x, y, w, a=1.0, h=None, center=False, clipw=None):
    s = surf(name)
    sx = w / s.get_width()
    sy = (h / s.get_height()) if h else sx
    hh = s.get_height() * sy
    if center: x -= w / 2; y -= hh / 2
    c.save()
    if clipw is not None:
        c.rectangle(x, y - 2, clipw, hh + 4); c.clip()
    c.translate(x, y); c.scale(sx, sy)
    c.set_source_surface(s, 0, 0)
    c.paint_with_alpha(a)
    c.restore()
    return hh

def shadow(c, x, y, w, h, r, a=0.18, spread=30, dy=18):
    for i in range(6):
        k = i / 6
        fill_rr(c, x - spread * (1 - k) * .5, y + dy * (1 - k) - spread * (1 - k) * .3,
                w + spread * (1 - k), h + spread * (1 - k) * .6, r + spread * (1 - k) * .5, (0, 0, 0), a / 6)

def background(c, t, glow=CREAM, base=WHITE, strength=1.0):
    col(c, base); c.paint()
    for (gx, gy, gr, ga, ph) in [(860, 1640, 1000, .95, 0.0), (120, 260, 720, .6, 2.0)]:
        gx += 40 * math.sin(t * .35 + ph); gy += 30 * math.cos(t * .3 + ph)
        g = cairo.RadialGradient(gx, gy, 0, gx, gy, gr)
        g.add_color_stop_rgba(0, glow[0], glow[1], glow[2], ga * strength)
        g.add_color_stop_rgba(1, glow[0], glow[1], glow[2], 0)
        c.set_source(g); c.paint()

# ---------- phone ----------
SCREEN_W, SCREEN_H = 390, 844

def phone(c, cx, top, width, content, t, tilt=0.0, a=1.0):
    """Draw an iPhone-style mockup; content(c, t) draws in 390x844 logical units."""
    bez = width * 0.035
    h = width * (SCREEN_H / SCREEN_W) + bez * 0  # screen aspect
    x = cx - width / 2
    c.save()
    if tilt:
        c.translate(cx, top + h / 2); c.rotate(tilt); c.translate(-cx, -(top + h / 2))
    if a < 1: c.push_group()
    shadow(c, x, top, width, h, width * .14, a=.28, spread=60, dy=40)
    fill_rr(c, x - 3, top - 3, width + 6, h + 6, width * .145, (0.75, 0.75, 0.77))
    fill_rr(c, x, top, width, h, width * .14, (0.04, 0.04, 0.04))
    sx, sy, sw, sh = x + bez, top + bez, width - 2 * bez, h - 2 * bez
    c.save()
    rr(c, sx, sy, sw, sh, width * .11); c.clip()
    c.translate(sx, sy); k = sw / SCREEN_W; c.scale(k, sh / SCREEN_H)
    content(c, t)
    c.restore()
    # dynamic island
    fill_rr(c, cx - width * .14, top + bez + width * .025, width * .28, width * .075, width * .04, (0, 0, 0))
    if a < 1:
        c.pop_group_to_source(); c.paint_with_alpha(a)
    c.restore()
    return h

def status_bar(c, dark=True):
    rgb = WHITE if dark else INK
    text(c, '9:41', 34, 34, 15, 'bold', rgb)
    for i in range(4):
        fill_rr(c, 300 + i * 6, 30 - i * 2.5, 4, 5 + i * 2.5, 1, rgb)
    stroke_rr(c, 334, 21, 24, 12, 3.5, rgb, 1.3, .6)
    fill_rr(c, 336, 23, 18, 8, 2, rgb)

def tap(c, x, y, p):
    """Touch ripple, p in 0..1."""
    if p <= 0 or p >= 1: return
    r = 18 + 34 * eo(p)
    circle(c, x, y, r, (0.6, 0.6, 0.6), .45 * (1 - p))
    circle(c, x, y, 16, (0.85, 0.85, 0.85), .7 * (1 - p) if p > .5 else .7)

# ---------- captions ----------
class Script:
    """Chunks of speech with start/end and per-word times."""
    def __init__(self, chunks, start=0.4, wps=2.35, gap=0.22, stop_gap=0.5):
        self.chunks = []
        t = start
        for ch in chunks:
            text_, extra = (ch, 0) if isinstance(ch, str) else ch
            words = text_.split()
            dur = len(words) / wps + 0.15 + extra
            # word times proportional to length (+ base)
            weights = [len(w.strip('*').strip('.,?:!')) + 2.5 for w in words]
            tot = sum(weights); acc = t; ws = []
            for w_, wt in zip(words, weights):
                key = w_.startswith('*')
                ws.append({'w': w_.lstrip('*'), 't': acc, 'key': key})
                acc += dur * wt / tot
            self.chunks.append({'text': text_.replace('*', ''), 'start': t, 'end': t + dur, 'words': ws})
            t += dur + (stop_gap if text_.rstrip().endswith(('.', '?', '!')) else gap)
        self.end = t

    def at(self, i): return self.chunks[i]['start']
    def endof(self, i): return self.chunks[i]['end']

    def active(self, t):
        cur = None
        for ch in self.chunks:
            if t >= ch['start'] - 0.05: cur = ch
        return cur

    def srt(self):
        def ts(x):
            ms = int(round(x * 1000)); return f'{ms//3600000:02d}:{ms//60000%60:02d}:{ms//1000%60:02d},{ms%1000:03d}'
        out = []
        for i, ch in enumerate(self.chunks):
            nxt = self.chunks[i + 1]['start'] if i + 1 < len(self.chunks) else ch['end'] + .6
            out.append(f"{i+1}\n{ts(ch['start'])} --> {ts(min(nxt, ch['end'] + .6))}\n{ch['text']}\n")
        return '\n'.join(out)

def caption(c, script, t, y, size=60, maxw=940, dark_bg=False, hold=0.6, weight='xbold',
            future_a=0.28, until=None):
    ch = script.active(t)
    if ch is None: return
    if until is not None and t > until: return
    nxt_start = None
    idx = script.chunks.index(ch)
    if idx + 1 < len(script.chunks): nxt_start = script.chunks[idx + 1]['start']
    if t > ch['end'] + hold and (nxt_start is None or t < nxt_start - 0.05): return
    fg = WHITE if dark_bg else INK
    words = ch['words']
    # layout lines
    lines, cur, curw = [], [], 0
    space = tw(c, ' ', size, weight)
    for w_ in words:
        ww = tw(c, w_['w'], size, weight)
        if cur and curw + space + ww > maxw:
            lines.append((cur, curw)); cur, curw = [], 0
        curw = curw + (space if cur else 0) + ww; cur.append((w_, ww))
    if cur: lines.append((cur, curw))
    lh = size * 1.22
    y0 = y - (len(lines) - 1) * lh / 2
    appear = eo(prog(t, ch['start'] - .05, ch['start'] + .2))
    for li, (ln, lw_) in enumerate(lines):
        x = W / 2 - lw_ / 2
        by = y0 + li * lh + (1 - appear) * 20
        for w_, ww in ln:
            on = t >= w_['t']
            pa = eo(prog(t, w_['t'], w_['t'] + .12))
            a = (future_a + (1 - future_a) * pa) * appear
            if w_['key']:
                # brush underline revealed
                up = eo(prog(t, w_['t'], w_['t'] + .35))
                if up > 0:
                    bw = ww * 1.08
                    img(c, 'brush-stroke-light' if dark_bg else 'brush-stroke-dark', x - ww * .04,
                        by + size * .10, bw, a=.95 * appear, h=size * .28, clipw=bw * up)
            text(c, w_['w'], x, by, size, weight, fg, a)
            x += ww + space

# ---------- audio ----------
SR = 48000
def sfx_track(duration, events, wav_path):
    n = int(duration * SR) + SR
    buf = np.zeros(n, dtype=np.float32)
    rng = np.random.default_rng(7)
    cha = None
    for (t0, kind, vol) in events:
        i0 = int(t0 * SR)
        if kind == 'pop':
            L = int(.09 * SR); tt = np.arange(L) / SR
            f = 900 * np.exp(-tt * 18) + 500
            s = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-tt * 40)
        elif kind == 'tick':
            L = int(.05 * SR); tt = np.arange(L) / SR
            s = (np.sin(2 * np.pi * 2400 * tt) * .6 + rng.standard_normal(L) * .3) * np.exp(-tt * 120)
        elif kind == 'whoosh':
            L = int(.35 * SR); tt = np.arange(L) / SR
            noise = rng.standard_normal(L)
            # simple low-pass via cumulative moving average with varying window
            k = 30
            sm = np.convolve(noise, np.ones(k) / k, mode='same')
            env = np.sin(np.pi * tt / tt[-1]) ** 2
            s = sm * env * 2.2
        elif kind == 'thud':
            L = int(.5 * SR); tt = np.arange(L) / SR
            s = np.sin(2 * np.pi * (70 + 40 * np.exp(-tt * 10)) * tt) * np.exp(-tt * 7)
        elif kind == 'type':
            L = int(.03 * SR); tt = np.arange(L) / SR
            s = rng.standard_normal(L) * np.exp(-tt * 200) * .5
        elif kind == 'ding':
            L = int(.6 * SR); tt = np.arange(L) / SR
            s = (np.sin(2 * np.pi * 1320 * tt) + .5 * np.sin(2 * np.pi * 1980 * tt)) * np.exp(-tt * 6) * .5
        elif kind == 'cha':
            if cha is None:
                with wave.open('/home/user/pack/cha-ching-2-register-coins.wav') as wf:
                    ch_ = wf.getnchannels(); sw = wf.getsampwidth(); fr = wf.getframerate()
                    raw = wf.readframes(wf.getnframes())
                a = np.frombuffer(raw, dtype=np.int16 if sw == 2 else np.int32).astype(np.float32)
                a /= (32768 if sw == 2 else 2 ** 31)
                if ch_ > 1: a = a.reshape(-1, ch_).mean(1)
                if fr != SR:
                    a = np.interp(np.arange(0, len(a), fr / SR), np.arange(len(a)), a)
                cha = a
            s = cha
        else:
            continue
        s = s * vol
        e = min(n, i0 + len(s)); buf[i0:e] += s[:e - i0]
    buf = np.clip(buf, -1, 1)
    with wave.open(wav_path, 'w') as wf:
        wf.setnchannels(1); wf.setsampwidth(2); wf.setframerate(SR)
        wf.writeframes((buf * 32767).astype(np.int16).tobytes())

# ---------- render ----------
def render(draw, duration, out_mp4, events=(), stills=None, still_dir='/home/user/stills'):
    surface = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H)
    c = cairo.Context(surface)
    if stills is not None:
        os.makedirs(still_dir, exist_ok=True)
        paths = []
        for t in stills:
            c.save(); draw(c, t); c.restore()
            p = f'{still_dir}/{os.path.basename(out_mp4)[:-4]}-{t:05.2f}.png'
            surface.write_to_png(p); paths.append(p)
        return paths
    wav = out_mp4[:-4] + '.sfx.wav'
    sfx_track(duration, events, wav)
    nframes = int(duration * FPS)
    proc = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'bgra',
                             '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-', '-i', wav,
                             '-c:v', 'libx264', '-preset', 'medium', '-crf', '19', '-pix_fmt', 'yuv420p',
                             '-c:a', 'aac', '-b:a', '128k', '-shortest', '-movflags', '+faststart', out_mp4],
                            stdin=subprocess.PIPE)
    for f in range(nframes):
        c.save(); draw(c, f / FPS); c.restore()
        surface.flush()
        proc.stdin.write(bytes(surface.get_data()))
    proc.stdin.close(); proc.wait()
    os.remove(wav)
    return out_mp4

def contact(paths, out, cols=4, w=270):
    """Make a contact sheet of still PNGs with ffmpeg."""
    n = len(paths)
    h = int(w * H / W)
    inputs = sum([['-i', p] for p in paths], [])
    fc = ''.join(f'[{i}:v]scale={w}:{h}[v{i}];' for i in range(n))
    fc += ''.join(f'[v{i}]' for i in range(n))
    lay = '|'.join(f'{(i % cols) * w}_{(i // cols) * h}' for i in range(n))
    fc += f'xstack=inputs={n}:layout={lay}:fill=gray'
    subprocess.run(['ffmpeg', '-v', 'error', '-y'] + inputs + ['-filter_complex', fc, out], check=True)
    return out
