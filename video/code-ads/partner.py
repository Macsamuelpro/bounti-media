import sys
from common import *

S = Script([
    'Stop scrolling.',                        # 0
    'What if you only paid',                  # 1
    'when a real *customer showed up?',       # 2
    'No wasted ad budget,',                   # 3
    'no paying for views.',                   # 4
    "That's *Bounti.",                        # 5
    'You set a *price',                       # 6
    'for a sign-up, an install or a sale.',   # 7
    'People take your task',                  # 8
    'and bring you *customers.',              # 9
    'We *check every result',                 # 10
    'before you pay.',                        # 11
    'Start your campaign today',              # 12
    'at earnbounti.com.',                     # 13
], start=0.35, wps=2.4)
A = S.at
DUR = S.end + 4.2
RED = (0.90, 0.28, 0.30)
ICONS = ['pf-tiktok', 'pf-instagram', 'pf-x', 'pf-whatsapp', 'pf-youtube', 'pf-facebook']

def word_t(i, j): return S.chunks[i]['words'][j]['t']

def partner_phone(c, t):
    if t < A(8) - .2:
        pick = 0
        if t >= word_t(7, 4) - .05: pick = 1      # install
        if t >= word_t(7, 7) - .05: pick = 2      # sale
        goal = ['sign-up', 'install', 'sale'][pick]
        pp = prog(t, A(7) - .05, A(7) + .2) if pick == 0 else 1
        setup_screen(c, t, pick=pick, pick_p=pp, price_p=prog(t, A(6) + .2, A(6) + 1.0),
                     budget_p=prog(t, A(7) + .4, A(7) + 1.2), goal_word=goal,
                     press=1 if A(8) - .6 < t < A(8) - .4 else 0)
        if A(8) - .7 < t < A(8) - .2: tap(c, 195, 731, prog(t, A(8) - .7, A(8) - .2))
    else:
        cp = prog(t, A(8) + .2, A(10) + .3)
        # rows: start checking, then confirm one by one during 10-11
        st = []
        for i in range(5):
            tt = A(10) + .3 + i * .45
            if i == 3:
                st.append('no' if t > tt else 'checking')
            elif t > tt:
                st.append(('confirmed', prog(t, tt, tt + .25)))
            else:
                st.append('checking')
        results_screen(c, t, count_p=cp, states=st, pay=t > A(11))
        p = prog(t, A(8) - .2, A(8) + .25)
        if p < 1:
            c.save(); c.rectangle(390 * eio(p), 0, 390, 844); c.clip()
            setup_screen(c, t, pick=2, price_p=1, budget_p=1, goal_word='sale'); c.restore()

def events():
    ev = [(A(0), 'pop', .5), (A(0) + .45, 'thud', .5), (A(2) + .5, 'ding', .3),
          (A(3) + .5, 'whoosh', .3), (A(4) + .5, 'whoosh', .3), (A(5), 'whoosh', .35),
          (A(6), 'whoosh', .25)]
    ev += [(A(6) + .2 + k * .27, 'type', .3) for k in range(3)]
    ev += [(A(7) - .05, 'tick', .4), (word_t(7, 4) - .05, 'tick', .4), (word_t(7, 7) - .05, 'tick', .4),
           (A(8) - .6, 'pop', .3), (A(8) - .2, 'whoosh', .25)]
    ev += [(A(10) + .3 + i * .45, 'tick', .45) for i in range(5)]
    ev += [(A(11) + .1, 'cha', .4), (A(12), 'whoosh', .3)]
    ev += [(A(13) + .3 + k * .043, 'type', .25) for k in range(14)]
    return ev

def strike_rows(c, t, rows, y0, dark=True, size=74):
    """rows: (label, start). Text then a red strike across it."""
    fg = WHITE if dark else INK
    for i, (lab, st) in enumerate(rows):
        p = prog(t, st, st + .3)
        if p <= 0: continue
        y = y0 + i * size * 2.2
        a = clamp(p * 2)
        w_ = text(c, lab, W / 2, y, size, 'black', fg, a, align='center')
        sp = eio(prog(t, st + .45, st + .8))
        if sp > 0:
            x0 = W / 2 - w_ / 2 - 20
            c.move_to(x0, y - size * .33); c.line_to(x0 + (w_ + 40) * sp, y - size * .38)
            col(c, RED); c.set_line_width(size * .13); c.set_line_cap(cairo.LINE_CAP_ROUND); c.stroke()

