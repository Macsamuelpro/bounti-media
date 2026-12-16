"""Bounti screens rebuilt for the ads, in 390x844 logical phone units. Sample data only."""
import math
import cairocffi as cairo
from engine import *

BG = (0.043, 0.043, 0.043)
CARD = (0.09, 0.09, 0.09)
LINE = (0.17, 0.17, 0.17)
SOFT = (0.62, 0.62, 0.62)
AMBER = (0.96, 0.70, 0.25)

# ---------------- hunter app (dark) ----------------
TASKS = [
    dict(kind='Sign up', title='Sign up for Pocketly', sub='Create an account and verify your email.',
         reward='120', icon='pf-playstore', tint=(0.13, 0.22, 0.18)),
    dict(kind='Try it', title='Try Brightmart', sub='Place your first order in the app.',
         reward='250', icon='pf-appstore', tint=(0.20, 0.16, 0.12)),
    dict(kind='Share', title='Share Lumi on WhatsApp', sub='Post the link to your status.',
         reward='60', icon='pf-whatsapp', tint=(0.10, 0.20, 0.13)),
]

def coin(c, x, y, s):
    img(c, 'coin', x, y, s)

def hunter_header(c, balance='1,240'):
    status_bar(c, True)
    img(c, 'wordmark-light', 20, 62, 92)
    w_ = tw(c, balance, 15, 'bold')
    pw = w_ + 46
    fill_rr(c, 370 - pw, 56, pw, 34, 17, (0.12, 0.12, 0.12))
    coin(c, 370 - pw + 7, 62, 22)
    text(c, balance, 370 - pw + 35, 78, 15, 'bold', WHITE)
    text(c, 'For you', 20, 122, 16, 'bold', WHITE)
    text(c, 'My hunts', 98, 122, 16, 'bold', SOFT)
    fill_rr(c, 20, 130, 58, 3, 1.5, WHITE)

def claim_button(c, x, y, w, h, fill, label='Claim', t=0.0, done_label=None):
    """White water rising inside the button (the app's claim fill, white)."""
    stroke_rr(c, x, y, w, h, h / 2, WHITE, 2)
    lab = label
    text(c, lab, x + w / 2, y + h / 2 + 7, 19, 'bold', WHITE, align='center')
    if fill > 0:
        c.save(); rr(c, x, y, w, h, h / 2); c.clip()
        level = y + h - (h + 8) * fill
        c.move_to(x - 5, level)
        for i in range(0, int(w) + 12, 6):
            c.line_to(x + i, level + 4 * math.sin(i / 22 + t * 9) * (1 - fill * .6))
        c.line_to(x + w + 10, y + h + 10); c.line_to(x - 5, y + h + 10); c.close_path()
        col(c, WHITE); c.fill_preserve(); c.clip()
        text(c, done_label if (done_label and fill >= 1) else lab, x + w / 2, y + h / 2 + 7, 19, 'bold', INK, align='center')
        c.restore()

