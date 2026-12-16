import sys
from common import *

S = Script([
    'Stop scrolling.',                       # 0
    'What if the apps you already use',      # 1
    'paid you for your *time?',              # 2
    "That's *Bounti.",                       # 3
    'Businesses post *tasks:',               # 4
    'sign up for an app,',                   # 5
    'try a product,',                        # 6
    'share a link.',                         # 7
    'Pick one,',                             # 8
    'do it,',                                # 9
    'send your *proof.',                     # 10
    'We *check it,',                         # 11
    "and you're paid what the task shows.",  # 12
    'Cash out to your *bank',                # 13
    'once you reach the minimum.',           # 14
    'Join *free today',                      # 15
    'at earnbounti.com.',                    # 16
], start=0.35, wps=2.4)
A = S.at
DUR = S.end + 4.2
ICONS = ['pf-tiktok', 'pf-instagram', 'pf-x', 'pf-whatsapp', 'pf-youtube', 'pf-facebook']

# ---------- phone content timeline (shared by both versions) ----------
def hunter_phone(c, t):
    # which screen
    if t < A(13) - .2:
        # feed
        if t < A(8):
            off = eio(prog(t, A(6), A(6) + .45)) + eio(prog(t, A(7), A(7) + .45))
        else:
            off = 2 - eio(prog(t, A(8), A(8) + .55)) * 2
        fill = eio(prog(t, A(9), A(9) + .9))
        status = None; sp = 1
        if t >= A(11) - .1:
            status = 'checking'; sp = prog(t, A(11) - .1, A(11) + .2)
        if t >= A(12) + .9:
            status = 'confirmed'; sp = prog(t, A(12) + .9, A(12) + 1.2)
        bal = '1,360' if t > A(12) + 1.0 else '1,240'
        feed_screen(c, t, offset=off, fill=fill, status=status, status_p=sp, balance=bal, card_idx=0)
        if A(9) - .1 < t < A(9) + .6: tap(c, 195, 731, prog(t, A(9) - .1, A(9) + .6))
        sh = prog(t, A(10), A(10) + .45) * (1 - prog(t, A(11) - .3, A(11)))
        if sh > 0:
            proof_sheet(c, t, sh, shot_p=prog(t, A(10) + .5, A(10) + .9),
                        press=1 if A(10) + 1.25 < t < A(10) + 1.5 else 0)
            if A(10) + 1.15 < t < A(10) + 1.7: tap(c, 195, 703, prog(t, A(10) + 1.15, A(10) + 1.7))
        ab = prog(t, A(12) + .8, A(12) + 1.25) * (1 - prog(t, A(13) - .6, A(13) - .3))
        alert_banner(c, ab if ab < 1 else 1)
    else:
        wallet_screen(c, t, bal_p=1, press=1 if A(14) + .9 < t < A(14) + 1.1 else 0,
                      sent_p=prog(t, A(14) + 1.1, A(14) + 1.5))
        if A(14) + .8 < t < A(14) + 1.4: tap(c, 195, 366, prog(t, A(14) + .8, A(14) + 1.4))
        # slide-in wipe from right on switch
        p = prog(t, A(13) - .2, A(13) + .25)
        if p < 1:
            c.save(); c.rectangle(390 * eio(p), 0, 390, 844); c.clip()
            feed_screen(c, t, offset=0, fill=1, status='confirmed', balance='1,360', card_idx=0)
            c.restore()

def events():
    ev = [(A(0), 'pop', .5), (A(0) + .45, 'thud', .5)]
    for i in range(6): ev.append((A(1) + .2 + i * .22, 'pop', .25))
    ev += [(A(2) + .9, 'ding', .3), (A(3), 'whoosh', .35), (A(4), 'whoosh', .3),
           (A(5), 'whoosh', .2), (A(6), 'whoosh', .2), (A(7), 'whoosh', .2),
           (A(8), 'tick', .5), (A(9), 'tick', .5), (A(10), 'tick', .5), (A(10) + 1.25, 'pop', .3),
           (A(12) + .85, 'cha', .55), (A(13) - .2, 'whoosh', .25), (A(14) + .9, 'pop', .35),
           (A(14) + 1.15, 'ding', .3), (A(15), 'whoosh', .3)]
    ev += [(A(16) + .3 + k * .043, 'type', .25) for k in range(14)]
    return ev