def money_cards(c, t, cy=980):
    """Views count up but no customers vs a real customer that costs a set price."""
    p1 = prog(t, A(1), A(1) + .35)
    if p1 > 0:
        a = clamp(p1 * 2)
        y = cy - 330 + (1 - eback(p1)) * 60
        shadow(c, 140, y, 800, 250, 32, a=.18 * a)
        fill_rr(c, 140, y, 800, 250, 32, WHITE, a)
        v = int(24310 * eo(prog(t, A(1), A(2) + 1.2)))
        text(c, 'Ad views', 190, y + 72, 34, 'bold', MUTED, a)
        text(c, f'{v:,}', 190, y + 170, 86, 'black', INK, a)
        text(c, 'Customers', 890, y + 72, 34, 'bold', MUTED, a, align='right')
        text(c, '0', 890, y + 170, 86, 'black', RED, a, align='right')
    p2 = prog(t, word_t(2, 3) - .05, word_t(2, 3) + .3)
    if p2 > 0:
        a = clamp(p2 * 2)
        y = cy + 30 + (1 - eback(p2)) * 60
        shadow(c, 140, y, 800, 250, 32, a=.25 * a)
        fill_rr(c, 140, y, 800, 250, 32, INK, a)
        circle(c, 245, y + 125, 62, WHITE, a)
        text(c, 'AO', 245, y + 140, 40, 'black', INK, a, align='center')
        text(c, 'New customer', 340, y + 105, 44, 'xbold', WHITE, a)
        img(c, 'brush-check-light', 340, y + 135, 40, a=a)
        text(c, 'Confirmed sign-up', 392, y + 170, 32, 'bold', (0.75, 0.75, 0.75), a)

# ---------- version 1 ----------
def end_card_v1(c, t, t0):
    p = lambda a, b: eo(prog(t, t0 + a, t0 + b))
    bounti_icon(c, W / 2, 330 + (1 - p(0, .4)) * 40, 160, a=p(0, .3))
    img(c, 'wordmark-dark', W / 2, 520, 300, a=p(.1, .4), center=True)
    text(c, 'for businesses', W / 2, 610, 38, 'bold', MUTED, p(.2, .5), align='center')
    a = p(.3, .6)
    text(c, 'Start your', W / 2, 800 + (1 - a) * 30, 116, 'black', INK, a, align='center')
    text(c, 'campaign today', W / 2, 935 + (1 - a) * 30, 116, 'black', INK, a, align='center')
    cw = tw(c, 'campaign', 116, 'black'); fw = tw(c, 'campaign today', 116, 'black')
    if a > 0:
        img(c, 'brush-stroke-dark', W / 2 - fw / 2, 958, cw * 1.04, h=36, clipw=cw * 1.04 * p(.6, 1.0))
    button(c, 'Start a campaign', W / 2, 1140, 44, t, a=p(.7, 1.0), press=1 if t0 + 2.0 < t < t0 + 2.2 else 0)
    url_box(c, W / 2, 1340, t, t0 + 1.0, a=p(.9, 1.2))
    text(c, 'Pay for customers, not views.', W / 2, 1540, 42, 'xbold', INK, p(1.5, 1.9), align='center')