def task_card(c, task, y, fill=0.0, t=0.0, status=None, status_p=1.0, claimed_label='Claimed'):
    x, w, h = 12, 366, 612
    g = cairo.LinearGradient(0, y, 0, y + h)
    tr, tg, tb = task['tint']
    g.add_color_stop_rgb(0, tr, tg, tb); g.add_color_stop_rgb(1, .06, .06, .06)
    rr(c, x, y, w, h, 28); c.set_source(g); c.fill()
    # big icon tile
    fill_rr(c, x + 24, y + 28, 92, 92, 24, WHITE, .96)
    img(c, task['icon'], x + 70, y + 74, 54, center=True)
    fill_rr(c, x + w - 112, y + 30, 88, 32, 16, WHITE, .14)
    text(c, task['kind'], x + w - 68, y + 52, 14, 'bold', WHITE, align='center')
    # title
    yy = y + 190
    for ln in wrap(c, task['title'], 32, 'xbold', 320):
        text(c, ln, x + 24, yy, 32, 'xbold', WHITE); yy += 38
    for ln in wrap(c, task['sub'], 16, 'regular', 320):
        text(c, ln, x + 24, yy + 6, 16, 'regular', SOFT); yy += 22
    # reward
    ry = y + h - 200
    text(c, 'You get', x + 24, ry, 14, 'bold', SOFT)
    coin(c, x + 24, ry + 14, 34)
    rw = text(c, task['reward'], x + 66, ry + 42, 34, 'black', WHITE)
    text(c, 'BTY', x + 72 + rw, ry + 42, 16, 'bold', SOFT)
    text(c, '48 spots left', x + w - 24, ry + 42, 14, 'bold', SOFT, align='right')
    # status row
    if status:
        sa = eo(status_p)
        sy = y + h - 140
        if status == 'checking':
            fill_rr(c, x + 24, sy, 150, 34, 17, AMBER, .16 * sa)
            circle(c, x + 42, sy + 17, 5, AMBER, sa)
            text(c, 'Checking', x + 56, sy + 23, 15, 'bold', AMBER, sa)
        else:
            fill_rr(c, x + 24, sy, 160, 34, 17, GREEN, .18 * sa)
            img(c, 'brush-check-light', x + 34, sy + 7, 22, a=sa)
            text(c, 'Confirmed', x + 62, sy + 23, 15, 'bold', GREEN, sa)
    claim_button(c, x + 24, y + h - 84, w - 48, 58, fill, 'Claim', t, done_label=claimed_label)

def bottom_nav(c):
    fill_rr(c, 0, 770, 390, 74, 0, BG)
    for i, x in enumerate([45, 120, 270, 345]):
        fill_rr(c, x - 11, 792, 22, 18, 5, SOFT if i else WHITE, .9)
    circle(c, 195, 800, 26, WHITE)
    c.move_to(185, 806); c.line_to(205, 794); c.line_to(198, 812); c.close_path(); col(c, INK); c.fill()

def feed_screen(c, t, offset=0.0, fill=0.0, status=None, status_p=1.0, balance='1,240', card_idx=None):
    """offset: fractional index of the card scrolled to (0=first)."""
    col(c, BG); c.paint()
    hunter_header(c, balance)
    c.save(); c.rectangle(0, 140, 390, 630); c.clip()
    for i, task in enumerate(TASKS):
        y = 150 + (i - offset) * 630
        if -640 < y < 800:
            task_card(c, task, y, fill if (card_idx is None or card_idx == i) else 0, t,
                      status if (card_idx == i) else None, status_p)
    c.restore()
    bottom_nav(c)

def proof_sheet(c, t, p, shot_p=0.0, press=0.0):
    """Bottom sheet 'Send your proof'. p=slide 0..1."""
    if p <= 0: return
    fill_rr(c, 0, 0, 390, 844, 0, (0, 0, 0), .55 * p)
    sy = 844 - 470 * eo(p)
    fill_rr(c, 0, sy, 390, 520, 30, (0.11, 0.11, 0.11))
    fill_rr(c, 175, sy + 10, 40, 5, 2.5, SOFT)
    text(c, 'Send your proof', 24, sy + 58, 24, 'xbold', WHITE)
    text(c, 'Add a screenshot of your new account.', 24, sy + 86, 15, 'regular', SOFT)
    # screenshot slot
    bx, by, bw, bh = 24, sy + 110, 342, 200
    stroke_rr(c, bx, by, bw, bh, 18, SOFT, 1.5, .5)
    if shot_p > 0:
        a = eo(shot_p)
        fill_rr(c, bx + 110, by + 14 + (1 - a) * 20, 122, 172, 12, (0.95, 0.95, 0.95), a)
        fill_rr(c, bx + 122, by + 30 + (1 - a) * 20, 60, 8, 4, (0.55, 0.55, 0.55), a)
        for k in range(5):
            fill_rr(c, bx + 122, by + 54 + k * 22 + (1 - a) * 20, 98 - (k % 2) * 30, 8, 4, (0.78, 0.78, 0.78), a)
        circle(c, bx + 210, by + 34 + (1 - a) * 20, 10, GREEN, a)
    else:
        text(c, '+ Add screenshot', bx + bw / 2, by + bh / 2 + 6, 17, 'bold', SOFT, align='center')
    # send button
    yb = sy + 336
    fill_rr(c, 24, yb, 342, 58, 29, WHITE, 1 - .25 * press)
    text(c, 'Send proof', 195, yb + 36, 19, 'bold', INK, align='center')