# ---------- version 1: the reference layout ----------
def end_card_v1(c, t, t0):
    p = lambda a, b: eo(prog(t, t0 + a, t0 + b))
    bounti_icon(c, W / 2, 360 + (1 - p(0, .4)) * 40, 170, a=p(0, .3))
    img(c, 'wordmark-dark', W / 2, 560, 330, a=p(.1, .4), center=True)
    a = p(.3, .6)
    text(c, 'Join free', W / 2, 790 + (1 - a) * 30, 130, 'black', INK, a, align='center')
    text(c, 'today', W / 2, 960 + (1 - a) * 30, 130, 'black', INK, a, align='center')
    bw = tw(c, 'free', 130, 'black')
    if a > 0:
        fw = tw(c, 'Join free', 130, 'black')
        img(c, 'brush-stroke-dark', W / 2 + fw / 2 - bw * 1.02, 815, bw * 1.04, h=40, clipw=bw * 1.04 * p(.6, 1.0))
    button(c, 'Start free', W / 2, 1130, 46, t, a=p(.7, 1.0), press=1 if t0 + 2.0 < t < t0 + 2.2 else 0)
    url_box(c, W / 2, 1330, t, t0 + 1.0, a=p(.9, 1.2))
    platform_row(c, W / 2, 1520, t, t0 + 1.4)
    text(c, 'Pay depends on each task.', W / 2, 1680, 30, 'bold', MUTED, p(1.6, 2.0), align='center')

def draw_v1(c, t):
    background(c, t)
    # 0: Stop scrolling, icons scrolling then stop
    if t < A(1) + .1:
        v = 2600 * (1 - eo(prog(t, 0, A(0) + .7)))
        scroll = 2600 * eo(prog(t, 0, A(0) + .7))
        a = 1 - prog(t, A(1) - .2, A(1) + .1)
        for r in range(12):
            for k in range(3):
                y = 2400 - scroll + r * 260 - 1600
                x = 270 + k * 270
                if -200 < y < 2100:
                    app_tile(c, ICONS[(r * 3 + k) % 6], x, y, 170, a=.5 * a)
        sp = prog(t, A(0) + .05, A(0) + .35)
        if sp > 0:
            s = 1.6 - .6 * eback(sp, 2)
            c.save(); c.translate(W / 2, 960); c.scale(s, s)
            fill_rr(c, -440, -190, 880, 340, 60, WHITE, .92 * a)
            text(c, 'Stop', 0, -30, 150, 'black', INK, a, align='center')
            text(c, 'scrolling.', 0, 110, 150, 'black', INK, a, align='center')
            c.restore()
    # 1-2: apps arc
    if A(1) - .1 < t < A(3) + .1:
        a = 1 - prog(t, A(3) - .2, A(3) + .1)
        for i, nm in enumerate(ICONS):
            ang = math.pi * (1.1 + i * .16)
            p = prog(t, A(1) + .2 + i * .22, A(1) + .5 + i * .22)
            R = 360 + (1 - eback(p)) * 120
            cx, cy = W / 2 + math.cos(ang) * R, 1000 + math.sin(ang) * R * .9
            cy += 10 * math.sin(t * 2 + i)
            app_tile(c, nm, cx, cy, 170, a=clamp(p * 2) * a)
        cp = prog(t, A(2) + .8, A(2) + 1.1)
        if cp > 0:
            k = eback(cp)
            img(c, 'coin', W / 2, 980, 260 * k, a=a, center=True)
    # 3: That's Bounti
    if A(3) - .1 < t < A(4) + .2:
        p = prog(t, A(3), A(3) + .35); a = 1 - prog(t, A(4) - .1, A(4) + .2)
        bounti_icon(c, W / 2, 820, 260 * (0.6 + .4 * eback(p)), a=clamp(p * 2) * a)
        img(c, 'wordmark-dark', W / 2, 1100, 480, a=prog(t, A(3) + .2, A(3) + .5) * a, center=True)
    # 4-14: phone
    if A(4) - .3 < t < A(15) + .2:
        pin = eback(prog(t, A(4) - .3, A(4) + .3), 1.2)
        pout = eio(prog(t, A(15) - .3, A(15) + .2))
        # position: left during 8-10 for checklist
        side = eio(prog(t, A(8) - .3, A(8) + .2)) * (1 - eio(prog(t, A(11) - .2, A(11) + .3)))
        cx = W / 2 - 200 * side
        width = 600 - 60 * side
        top = 150 + (1 - pin) * 1700 + pout * 1700
        phone(c, cx, top, width, hunter_phone, t)
        if t < A(8) + .3:
            la = prog(t, A(4), A(4) + .3) * (1 - prog(t, A(8) - .2, A(8) + .1))
            if la > 0: pill(c, 'Businesses post tasks', W / 2, 110, 40, a=la)
        if side > 0:
            checklist(c, 560 + (1 - side) * 400, 720, ['Pick one', 'Do it', 'Send proof'],
                      [A(8), A(9), A(10)], t, w=480, size=40, a=side)
    caption(c, S, t, 1610, size=58, until=A(15) - .1) if t > A(1) - .1 else None
    if t >= A(15) - .1: end_card_v1(c, t, A(15) - .1)