def draw_v1(c, t):
    background(c, t)
    if t < A(1) + .1:
        scroll = 2600 * eo(prog(t, 0, A(0) + .7))
        a = 1 - prog(t, A(1) - .2, A(1) + .1)
        for r in range(12):
            for k in range(3):
                y = 800 - scroll + r * 260
                if -200 < y < 2100:
                    app_tile(c, ICONS[(r * 3 + k) % 6], 270 + k * 270, y, 170, a=.5 * a)
        sp = prog(t, A(0) + .05, A(0) + .35)
        if sp > 0:
            s = 1.6 - .6 * eback(sp, 2)
            c.save(); c.translate(W / 2, 960); c.scale(s, s)
            fill_rr(c, -440, -190, 880, 340, 60, WHITE, .92 * a)
            text(c, 'Stop', 0, -30, 150, 'black', INK, a, align='center')
            text(c, 'scrolling.', 0, 110, 150, 'black', INK, a, align='center')
            c.restore()
    if A(1) - .1 < t < A(3) - .05:
        c.save(); a = 1 - prog(t, A(3) - .3, A(3) - .05)
        c.push_group(); money_cards(c, t); c.pop_group_to_source(); c.paint_with_alpha(a); c.restore()
    if A(3) - .05 <= t < A(5) - .05:
        p = prog(t, A(3) - .05, A(3) + .2)
        fill_rr(c, 0, 0, W, H, 0, (0, 0, 0), p)
        strike_rows(c, t, [('No wasted', A(3)), ('ad budget', A(3) + .25), ('No paying', A(4)), ('for views', A(4) + .25)], 720, size=100)
    if A(5) - .1 < t < A(6) + .2:
        p = prog(t, A(5), A(5) + .35); a = 1 - prog(t, A(6) - .1, A(6) + .2)
        bounti_icon(c, W / 2, 800, 260 * (0.6 + .4 * eback(p)), a=clamp(p * 2) * a)
        img(c, 'wordmark-dark', W / 2, 1080, 480, a=prog(t, A(5) + .2, A(5) + .5) * a, center=True)
        pill(c, 'for businesses', W / 2, 1230, 40, a=prog(t, A(5) + .4, A(5) + .7) * a)
    if A(6) - .3 < t < A(12) + .2:
        pin = eback(prog(t, A(6) - .3, A(6) + .3), 1.2)
        pout = eio(prog(t, A(12) - .3, A(12) + .2))
        side = eio(prog(t, A(10) - .3, A(10) + .2))
        cx = W / 2 - 200 * side; width = 600 - 60 * side
        top = 150 + (1 - pin) * 1700 + pout * 1700
        # people flying in during 8-9
        if A(8) < t < A(10) + .5:
            for i in range(8):
                st = A(8) + .3 + i * .28
                q = prog(t, st, st + .7)
                if 0 < q < 1:
                    sx = 130 if i % 2 == 0 else W - 130
                    sy = 420 + (i * 197) % 1000
                    pop = eback(clamp(q / .25), 2)
                    m = eio(clamp((q - .3) / .7))
                    x = lerp(sx, cx, m); y = lerp(sy, top + 450, m)
                    r = 62 * pop * (1 - m * .6)
                    circle(c, x, y, r, INK, 1 - m * .4)
                    text(c, ROWS[i % 5][0], x, y + r * .3, r * .7, 'black', WHITE, 1 - m * .4, align='center')
        phone(c, cx, top, width, partner_phone, t)
        if t < A(8):
            la = prog(t, A(6), A(6) + .3) * (1 - prog(t, A(8) - .3, A(8)))
            if la > 0: pill(c, 'You set the price', W / 2, 110, 40, a=la)
        if side > 0:
            checklist(c, 560 + (1 - side) * 400, 760, ['Checked', 'Confirmed', 'Then you pay'],
                      [A(10) + .4, A(10) + 1.0, A(11) + .1], t, w=480, size=40, a=side)
    if t > A(1) - .1 and not (A(3) - .05 <= t < A(5) - .05):
        caption(c, S, t, 1610, size=58, until=A(12) - .1)
    elif A(3) - .05 <= t < A(5) - .05:
        caption(c, S, t, 1610, size=58, dark_bg=True)
    if t >= A(12) - .1: end_card_v1(c, t, A(12) - .1)

# ---------- version 2 ----------
def end_card_v2(c, t, t0):
    p = lambda a, b: eo(prog(t, t0 + a, t0 + b))
    background(c, t)
    h = 780 * p(0, .35)
    fill_rr(c, 0, 0, W, h, 0, (0, 0, 0))
    if h > 0:
        c.save(); c.rectangle(0, 0, W, h); c.clip()
        img(c, 'wordmark-light', W / 2, 360, 520, a=p(.2, .5), center=True)
        text(c, 'Pay for customers,', W / 2, 560, 60, 'black', WHITE, p(.35, .6), align='center')
        text(c, 'not views.', W / 2, 640, 60, 'black', WHITE, p(.45, .7), align='center')
        c.restore()
    big_lines(c, ['Start your', 'campaign', 'today'], W / 2, 1040, 104, t, [t0 + .4, t0 + .55, t0 + .7], keys=(1,))
    button(c, 'Start a campaign', W / 2, 1380, 44, t, a=p(.9, 1.2))
    url_box(c, W / 2, 1580, t, t0 + 1.1, a=p(1.0, 1.3))