def alert_banner(c, p, line1='Confirmed', line2='120 BTY added to your balance.'):
    if p <= 0: return
    y = -110 + 128 * eback(clamp(p)) if p < 1 else 18
    fill_rr(c, 10, y, 370, 82, 24, (0.16, 0.16, 0.16), .97)
    fill_rr(c, 24, y + 17, 48, 48, 12, BG)
    img(c, 'b-light', 48, y + 41, 30, center=True)
    text(c, 'Bounti', 84, y + 34, 14, 'bold', SOFT)
    text(c, 'now', 366, y + 34, 13, 'regular', SOFT, align='right')
    text(c, line1, 84, y + 56, 16, 'bold', WHITE)
    text(c, line2, 84, y + 74, 13.5, 'regular', (0.85, 0.85, 0.85))

def wallet_screen(c, t, bal_p=1.0, press=0.0, sent_p=0.0):
    col(c, BG); c.paint()
    status_bar(c, True)
    text(c, 'Wallet', 20, 100, 30, 'xbold', WHITE)
    # cream paper card
    x, y, w, h = 16, 130, 358, 300
    fill_rr(c, x, y, w, h, 26, CREAM)
    text(c, 'Your balance', x + 24, y + 44, 15, 'bold', MUTED)
    bal = int(lerp(1240, 1360, eo(bal_p)))
    coin(c, x + 24, y + 66, 40)
    bw_ = text(c, f'{bal:,}', x + 74, y + 102, 50, 'black', INK)
    text(c, 'BTY', x + 82 + bw_, y + 102, 18, 'bold', MUTED)
    # minimum bar
    text(c, 'Minimum to cash out: 500 BTY', x + 24, y + 150, 14, 'bold', MUTED)
    fill_rr(c, x + 24, y + 164, w - 48, 10, 5, (0.85, 0.82, 0.76))
    fill_rr(c, x + 24, y + 164, (w - 48), 10, 5, INK)
    img(c, 'brush-check-dark', x + w - 50, y + 132, 24)
    fill_rr(c, x + 24, y + 206, w - 48, 60, 30, INK, 1 - .2 * press)
    text(c, 'Withdraw', x + w / 2, y + 243, 19, 'bold', WHITE, align='center')
    # bank row
    by = 460
    fill_rr(c, 16, by, 358, 86, 22, CARD)
    fill_rr(c, 34, by + 20, 46, 46, 14, (0.2, 0.2, 0.2))
    # bank glyph
    c.move_to(57, by + 28); c.line_to(72, by + 37); c.line_to(42, by + 37); c.close_path(); col(c, WHITE); c.fill()
    for k in range(3): fill_rr(c, 45 + k * 9, by + 40, 4, 14, 1, WHITE)
    fill_rr(c, 42, by + 55, 30, 3, 1, WHITE)
    text(c, 'To your bank', 96, by + 38, 15, 'bold', SOFT)
    text(c, 'Bank account ••••4821', 96, by + 62, 17, 'bold', WHITE)
    if sent_p > 0:
        a = eo(sent_p)
        fill_rr(c, 16, 570 + (1 - a) * 30, 358, 120, 24, (0.10, 0.20, 0.13), a)
        img(c, 'brush-check-light', 40, 596 + (1 - a) * 30, 40, a=a)
        text(c, 'Withdrawal sent', 96, 620 + (1 - a) * 30, 20, 'xbold', WHITE, a)
        text(c, 'On its way to your bank.', 96, 648 + (1 - a) * 30, 15, 'regular', SOFT, a)
    bottom_nav(c)

