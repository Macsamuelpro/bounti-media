import sys
from common import *

S = Script([
    'Stop scrolling.',                              # 0
    "There's a *vault on Bounti this December,",    # 1
    "and it's locked.",                             # 2
    'Find the hidden *codes in the app',            # 3
    'and type them in.',                            # 4
    'Every right code turns *green.',               # 5
    'Crack them all',                               # 6
    'and the vault *opens',                         # 7
    'to show your prize.',                          # 8
    'Share your win to *claim it.',                 # 9
    'The Dirty December Hunt is on.',               # 10
    'Rules and prizes are in the app.',             # 11
], start=0.35, wps=2.4)
A = S.at
DUR = S.end + 3.6
CODES = ['SNOWB4LL', 'GIFTWRAP', 'JOLLY77', 'TINSEL', 'COCOA5', 'STARLIT']

def code_state(t):
    """typed text, right_p, unlocked tiers, key hit, for the code screen."""
    t0 = A(4) - .1
    code = CODES[0]
    typed = ''; right = 0.0; unl = 0.0; hit = None
    if t >= t0:
        n = int(clamp((t - t0) / 1.0) * len(code))
        typed = code[:n]
        if 0 < n <= len(code) and t < t0 + 1.05: hit = code[n - 1]
    tr = A(5) - .05
    if t >= tr:
        right = prog(t, tr, tr + .3); unl = 1 * eo(prog(t, tr, tr + .4))
    # the rest of the codes during chunk 6 ("Crack them all")
    if t >= A(6) - .3:
        span = (A(7) - .2) - (A(6) - .3)
        k = clamp((t - (A(6) - .3)) / span) * 5
        i = int(min(k, 4.999))
        code = CODES[1 + i]
        frac = k - i
        typed = code[:max(1, int(clamp(frac / .6) * len(code)))]
        right = prog(frac, .6, .75)
        unl = 1 + i + eo(prog(frac, .6, .9))
        if k >= 5: typed, right, unl = CODES[5], 1.0, 6
    return typed, right, unl, hit

def hunt_phone(c, t):
    if t < A(9) - .3:
        typed, right, unl, hit = code_state(t)
        code_screen(c, t, typed=typed, right_p=right, unlocked=unl, key_hit=hit)
        if A(5) - .3 < t < A(5) + .2: tap(c, 280, 810, prog(t, A(5) - .3, A(5) + .2))
    else:
        prize_screen(c, t, open_p=1, share_p=prog(t, A(9) - .3, A(9) + .1),
                     press=1 if A(9) + 1.1 < t < A(9) + 1.3 else 0)
        if A(9) + 1.0 < t < A(9) + 1.5: tap(c, 195, 730, prog(t, A(9) + 1.0, A(9) + 1.5))
        sh = prog(t, A(9) + 1.4, A(9) + 1.8)
        if sh > 0:
            fill_rr(c, 0, 0, 390, 844, 0, (0, 0, 0), .5 * sh)
            y = 844 - 260 * eo(sh)
            fill_rr(c, 0, y, 390, 300, 28, (0.12, 0.12, 0.12))
            text(c, 'Share your win', 24, y + 48, 20, 'xbold', WHITE)
            for i, nm in enumerate(['pf-x', 'pf-whatsapp', 'pf-instagram', 'pf-tiktok']):
                fill_rr(c, 30 + i * 88, y + 80, 66, 66, 18, WHITE)
                img(c, nm, 63 + i * 88, y + 113, 38, center=True)

def events():
    ev = [(A(0), 'pop', .5), (A(0) + .45, 'thud', .5), (A(1), 'whoosh', .3), (A(2) + .3, 'thud', .7),
          (A(3), 'whoosh', .3)]
    ev += [(A(4) - .1 + k * .125, 'type', .35) for k in range(8)]
    ev += [(A(5) - .05, 'ding', .4)]
    span = (A(7) - .2) - (A(6) - .3)
    for i in range(5):
        base = A(6) - .3 + i * span / 5
        ev += [(base + k * .03, 'type', .2) for k in range(5)]
        ev.append((base + .6 * span / 5, 'tick', .45))
    ev += [(A(7), 'thud', .6), (A(7) + .3, 'whoosh', .4), (A(8) + .1, 'cha', .5), (A(9) + 1.1, 'pop', .35),
           (A(10), 'whoosh', .3), (A(10) + .4, 'thud', .5)]
    return ev

def padlock(c, cx, cy, s, a=1.0, rgb=CREAM):
    c.new_sub_path(); c.arc(cx, cy - s * .2, s * .3, math.pi, 0)
    col(c, rgb, a); c.set_line_width(s * .11); c.stroke()
    fill_rr(c, cx - s * .45, cy - s * .2, s * .9, s * .7, s * .12, rgb, a)
    circle(c, cx, cy + s * .1, s * .08, INK, a)
    fill_rr(c, cx - s * .03, cy + s * .1, s * .06, s * .2, s * .03, INK, a)