def draw_v2(c, t):
    dark = t < A(1) - .05 or (A(3) - .05 <= t < A(6) - .05)
    if dark: col(c, (0, 0, 0)); c.paint()
    else: background(c, t, strength=.8)
    if t < A(1) - .05:
        big_lines(c, ['Stop', 'scrolling.'], W / 2, 960, 190, t, [A(0) - .05, A(0) + .35], rgb=WHITE)
    elif t < A(3) - .05:
        big_lines(c, ['What if', 'you only paid', 'when a real', 'customer', 'showed up?'], W / 2, 900, 116, t,
                  [A(1), word_t(1, 2), A(2), word_t(2, 3), word_t(2, 4)], keys=(3,))
    elif t < A(5) - .05:
        strike_rows(c, t, [('No wasted', A(3)), ('ad budget,', A(3) + .25), ('no paying', A(4)), ('for views.', A(4) + .25)], 640, size=120)
    elif t < A(6) - .05:
        p = prog(t, A(5), A(5) + .3)
        text(c, "That's", W / 2, 820, 90, 'black', WHITE, clamp(p * 2), align='center')
        img(c, 'wordmark-light', W / 2, 1000, 640 * (0.8 + .2 * eback(prog(t, A(5) + .25, A(5) + .55))),
            a=prog(t, A(5) + .25, A(5) + .45), center=True)
    elif t < A(8) - .05:
        big_lines(c, ['You set', 'a price'], W / 2, 360, 130, t, [A(6), word_t(6, 2)], keys=(1,))
        chips = [('Sign-up', word_t(7, 2)), ('Install', word_t(7, 4)), ('Sale', word_t(7, 7))]
        for i, (lab, st) in enumerate(chips):
            p = prog(t, st - .05, st + .3)
            if p <= 0: continue
            y = 820 + i * 290
            k = eback(p, 1.8)
            c.save(); c.translate(W / 2 + (1 - k) * 600 * (1 if i % 2 else -1), y)
            shadow(c, -400, -110, 800, 220, 40, a=.2)
            fill_rr(c, -400, -110, 800, 220, 40, WHITE)
            img(c, GOALS[i][1], -300, 0, 110, center=True)
            text(c, lab, -210, 30, 80, 'black', INK)
            text(c, '₦300', 360, 30, 64, 'black', MUTED, align='right')
            c.restore()
        caption(c, S, t, 1760, size=54) if t > A(7) - .1 else None
    elif t < A(12) - .1:
        p = prog(t, A(8) - .05, A(8) + .4)
        phone(c, W / 2 + 40, 380 + (1 - eback(p, 1.2)) * 1500, 640, partner_phone, t, tilt=-.04)
        ch = S.active(t)
        if ch:
            for i, ln in enumerate(wrap(c, ch['text'], 64, 'black', 900)):
                pill(c, ln, W / 2, 150 + i * 112, 60, a=prog(t, ch['start'] - .05, ch['start'] + .15), weight='black')
    else:
        end_card_v2(c, t, A(12) - .1)

if __name__ == '__main__':
    ver = sys.argv[1]
    draw = draw_v1 if ver == 'v1' else draw_v2
    out = f'/mnt/project-files/bounti-ads/videos/partner-{ver}.mp4'
    if len(sys.argv) > 2 and sys.argv[2] == 'stills':
        ts = [float(x) for x in sys.argv[3].split(',')]
        ps = render(draw, DUR, out, stills=ts)
        contact(ps, f'/home/user/stills/partner-{ver}-sheet.jpg', cols=min(6, len(ps)), w=240)
        print('dur', round(DUR, 2), [round(A(i), 2) for i in range(len(S.chunks))])
    else:
        render(draw, DUR, out, events())
        open(out[:-4] + '.captions.srt', 'w').write(S.srt())
        print('done', out, DUR)