# ---------------- partner app (light) ----------------
P_LINE = (0.92, 0.92, 0.92)
P_SOFT = (0.96, 0.96, 0.96)

def partner_header(c, title):
    status_bar(c, False)
    img(c, 'wordmark-dark', 20, 60, 84)
    text(c, 'Partners', 110, 78, 15, 'bold', MUTED)
    text(c, title, 20, 136, 28, 'xbold', INK)

GOALS = [('Sign-ups', 'pf-web'), ('Installs', 'pf-playstore'), ('Sales', 'pf-appstore')]

def setup_screen(c, t, pick=0, pick_p=1.0, price_p=1.0, budget_p=1.0, press=0.0, goal_word='sign-up'):
    col(c, WHITE); c.paint()
    partner_header(c, 'New campaign')
    text(c, 'What do you want?', 20, 182, 15, 'bold', MUTED)
    for i, (lab, ic) in enumerate(GOALS):
        x = 20 + i * 120; y = 198
        sel = (i == pick) and pick_p > 0
        fill_rr(c, x, y, 110, 112, 20, P_SOFT)
        if sel:
            stroke_rr(c, x, y, 110, 112, 20, INK, 2.5 * eo(pick_p) + .01)
            circle(c, x + 92, y + 18, 9 * eo(pick_p), INK)
        img(c, ic, x + 55, y + 46, 34, center=True)
        text(c, lab, x + 55, y + 92, 15, 'bold', INK, align='center')
    # price
    text(c, f'You pay per {goal_word}', 20, 352, 15, 'bold', MUTED)
    stroke_rr(c, 20, 366, 350, 64, 18, INK if price_p > 0 and price_p < 1 else P_LINE, 2)
    s = '₦300'[:1 + int(round(3 * clamp(price_p)))]
    w_ = text(c, s, 40, 409, 28, 'xbold', INK)
    if 0 < price_p < 1 and int(t * 2) % 2 == 0: fill_rr(c, 44 + w_, 384, 2.5, 30, 1, INK)
    text(c, 'Budget', 20, 470, 15, 'bold', MUTED)
    stroke_rr(c, 20, 484, 350, 64, 18, P_LINE, 2)
    b = int(45000 * eo(clamp(budget_p)))
    text(c, f'₦{b:,}' if budget_p > 0 else '₦', 40, 527, 28, 'xbold', INK if budget_p > 0 else MUTED)
    fill_rr(c, 20, 578, 350, 78, 18, P_SOFT)
    img(c, 'brush-check-dark', 36, 598, 26)
    text(c, 'You pay only for results', 74, 612, 15, 'bold', INK)
    text(c, 'that we have checked.', 74, 634, 15, 'regular', MUTED)
    fill_rr(c, 20, 700, 350, 62, 31, INK, 1 - .25 * press)
    text(c, 'Start campaign', 195, 738, 19, 'bold', WHITE, align='center')

ROWS = [('AO', 'New sign-up', '2 min ago'), ('KE', 'New sign-up', '5 min ago'), ('TM', 'New sign-up', '9 min ago'),
        ('BI', 'New sign-up', '12 min ago'), ('CN', 'New sign-up', '15 min ago')]