# ---------- version 2: bold type, black interludes ----------
def draw_v2(c, t):
    dark = t < A(1) - .05 or (A(3) - .05 <= t < A(4) - .05)
    if dark:
        col(c, (0, 0, 0)); c.paint()
    else:
        background(c, t, strength=.8)
    if t < A(1) - .05:
        big_lines(c, ['Stop', 'scrolling.'], W / 2, 960, 190, t, [A(0) - .05, A(0) + .35], rgb=WHITE)
    elif t < A(3) - .05:
        big_lines(c, ['What if', 'the apps you', 'already use'], W / 2, 520, 108, t,
                  [A(1), S.chunks[1]['words'][2]['t'], S.chunks[1]['words'][5]['t']])
        big_lines(c, ['paid you', 'for your', 'time?'], W / 2, 1380, 108, t,
                  [A(2), S.chunks[2]['words'][2]['t'], S.chunks[2]['words'][4]['t']], keys=(2,))
        for i, nm in enumerate(ICONS):
            p = prog(t, A(1) + .3 + i * .15, A(1) + .6 + i * .15)
            x = 140 + i * 160
            app_tile(c, nm, x, 925 + 8 * math.sin(t * 3 + i), 120, a=clamp(p * 2))
    elif t < A(4) - .05:
        p = prog(t, A(3), A(3) + .3)
        text(c, "That's", W / 2, 820, 90, 'black', WHITE, clamp(p * 2), align='center')
        img(c, 'wordmark-light', W / 2, 1000, 640 * (0.8 + .2 * eback(prog(t, A(3) + .25, A(3) + .55))),
            a=prog(t, A(3) + .25, A(3) + .45), center=True)
    elif t < A(8) - .05:
        big_lines(c, ['Businesses', 'post tasks:'], W / 2, 300, 104, t, [A(4), S.chunks[4]['words'][1]['t']], keys=(1,))
        # cards fan in
        for i in range(3):
            st = A(5 + i)
            p = prog(t, st, st + .4)
            if p <= 0: continue
            k = eback(p, 1.3)
            ang = (-.10, .0, .10)[i]
            c.save(); c.translate(W / 2 + (i - 1) * 200, 1060 + abs(i - 1) * 40 + (1 - k) * 900); c.rotate(ang); c.scale(1.1, 1.1)
            c.translate(-195, -306)
            shadow(c, 12, 0, 366, 612, 28, a=.3, spread=40, dy=24)
            task_card(c, TASKS[i], 0, 0, t)
            c.restore()
        caption(c, S, t, 1740, size=54, maxw=980) if t > A(5) - .1 else None
    elif t < A(11) - .05:
        rows = [('1', 'Pick one', A(8)), ('2', 'Do it', A(9)), ('3', 'Send your proof', A(10))]
        for i, (n, lab, st) in enumerate(rows):
            p = prog(t, st, st + .3)
            if p <= 0: continue
            y = 470 + i * 470
            k = eback(p, 2)
            a = clamp(p * 2)
            text(c, n, 110, y + 40 * (1 - k), 300, 'black', INK, a)
            text(c, lab, 330, y - 110 + 40 * (1 - k), 96 if len(lab) < 10 else 80, 'black', INK, a)
            if i == 0:
                c.save(); c.translate(330, y - 70); c.scale(.4, .4); c.rotate(-.03)
                task_card(c, TASKS[0], 0, 0, t); c.restore()
                c.save(); c.rectangle(330, y - 70, 380 * .62 + 20, 200); c.clip(); c.restore()
            if i == 1:
                c.save(); c.translate(330, y - 40); c.scale(1.55, 1.55)
                fill_rr(c, -16, -14, 392, 96, 48, INK)
                claim_button(c, 0, 0, 360, 68, eio(prog(t, A(9) + .1, A(9) + .9)), 'Claim', t, 'Claimed')
                c.restore()
            if i == 2:
                ap = prog(t, A(10) + .2, A(10) + .5)
                fill_rr(c, 330, y - 50, 300, 190, 22, (0.94, 0.94, 0.94), ap)
                for kk in range(4): fill_rr(c, 360, y - 15 + kk * 36, 210 - kk % 2 * 70, 14, 7, (0.74, 0.74, 0.74), ap)
                circle(c, 600, y - 20, 18, GREEN, clamp(prog(t, A(10) + .7, A(10) + 1.0)))
    elif t < A(15) - .1:
        # big phone, caption in a black box at top
        p = prog(t, A(11) - .05, A(11) + .4)
        phone(c, W / 2 + 40, 380 + (1 - eback(p, 1.2)) * 1500, 640, hunter_phone, t, tilt=-.04)
        ch = S.active(t)
        if ch:
            lines = wrap(c, ch['text'], 64, 'black', 900)
            for i, ln in enumerate(lines):
                pill(c, ln, W / 2, 150 + i * 112, 60, a=prog(t, ch['start'] - .05, ch['start'] + .15), weight='black')
    else:
        end_card_v2(c, t, A(15) - .1)