# ---------- version 1 ----------
def end_card_v1(c, t, t0):
    p = lambda a, b: eo(prog(t, t0 + a, t0 + b))
    a = p(0, .4)
    vault_door(c, W / 2, 470, 230 * (0.8 + .2 * a), t, unlocked=6, open_p=.75, prize=True)
    c.save(); c.translate(0, (1 - p(.2, .6)) * 40)
    hunt_title(c, W / 2, 1000, 170, INK, p(.2, .5))
    text(c, 'is on.', W / 2, 1150, 84, 'black', INK, p(.4, .7), align='center')
    c.restore()
    button(c, 'Join the hunt', W / 2, 1320, 44, t, a=p(.6, .9))
    url_box(c, W / 2, 1510, t, t0 + 1.0, a=p(.8, 1.1))
    pill(c, 'Rules and prizes are in the app.', W / 2, 1700, 38, a=p(A(11) - t0, A(11) - t0 + .3))

def draw_v1(c, t):
    background(c, t)
    if t < A(1) + .1:
        a = 1 - prog(t, A(1) - .2, A(1) + .1)
        c.save(); c.push_group()
        vault_door(c, W / 2, 960, 520, t, spin=t * .6)
        c.pop_group_to_source(); c.paint_with_alpha(.18 * a); c.restore()
        sp = prog(t, A(0) + .05, A(0) + .35)
        if sp > 0:
            s = 1.6 - .6 * eback(sp, 2)
            c.save(); c.translate(W / 2, 960); c.scale(s, s)
            text(c, 'Stop', 0, -30, 150, 'black', INK, a, align='center')
            text(c, 'scrolling.', 0, 110, 150, 'black', INK, a, align='center')
            c.restore()
    if A(1) - .1 < t < A(3) + .2:
        p = prog(t, A(1) - .1, A(1) + .4); a = 1 - prog(t, A(3) - .1, A(3) + .2)
        shake = 0
        if A(2) + .3 < t < A(2) + .8: shake = 14 * math.sin(t * 70) * (1 - prog(t, A(2) + .3, A(2) + .8))
        c.save(); c.push_group()
        hunt_title(c, W / 2, 380, 120, INK)
        vault_door(c, W / 2 + shake, 960, 400 * (0.85 + .15 * eback(p)), t)
        lp = prog(t, A(2) + .2, A(2) + .45)
        if lp > 0: padlock(c, W / 2 + shake, 960, 170 * eback(lp, 2.5))
        c.pop_group_to_source(); c.paint_with_alpha(clamp(p * 2) * a); c.restore()
    if A(3) - .3 < t < A(7) + .1:
        pin = eback(prog(t, A(3) - .3, A(3) + .3), 1.2)
        pout = eio(prog(t, A(7) - .3, A(7) + .1))
        top = 150 + (1 - pin) * 1700 + pout * 1700
        phone(c, W / 2, top, 600, hunt_phone, t)
        la = prog(t, A(3), A(3) + .3) * (1 - prog(t, A(7) - .4, A(7) - .2))
        if la > 0:
            lab = 'Find the hidden codes' if t < A(5) - .1 else ('Right code = green' if t < A(6) - .3 else 'Crack all six')
            pill(c, lab, W / 2, 110, 40, a=la)
    if A(7) - .1 < t < A(9) - .1:
        p = prog(t, A(7) - .1, A(7) + .2); a = 1 - prog(t, A(9) - .4, A(9) - .1)
        op = eio(prog(t, A(7) + .2, A(8) + .2))
        c.save(); c.push_group()
        vault_door(c, W / 2, 900, 430, t, unlocked=6, open_p=op, prize=True, spin=-eio(prog(t, A(7) - .1, A(7) + .3)) * .5)
        c.pop_group_to_source(); c.paint_with_alpha(clamp(p * 2) * a); c.restore()
    if A(9) - .4 < t < A(10) + .1:
        pin = eback(prog(t, A(9) - .4, A(9) + .1), 1.2)
        pout = eio(prog(t, A(10) - .2, A(10) + .1))
        phone(c, W / 2, 150 + (1 - pin) * 1700 + pout * 1700, 600, hunt_phone, t)
    if t > A(1) - .1:
        caption(c, S, t, 1610, size=58, until=A(10) - .1)
    if t >= A(10) - .1: end_card_v1(c, t, A(10) - .1)