def result_row(c, y, row, state, p=1.0):
    ini, lab, when = row
    fill_rr(c, 20, y, 350, 70, 18, P_SOFT)
    circle(c, 52, y + 35, 18, (0.86, 0.86, 0.86))
    text(c, ini, 52, y + 41, 13, 'bold', INK, align='center')
    text(c, lab, 82, y + 31, 16, 'bold', INK)
    text(c, when, 82, y + 52, 13, 'regular', MUTED)
    if state == 'checking':
        fill_rr(c, 252, y + 20, 102, 30, 15, (0.90, 0.90, 0.90))
        text(c, 'Checking', 303, y + 40, 13.5, 'bold', MUTED, align='center')
    elif state == 'confirmed':
        a = eo(p)
        fill_rr(c, 248, y + 20, 108, 30, 15, INK, a)
        img(c, 'brush-check-light', 258, y + 27, 16, a=a)
        text(c, 'Confirmed', 312, y + 40, 13.5, 'bold', WHITE, a, align='center')
    elif state == 'no':
        fill_rr(c, 244, y + 20, 112, 30, 15, (0.98, 0.90, 0.90))
        text(c, 'Not counted', 300, y + 40, 13.5, 'bold', (0.75, 0.2, 0.2), align='center')

def results_screen(c, t, count_p=1.0, states=None, pay=True, title='Pocketly sign-ups'):
    col(c, WHITE); c.paint()
    partner_header(c, title)
    n = int(round(48 * eo(clamp(count_p))))
    fill_rr(c, 20, 164, 350, 190, 24, INK)
    text(c, 'Checked sign-ups', 40, 202, 15, 'bold', (0.7, 0.7, 0.7))
    text(c, f'{n}', 40, 280, 72, 'black', WHITE)
    # bars
    for i in range(7):
        hh = [30, 44, 38, 60, 72, 66, 90][i] * eo(clamp(count_p * 1.2 - i * .05))
        fill_rr(c, 210 + i * 21, 320 - hh, 13, hh, 4, WHITE, .35 + .09 * i)
    if pay:
        text(c, f'You pay ₦{n * 300:,}', 40, 330, 15, 'bold', (0.7, 0.7, 0.7))
    text(c, 'Latest results', 20, 394, 15, 'bold', MUTED)
    states = states or ['confirmed'] * 5
    for i, row in enumerate(ROWS):
        st = states[i]
        if isinstance(st, tuple): result_row(c, 410 + i * 82, row, st[0], st[1])
        else: result_row(c, 410 + i * 82, row, st)

# ---------------- hunt (vault) ----------------
TIERS = ['CREW', 'STREAK', 'BOUNTY HOUSE', 'THE WORK', 'SOCIALS', 'PARTNER']

def hunt_title(c, cx, y, size, rgb=WHITE, a=1.0):
    text(c, 'DIRTY DECEMBER', cx, y - size * 0.95, size * .26, 'black', rgb, a, align='center', spacing=size * .03)
    w_ = text(c, 'HUNT', cx, y, size, 'black', rgb, a, align='center', spacing=size * .04)
    # drips
    x0 = cx - w_ / 2
    for k, (dx, ln) in enumerate([(.08, .22), (.27, .34), (.46, .18), (.63, .3), (.82, .24), (.93, .14)]):
        x = x0 + w_ * dx; L = size * ln
        fill_rr(c, x - size * .035, y - size * .05, size * .07, L, size * .035, rgb, a)
        circle(c, x, y - size * .05 + L, size * .05, rgb, a)