def end_card_v2(c, t, t0):
    p = lambda a, b: eo(prog(t, t0 + a, t0 + b))
    background(c, t)
    # black top band
    h = 820 * p(0, .35)
    fill_rr(c, 0, 0, W, h, 0, (0, 0, 0))
    if h > 0:
        c.save(); c.rectangle(0, 0, W, h); c.clip()
        img(c, 'wordmark-light', W / 2, 420, 560, a=p(.2, .5), center=True)
        text(c, 'Tasks from real businesses.', W / 2, 600, 44, 'bold', (0.8, 0.8, 0.8), p(.35, .6), align='center')
        c.restore()
    a = p(.4, .7)
    big_lines(c, ['Join free', 'today'], W / 2, 1010, 120, t, [t0 + .4, t0 + .6], keys=(0,))
    button(c, 'Start free', W / 2, 1300, 46, t, a=p(.8, 1.1))
    url_box(c, W / 2, 1500, t, t0 + 1.1, a=p(1.0, 1.3))
    text(c, 'Pay depends on each task.', W / 2, 1700, 30, 'bold', MUTED, p(1.6, 2.0), align='center')

if __name__ == '__main__':
    ver = sys.argv[1]
    draw = draw_v1 if ver == 'v1' else draw_v2
    out = f'/mnt/project-files/bounti-ads/videos/hunter-{ver}.mp4'
    if len(sys.argv) > 2 and sys.argv[2] == 'stills':
        ts = [float(x) for x in sys.argv[3].split(',')]
        ps = render(draw, DUR, out, stills=ts)
        contact(ps, f'/home/user/stills/hunter-{ver}-sheet.jpg', cols=min(6, len(ps)), w=240)
        print('dur', DUR, [round(A(i), 2) for i in range(len(S.chunks))])
    else:
        render(draw, DUR, out, events())
        open(out[:-4] + '.captions.srt', 'w').write(S.srt())
        print('done', out, DUR)