# ---------- version 2: the door fills the screen ----------
def end_card_v2(c, t, t0):
    p = lambda a, b: eo(prog(t, t0 + a, t0 + b))
    col(c, (0, 0, 0)); c.paint()
    g = cairo.RadialGradient(W / 2, 700, 0, W / 2, 700, 900)
    g.add_color_stop_rgba(0, 1, .8, .4, .35 * p(0, .6)); g.add_color_stop_rgba(1, 1, .8, .4, 0)
    c.set_source(g); c.paint()
    img(c, 'wordmark-light', W / 2, 260, 300, a=p(0, .3), center=True)
    c.save(); s = 1.3 - .3 * eback(p(.1, .5), 2); c.translate(W / 2, 760); c.scale(s, s)
    hunt_title(c, 0, 0, 230, WHITE, p(.1, .4))
    c.restore()
    text(c, 'is on.', W / 2, 980, 100, 'black', WHITE, p(.4, .7), align='center')
    button(c, 'Join the hunt', W / 2, 1200, 46, t, a=p(.6, .9), bg=WHITE, fg=INK)
    # url in light box
    a = p(.8, 1.1)
    url = 'earnbounti.com'; n = int(clamp((t - t0 - 1.0) / .6) * len(url))
    fw = tw(c, url, 50, 'xbold')
    stroke_rr(c, W / 2 - fw / 2 - 40, 1360, fw + 80, 88, 22, WHITE, 3, a)
    w1 = text(c, url[:n], W / 2 - fw / 2, 1420, 50, 'xbold', WHITE, a)
    text(c, url[n:], W / 2 - fw / 2 + w1, 1420, 50, 'xbold', (0.4, 0.4, 0.4), a)
    ch = S.chunks[11]
    if t > ch['start'] - .1:
        lines = ['Rules and prizes', 'are in the app.']
        big_lines(c, lines, W / 2, 1640, 64, t, [ch['start'], ch['words'][3]['t']], rgb=WHITE, weight='black')

def draw_v2(c, t):
    if t < A(1) - .05:
        col(c, (0, 0, 0)); c.paint()
        big_lines(c, ['Stop', 'scrolling.'], W / 2, 960, 190, t, [A(0) - .05, A(0) + .35], rgb=WHITE)
        return
    if t >= A(10) - .1:
        end_card_v2(c, t, A(10) - .1); return
    background(c, t, strength=.8)
    # door grows in, stays as the stage
    p = prog(t, A(1) - .05, A(1) + .5)
    R = 470 * (0.7 + .3 * eback(p, 1.3))
    typed, right, unl, hit = code_state(t)
    op = eio(prog(t, A(7) + .1, A(8) + .2))
    shake = 0
    if A(2) + .3 < t < A(2) + .8: shake = 16 * math.sin(t * 70) * (1 - prog(t, A(2) + .3, A(2) + .8))
    cy = 1000
    if t >= A(9) - .2: cy = 1000 - 160 * eio(prog(t, A(9) - .2, A(9) + .3))
    vault_door(c, W / 2 + shake, cy, R, t, unlocked=unl, open_p=op, prize=True,
               spin=-eio(prog(t, A(7) - .1, A(7) + .3)) * .5)
    lp = prog(t, A(2) + .2, A(2) + .45) * (1 - prog(t, A(3) - .1, A(3) + .2))
    if lp > 0: padlock(c, W / 2 + shake, cy, 190 * eback(clamp(lp * 1.2), 2.5), a=clamp(lp * 3))
    # code field under the door
    fa = prog(t, A(3) + .2, A(3) + .5) * (1 - prog(t, A(7) - .2, A(7) + .1))
    if fa > 0:
        ok = right > 0
        y = 1560
        fill_rr(c, 120, y, 840, 150, 34, WHITE, fa)
        stroke_rr(c, 120, y, 840, 150, 34, GREEN if ok else INK, 6, fa)
        if ok: fill_rr(c, 120, y, 840, 150, 34, GREEN, .15 * right * fa)
        s = typed if typed else 'Enter a code'
        text(c, s, W / 2, y + 100, 76 if typed else 52, 'black' if typed else 'bold',
             GREEN if ok else (INK if typed else GREY), fa, align='center', spacing=10 if typed else 0)
    # captions at top as big type
    ch = S.active(t)
    if ch and t > A(1) - .1:
        for i, ln in enumerate(wrap(c, ch['text'], 66, 'black', 940)):
            pill(c, ln, W / 2, 150 + i * 116, 62, a=prog(t, ch['start'] - .05, ch['start'] + .15), weight='black')
    if t >= A(9) - .2:
        # share
        a = prog(t, A(9), A(9) + .3)
        button(c, 'Share to claim', W / 2, 1520, 48, t, a=a, press=1 if A(9) + 1.0 < t < A(9) + 1.2 else 0)
        platform_row(c, W / 2, 1720, t, A(9) + .5, names=('pf-x', 'pf-whatsapp', 'pf-instagram', 'pf-tiktok'), s=96)

if __name__ == '__main__':
    ver = sys.argv[1]
    draw = draw_v1 if ver == 'v1' else draw_v2
    out = f'/mnt/project-files/bounti-ads/videos/hunt-{ver}.mp4'
    if len(sys.argv) > 2 and sys.argv[2] == 'stills':
        ts = [float(x) for x in sys.argv[3].split(',')]
        ps = render(draw, DUR, out, stills=ts)
        contact(ps, f'/home/user/stills/hunt-{ver}-sheet.jpg', cols=min(6, len(ps)), w=240)
        print('dur', round(DUR, 2), [round(A(i), 2) for i in range(len(S.chunks))])
    else:
        render(draw, DUR, out, events())
        open(out[:-4] + '.captions.srt', 'w').write(S.srt())
        print('done', out, DUR)