def vault_door(c, cx, cy, R, t, unlocked=0, spin=0.0, glow=0.0, label_rgb=INK, open_p=0.0, prize=None):
    """Draw the round vault door (design A). unlocked: number of tiers lit (0-6, may be float).
    open_p: 0 closed .. 1 swung open (hinge on the left)."""
    # frame
    circle(c, cx, cy, R * 1.04, (0.13, 0.13, 0.13))
    circle(c, cx, cy, R * 0.99, (0.07, 0.07, 0.07))
    for i in range(28):
        a = i / 28 * 2 * math.pi
        circle(c, cx + math.cos(a) * R * 1.015, cy + math.sin(a) * R * 1.015, R * .012, (0.3, 0.3, 0.3))
    # light behind door
    if open_p > 0 or glow > 0:
        gl = max(open_p, glow * .3)
        g = cairo.RadialGradient(cx, cy, 0, cx, cy, R * .98)
        g.add_color_stop_rgba(0, 1.0, .85, .45, gl)
        g.add_color_stop_rgba(.7, .93, .62, .18, gl * .95)
        g.add_color_stop_rgba(1, .45, .28, .05, gl * .8)
        c.new_sub_path(); c.arc(cx, cy, R * .98, 0, 2 * math.pi); c.set_source(g); c.fill()
        if open_p > .2:
            # rays
            c.save(); c.new_sub_path(); c.arc(cx, cy, R * .98, 0, 2 * math.pi); c.clip()
            for i in range(24):
                a = i / 24 * 2 * math.pi + t * .15
                c.move_to(cx, cy); c.arc(cx, cy, R, a, a + .06); c.close_path()
                col(c, (1, .95, .8), .12 * open_p); c.fill()
            c.restore()
        if prize and open_p > .45:
            pa = eo(prog(open_p, .45, 1))
            circle(c, cx, cy, R * .30 * (0.6 + .4 * pa), (0.04, 0.04, 0.04), pa)
            c.new_sub_path(); c.arc(cx, cy, R * .30 * (0.6 + .4 * pa), 0, 2 * math.pi)
            col(c, (0.95, 0.85, 0.6), pa); c.set_line_width(R * .02); c.stroke()
            img(c, 'b-light', cx, cy, R * .32 * (0.6 + .4 * pa), a=pa, center=True)
    # door disc (swings around left hinge: scale x)
    sx = math.cos(open_p * math.pi * .48)
    if sx < 0.02: return
    c.save()
    hinge = cx - R * .9
    c.translate(hinge, cy); c.scale(sx, 1); c.translate(-hinge, -cy)
    c.translate(-open_p * R * .35, 0)
    circle(c, cx, cy, R * .9, (0.09, 0.09, 0.09))
    for k in range(10):
        c.new_sub_path(); c.arc(cx, cy, R * (.66 + k * .024), 0, 2 * math.pi)
        col(c, (0.16, 0.16, 0.16)); c.set_line_width(1.2); c.stroke()
    # cream ring with tiers
    ro, ri = R * .64, R * .44
    for i in range(6):
        a0 = -math.pi / 2 + (i - .5) * math.pi / 3 + spin
        a1 = a0 + math.pi / 3
        c.new_sub_path(); c.arc(cx, cy, ro, a0 + .012, a1 - .012); c.arc_negative(cx, cy, ri, a1 - .012, a0 + .012); c.close_path()
        lit = clamp(unlocked - i)
        if lit > 0:
            mix = tuple(lerp(CREAM[j], GREEN[j], eo(lit)) for j in range(3))
            col(c, mix)
        else: col(c, CREAM)
        c.fill()
        # label
        am = (a0 + a1) / 2
        rm = (ro + ri) / 2
        c.save(); c.translate(cx + math.cos(am) * rm, cy + math.sin(am) * rm)
        rot = am + math.pi / 2
        if math.sin(am) > 0.2: rot += math.pi
        c.rotate(rot)
        lab = ('✓ ' if lit >= 1 else '') + TIERS[i]
        size = R * .062
        text(c, lab, 0, size * .35, size, 'black', WHITE if lit >= .5 else label_rgb, align='center', spacing=size * .05)
        c.restore()
    # inner
    circle(c, cx, cy, ri * .98, (0.1, 0.1, 0.1))
    for i in range(6):
        a = -math.pi / 2 + i * math.pi / 3 + spin * 2
        bx, by = cx + math.cos(a) * ri * .7, cy + math.sin(a) * ri * .7
        c.move_to(cx, cy); c.line_to(bx, by); col(c, (0.24, 0.24, 0.24)); c.set_line_width(R * .045); c.stroke()
        circle(c, bx, by, R * .07, (0.93, 0.88, 0.75))
        circle(c, bx, by, R * .038, GOLD)
    circle(c, cx, cy, R * .1, (0.2, 0.2, 0.2))
    circle(c, cx, cy, R * .05, (0.05, 0.05, 0.05))
    c.restore()

