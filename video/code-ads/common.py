"""Shared scene pieces for the Bounti ads."""
from engine import *
from ui import *

def pill(c, s, cx, y, size, bg=INK, fg=WHITE, a=1.0, pad=None, weight='xbold'):
    pad = pad or size * .55
    w_ = tw(c, s, size, weight)
    h = size * 1.6
    fill_rr(c, cx - w_ / 2 - pad, y - h / 2, w_ + 2 * pad, h, h / 2, bg, a)
    text(c, s, cx, y + size * .36, size, weight, fg, a, align='center')
    return w_ + 2 * pad

def app_tile(c, name, cx, cy, s, a=1.0, dark=False):
    if a <= 0: return
    shadow(c, cx - s / 2, cy - s / 2, s, s, s * .24, a=.16 * a, spread=24, dy=14)
    fill_rr(c, cx - s / 2, cy - s / 2, s, s, s * .24, INK if dark else WHITE, a)
    img(c, name, cx, cy, s * .56, a=a, center=True)

def bounti_icon(c, cx, cy, s, a=1.0):
    shadow(c, cx - s / 2, cy - s / 2, s, s, s * .24, a=.25 * a, spread=30, dy=20)
    fill_rr(c, cx - s / 2, cy - s / 2, s, s, s * .24, (0, 0, 0), a)
    img(c, 'b-light', cx, cy, s * .58, a=a, center=True)

def big_lines(c, lines, cx, cy, size, t, starts, rgb=INK, weight='black', lh=1.08, keys=(), key_bg=INK, key_fg=WHITE,
              dark_bg=False):
    """Kinetic stacked lines; each line appears at its start time with a pop. keys: indices drawn as pills."""
    n = len(lines)
    y0 = cy - (n - 1) * size * lh / 2
    for i, (ln, st) in enumerate(zip(lines, starts)):
        p = prog(t, st, st + .28)
        if p <= 0: continue
        s = 1.25 - .25 * eback(p, 2.2)
        a = clamp(p * 3)
        y = y0 + i * size * lh
        c.save(); c.translate(cx, y); c.scale(s, s)
        if i in keys:
            w_ = tw(c, ln, size, weight)
            pad = size * .28
            fill_rr(c, -w_ / 2 - pad, -size * .86, w_ + 2 * pad, size * 1.12, size * .26, key_bg, a)
            text(c, ln, 0, size * .0, size, weight, key_fg, a, align='center')
        else:
            text(c, ln, 0, 0, size, weight, rgb, a, align='center')
        c.restore()

def url_box(c, cx, y, t, t0, url='earnbounti.com', size=50, a=1.0):
    n = int(clamp((t - t0) / .6) * len(url))
    full_w = tw(c, url, size, 'xbold')
    bw = full_w + 80
    stroke_rr(c, cx - bw / 2, y - size * .95, bw, size * 1.75, 22, INK, 3, a)
    x = cx - full_w / 2
    typed = url[:n]
    w1 = text(c, typed, x, y + size * .32, size, 'xbold', INK, a)
    text(c, url[n:], x + w1, y + size * .32, size, 'xbold', GREY, a * .7)
    if int(t * 2.2) % 2 == 0:
        fill_rr(c, x + w1 + 3, y - size * .55, 4, size * 1.05, 2, INK, a)

def button(c, label, cx, y, size, t, a=1.0, press=0.0, bg=INK, fg=WHITE, arrow=True):
    s = label + ('  →' if arrow else '')
    w_ = tw(c, s, size, 'xbold')
    h = size * 2.1
    k = 1 - .06 * press
    c.save(); c.translate(cx, y); c.scale(k, k)
    shadow(c, -w_ / 2 - size, -h / 2, w_ + 2 * size, h, h / 2, a=.25 * a, spread=26, dy=16)
    fill_rr(c, -w_ / 2 - size, -h / 2, w_ + 2 * size, h, h / 2, bg, a)
    text(c, s, 0, size * .36, size, 'xbold', fg, a, align='center')
    c.restore()

def cursor(c, x, y, p, a=1.0):
    """A pointer arrow that clicks when p passes .5."""
    if a <= 0: return
    k = 1 - .15 * math.sin(math.pi * clamp((p - .4) / .3)) if 0 < p < 1 else 1
    c.save(); c.translate(x, y); c.scale(k * 1.6, k * 1.6)
    c.move_to(0, 0); c.line_to(0, 26); c.line_to(7, 20); c.line_to(12, 31); c.line_to(16, 29); c.line_to(11, 18); c.line_to(20, 18); c.close_path()
    col(c, INK, a); c.fill_preserve(); col(c, WHITE, a); c.set_line_width(1.6); c.stroke()
    c.restore()

def platform_row(c, cx, y, t, t0, names=('pf-tiktok', 'pf-instagram', 'pf-x', 'pf-whatsapp', 'pf-youtube'), s=74):
    n = len(names); gap = s * .28
    x0 = cx - (n * s + (n - 1) * gap) / 2 + s / 2
    for i, nm in enumerate(names):
        p = prog(t, t0 + i * .08, t0 + i * .08 + .3)
        if p > 0: app_tile(c, nm, x0 + i * (s + gap), y + (1 - eback(p)) * 30, s, a=clamp(p * 2))

def checklist(c, x, y, items, ticks, t, w=440, size=38, a=1.0, dark=False):
    """items: labels, ticks: time each item ticks."""
    rowh = size * 1.9
    h = rowh * len(items) + size * .8
    shadow(c, x, y, w, h, 26, a=.18 * a, spread=30, dy=18)
    fill_rr(c, x, y, w, h, 26, INK if dark else WHITE, a)
    for i, (lab, tt) in enumerate(zip(items, ticks)):
        yy = y + size * .4 + i * rowh + rowh / 2
        on = prog(t, tt, tt + .25)
        cx = x + size * 1.1
        if on > 0:
            circle(c, cx, yy, size * .5 * (.6 + .4 * eback(on)), WHITE if dark else INK, a)
            c.save(); c.move_to(cx - size * .22, yy); c.line_to(cx - size * .05, yy + size * .18); c.line_to(cx + size * .24, yy - size * .18)
            col(c, INK if dark else WHITE, a * clamp(on * 2)); c.set_line_width(size * .1); c.set_line_cap(cairo.LINE_CAP_ROUND); c.stroke(); c.restore()
        else:
            c.new_sub_path(); c.arc(cx, yy, size * .48, 0, 2 * math.pi); col(c, GREY, a); c.set_line_width(3); c.stroke()
        text(c, lab, x + size * 2.1, yy + size * .36, size, 'xbold', (WHITE if dark else INK) if on > 0 else GREY, a)