def code_screen(c, t, typed='', target='SNOWB4LL', right_p=0.0, unlocked=0, key_hit=None):
    col(c, (0.06, 0.06, 0.06)); c.paint()
    status_bar(c, True)
    fill_rr(c, 18, 52, 62, 30, 15, (0.16, 0.16, 0.16)); text(c, 'Back', 49, 72, 13, 'bold', WHITE, align='center')
    fill_rr(c, 312, 52, 62, 30, 15, (0.16, 0.16, 0.16)); text(c, 'Rules', 343, 72, 13, 'bold', WHITE, align='center')
    hunt_title(c, 195, 150, 54)
    vault_door(c, 195, 330, 140, t, unlocked=unlocked, label_rgb=INK)
    # entry
    y = 500
    ok = right_p > 0
    a = eo(right_p)
    fill_rr(c, 24, y, 342, 64, 16, (0.10, 0.10, 0.10))
    stroke_rr(c, 24, y, 342, 64, 16, GREEN if ok else (0.35, 0.35, 0.35), 2.5 if ok else 1.5)
    if ok:
        fill_rr(c, 24, y, 342, 64, 16, GREEN, .14 * a)
        circle(c, 48, y + 32, 6, GREEN)
    s = typed if typed else 'Enter a code'
    text(c, s, 195, y + 41, 22 if typed else 17, 'black' if typed else 'bold',
         GREEN if ok else (WHITE if typed else SOFT), align='center', spacing=4 if typed else 0)
    if ok: text(c, 'Right code. Tier unlocked.', 195, y + 92, 14, 'bold', GREEN, a, align='center')
    # keyboard
    rows = ['QWERTYUIOP', 'ASDFGHJKL', 'ZXCVBNM']
    ky = 640
    for ri_, row in enumerate(rows):
        n = len(row); kw = 32; gap = 5
        x0 = 195 - (n * kw + (n - 1) * gap) / 2
        for j, ch in enumerate(row):
            hit = key_hit == ch
            fill_rr(c, x0 + j * (kw + gap), ky + ri_ * 48, kw, 40, 7, (0.35, 0.35, 0.35) if hit else (0.17, 0.17, 0.17))
            text(c, ch, x0 + j * (kw + gap) + kw / 2, ky + ri_ * 48 + 26, 14, 'bold', (0.8, 0.8, 0.8), align='center')
    fill_rr(c, 30, 790, 160, 40, 10, (0.17, 0.17, 0.17)); text(c, 'DELETE', 110, 815, 13, 'bold', SOFT, align='center')
    fill_rr(c, 200, 790, 160, 40, 10, CREAM); text(c, 'ENTER', 280, 815, 13, 'bold', INK, align='center')

def prize_screen(c, t, open_p, share_p=0.0, press=0.0):
    col(c, (0.06, 0.06, 0.06)); c.paint()
    status_bar(c, True)
    hunt_title(c, 195, 150, 54)
    vault_door(c, 195, 360, 165, t, unlocked=6, open_p=open_p, prize=True)
    if share_p > 0:
        a = eo(share_p)
        text(c, 'You opened the vault.', 195, 598 + (1 - a) * 20, 25, 'xbold', WHITE, a, align='center')
        text(c, 'Your prize is waiting.', 195, 630 + (1 - a) * 20, 16, 'regular', SOFT, a, align='center')
        fill_rr(c, 30, 700, 330, 60, 30, CREAM, a * (1 - .25 * press))
        text(c, 'Share to claim', 195, 737, 19, 'bold', INK, a, align='center')
