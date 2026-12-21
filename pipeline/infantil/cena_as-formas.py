"""Clipe 8: As Formas (círculo, quadrado, triângulo e retângulo).
Uso: python3 cena_as-formas.py sheet t1,t2,...|still t|render out.mp4 t0 t1
Música cortada com ffmpeg -ss 23.5 (introdução de 26 s) + fade-in; palavras já deslocadas -23.5 s em words.json.
"""
import sys, json, math
from bia_lib import *
import bia_lib
_card = bia_lib.card
def card(ctx, x, y, w, h, label, size=80, bg='#FFFFFF', fg='#1B4332', a=1.0, s=1.0):
    if s > 0.01 and a > 0.01:
        _card(ctx, x, y, w, h, label, size, bg, fg, a, s)

words = json.load(open('words.json'))['words']
MUSIC_DUR = 70.54
FECHO_T0 = MUSIC_DUR + 0.3
fecho = json.load(open('fecho_words.json'))
for w in fecho:
    w['start'] += FECHO_T0; w['end'] += FECHO_T0
lines = load_lines(words) + load_lines(fecho)
DUR = FECHO_T0 + 4.4
BS = 1.45
BEAT = 60 / 112
LINE = '#1B4332'

def W_(word, n=1):
    c = 0
    for w in words:
        if w['text'].strip(' .,!?').lower() == word.lower():
            c += 1
            if c == n:
                return w['start']
    raise KeyError((word, n))

def dance(t, amp=0.10):
    return amp * math.sin(2 * math.pi * t / (2 * BEAT)), 18 * abs(math.sin(math.pi * t / BEAT))

def win(t, t0, t1, fin=0.3, fout=0.3):
    if t < t0 or t > t1:
        return 0.0
    return clamp((t - t0) / fin) * clamp((t1 - t) / fout)

def grp(ctx, x, y, s, a):
    if s <= 0.01 or a <= 0.01:
        return False
    ctx.save(); ctx.translate(x, y); ctx.scale(s, s); ctx.push_group()
    return True

def endg(ctx, a):
    ctx.pop_group_to_source(); ctx.paint_with_alpha(a); ctx.restore()

# ---------- formas com carinha (desenhos próprios) ----------
COL = {'circ': '#FF5C5C', 'quad': '#4FA9F5', 'tri': '#FFD93D', 'ret': '#9B6BFF'}
NAME = {'circ': 'CÍRCULO', 'quad': 'QUADRADO', 'tri': 'TRIÂNGULO', 'ret': 'RETÂNGULO'}

def shape_path(ctx, kind, size):
    h = size / 2
    if kind == 'circ':
        ctx.arc(0, 0, h, 0, 2 * math.pi)
    elif kind == 'quad':
        ctx.rectangle(-h, -h, size, size)
    elif kind == 'tri':
        s = size * 1.15; th = s * math.sqrt(3) / 2
        ctx.move_to(0, -th * 2 / 3); ctx.line_to(s / 2, th / 3); ctx.line_to(-s / 2, th / 3); ctx.close_path()
    elif kind == 'ret':
        w, hh = size * 0.62, size * 1.12
        ctx.rectangle(-w / 2, -hh / 2, w, hh)

def face(ctx, t, size, dy=0.0):
    e = size * 0.11; r = max(size * 0.045, 4)
    blink = 0.15 if (t % 3.1) < 0.12 else 1.0
    for dx in (-e, e):
        ctx.save(); ctx.translate(dx, dy - size * 0.05); ctx.scale(1, blink)
        ctx.arc(0, 0, r, 0, 2 * math.pi); ctx.restore()
        ctx.set_source_rgba(*hexc(LINE)); ctx.fill()
    ctx.arc(0, dy + size * 0.03, size * 0.09, 0.15 * math.pi, 0.85 * math.pi)
    ctx.set_source_rgba(*hexc(LINE)); ctx.set_line_width(max(size * 0.025, 3)); ctx.stroke()
    for dx in (-e * 1.7, e * 1.7):
        ctx.arc(dx, dy + size * 0.04, size * 0.04, 0, 2 * math.pi)
        ctx.set_source_rgba(1, 0.5, 0.6, 0.6); ctx.fill()

def shape(ctx, kind, x, y, size, a=1.0, s=1.0, t=0.0, col=None, wob=True):
    rot = 0.08 * math.sin(t * 3 + x * 0.01) if wob else 0.0
    if not grp(ctx, x, y, s, a):
        return
    ctx.rotate(rot)
    shape_path(ctx, kind, size)
    fill_stroke(ctx, col or COL[kind], LINE, max(size * 0.035, 5))
    face(ctx, t, size, size * 0.12 if kind == 'tri' else 0.0)
    endg(ctx, a)

def num_bubble(ctx, x, y, n, a, s, col='#FF9F43'):
    if not grp(ctx, x, y, s, a):
        return
    ctx.arc(0, 0, 34, 0, 2 * math.pi); fill_stroke(ctx, col, LINE, 5)
    text(ctx, str(n), 0, 2, 44, '#FFFFFF', None)
    endg(ctx, a)

def sides_square(ctx, t, x, y, size, t0, a):
    h = size / 2 + 50
    for i, (dx, dy) in enumerate([(0, -h), (h, 0), (0, h), (-h, 0)]):
        num_bubble(ctx, x + dx, y + dy, i + 1, a, pop(t, t0 + i * 0.3, 0.3))

def sides_triangle(ctx, t, x, y, size, t0, a):
    s = size * 1.15; th = s * math.sqrt(3) / 2
    pts = [(0, -th * 2 / 3), (s / 2, th / 3), (-s / 2, th / 3)]
    for i in range(3):
        (x0, y0), (x1, y1) = pts[i], pts[(i + 1) % 3]
        mx, my = (x0 + x1) / 2, (y0 + y1) / 2
        d = math.hypot(mx, my) or 1
        num_bubble(ctx, x + mx + mx / d * 50, y + my + my / d * 50, i + 1, a, pop(t, t0 + i * 0.3, 0.3))

def long_sides(ctx, t, x, y, size, t0, a):
    """destaca os dois lados compridos do retângulo."""
    w, hh = size * 0.62, size * 1.12
    k = clamp((t - t0) / 0.5)
    if k <= 0 or a <= 0:
        return
    for dx in (-w / 2, w / 2):
        ctx.move_to(x + dx, y - hh / 2 * k); ctx.line_to(x + dx, y + hh / 2 * k)
        ctx.set_source_rgba(*hexc('#FF9F43', a)); ctx.set_line_width(18); ctx.stroke()

# ---------- objetos ----------
def ball(ctx, x, y, s, a, t):
    if not grp(ctx, x, y - 30 * abs(math.sin(t * 4)), s, a):
        return
    ctx.rotate(t * 2)
    ctx.arc(0, 0, 80, 0, 2 * math.pi); fill_stroke(ctx, '#FFFFFF', LINE, 6)
    for k, c in enumerate(['#FF5C5C', '#4FA9F5', '#FFD93D']):
        ctx.move_to(0, 0); ctx.arc(0, 0, 80, k * 2 * math.pi / 3, k * 2 * math.pi / 3 + math.pi / 3); ctx.close_path()
        ctx.set_source_rgba(*hexc(c)); ctx.fill()
    ctx.arc(0, 0, 80, 0, 2 * math.pi); ctx.set_source_rgba(*hexc(LINE)); ctx.set_line_width(6); ctx.stroke()
    endg(ctx, a)

def dice(ctx, x, y, s, a, t):
    if not grp(ctx, x, y, s, a):
        return
    ctx.rotate(0.1 * math.sin(t * 3))
    rrect(ctx, -85, -85, 170, 170, 26); fill_stroke(ctx, '#FFFFFF', LINE, 7)
    for dx, dy in [(-45, -45), (45, -45), (0, 0), (-45, 45), (45, 45)]:
        ctx.arc(dx, dy, 15, 0, 2 * math.pi); ctx.set_source_rgba(*hexc('#E53935')); ctx.fill()
    endg(ctx, a)

def house(ctx, x, y, s, a, t, glow=0.0, door_glow=0.0):
    if not grp(ctx, x, y, s, a):
        return
    ctx.rectangle(-110, -20, 220, 190); fill_stroke(ctx, '#FFE0B2', LINE, 6)
    # telhado triangular
    ctx.move_to(0, -150); ctx.line_to(140, -20); ctx.line_to(-140, -20); ctx.close_path()
    fill_stroke(ctx, '#FFD93D' if glow > 0 else '#E57373', LINE, 6)
    if glow > 0:
        ctx.move_to(0, -150); ctx.line_to(140, -20); ctx.line_to(-140, -20); ctx.close_path()
        ctx.set_source_rgba(1, 0.6, 0.1, 0.9 * glow); ctx.set_line_width(14); ctx.stroke()
    # porta retangular
    ctx.rectangle(-30, 60, 60, 110); fill_stroke(ctx, '#9B6BFF' if door_glow > 0 else '#8D5A3C', LINE, 5)
    # janela
    ctx.rectangle(45, 20, 45, 45); fill_stroke(ctx, '#BDE6FF', LINE, 4)
    endg(ctx, a)

def door(ctx, x, y, s, a, t):
    if not grp(ctx, x, y, s, a):
        return
    ctx.rectangle(-75, -135, 150, 270); fill_stroke(ctx, '#8D5A3C', LINE, 7)
    for yy in (-100, 10):
        ctx.rectangle(-50, yy, 100, 90); ctx.set_source_rgba(*hexc('#6E4329')); ctx.set_line_width(5); ctx.stroke()
    ctx.arc(48, 10, 10, 0, 2 * math.pi); fill_stroke(ctx, '#FFD93D', LINE, 3)
    endg(ctx, a)

def big_text(ctx, t, t0, t1, s_, x, y, size, col='#FFD93D'):
    a = win(t, t0, t1)
    if a <= 0:
        return
    sc = pop(t, t0, 0.35)
    if grp(ctx, x, y, max(sc, .01), a):
        text(ctx, s_, 0, 0, size, col, '#1B4332', 14)
        endg(ctx, a)

KINDS = ['circ', 'quad', 'tri', 'ret']
ROW_X = [150, 400, 680, 930]
ROW_Y = 320

def row(ctx, t, a, times, bounce=None):
    for k, kind in enumerate(KINDS):
        if times[k] is None:
            continue
        s = pop(t, times[k] - 0.1, 0.35)
        yy = ROW_Y
        if bounce is not None and t >= bounce:
            yy -= 25 * abs(math.sin((t - bounce) * 5 + k))
        shape(ctx, kind, ROW_X[k], yy, 150, a, s, t)
        card(ctx, ROW_X[k], ROW_Y + 118, 240, 56, NAME[kind], 34, COL[kind], '#FFFFFF', a, s)

def chorus(ctx, t, k):
    f0 = W_('formas', 1 + 4 * (k - 1))
    end = W_('brincar', k) + 1.1
    a = win(t, f0 - 0.3, end)
    if a <= 0:
        return
    tc = W_('círculo', 1 + k)
    big_text(ctx, t, f0 - 0.3, tc - 0.3, 'FORMAS!', 470, 300, 130); tq = W_('quadrado', 1 + k)
    tt = W_('triângulo', 1 if k == 1 else 3); tr = W_('retângulo', 1 if k == 1 else 3)
    if t >= tc - 0.4:
        row(ctx, t, win(t, tc - 0.4, end), [tc, tq, tt, tr if t >= tr - 0.2 else None], bounce=W_('formas', 3 + 4 * (k - 1)))
    if t >= tr - 0.1:
        for i, (sx, sy) in enumerate([(110, 620), (220, 760), (860, 760), (970, 620)]):
            star(ctx, sx, sy, 34 * pop(t, tr + i * 0.12, 0.3), '#FFD93D', a, rot=t * 2 + i)

def verse_item(ctx, t, kind, t0, t1):
    a = win(t, t0 - 0.3, t1)
    if a <= 0:
        return 0.0
    shape(ctx, kind, 195, 330, 200, a, pop(t, t0 - 0.3, 0.4), t)
    card(ctx, 540, 175, 440, 100, NAME[kind], 66, COL[kind], '#FFFFFF', a, pop(t, t0 - 0.2, 0.3))
    return a

def draw_frame(ctx, t):
    sky(ctx, t)
    clouds(ctx, t)
    X = 540
    mouth = singing(t, lines)
    sw, bo = dance(t) if t >= 2.3 else dance(t, 0.05)
    ground(ctx, t)

    if t < 2.3:  # abertura
        bia(ctx, X, GROUND, t, BS, 1.0, *dance(t, 0.06), wave=abs(math.sin(t * 4)))
        a = pop(t, 0.2, 0.6)
        ctx.save(); ctx.translate(540, 300); ctx.scale(max(a, 0.01), max(a, 0.01))
        text(ctx, 'As Formas', 0, -20, 140, '#FFFFFF', '#1B4332', 16)
        ctx.restore()
        for i, kind in enumerate(KINDS):
            shape(ctx, kind, [150, 390, 690, 930][i], 470, 120, 1.0, pop(t, 0.5 + i * 0.2, 0.35), t)
        caption(ctx, t, lines); watermark(ctx)
        return

    bia(ctx, X, GROUND, t, BS, 1.0, sw, bo, mouth, wave=abs(math.sin(t * 4)) if t > FECHO_T0 else 0)

    # ---------- estrofe 1 ----------
    tC, tQ, tF = W_('círculo', 1), W_('quadrado', 1), W_('formas', 1)
    a = verse_item(ctx, t, 'circ', tC, tQ - 0.2)
    if a > 0 and t >= W_('bola') - 0.3:
        ball(ctx, 900, 340, 1.0 * pop(t, W_('bola') - 0.2, 0.35), a, t)
    if a > 0 and t >= W_('sol', 1) - 0.3:
        sun(ctx, 560, 340, 75 * pop(t, W_('sol', 1) - 0.2, 0.35), t, a)
    a = verse_item(ctx, t, 'quad', tQ, tF - 0.3)
    if a > 0:
        sides_square(ctx, t, 195, 330, 200, W_('quatro') - 0.1, a)
        if t >= W_('dado') - 0.8:
            dice(ctx, 900, 350, 0.95 * pop(t, W_('dado') - 0.6, 0.35), a, t)

    chorus(ctx, t, 1)

    # ---------- estrofe 2 ----------
    tT, tR = W_('triângulo', 2), W_('retângulo', 2)
    a = verse_item(ctx, t, 'tri', tT, tR - 0.2)
    if a > 0:
        sides_triangle(ctx, t, 195, 330, 200, W_('três') - 0.1, a)
        tH = W_('telhado')
        if t >= tH - 0.5:
            house(ctx, 905, 345, 0.82 * pop(t, tH - 0.4, 0.35), a, t, glow=clamp((t - tH) / 0.4))
    a = verse_item(ctx, t, 'ret', tR, W_('formas', 5) - 0.3)
    if a > 0:
        tP = W_('porta')
        if t >= tP - 0.4:
            door(ctx, 905, 360, 0.85 * pop(t, tP - 0.3, 0.35), a, t)
        long_sides(ctx, t, 195, 330, 200, W_('dois') - 0.1, a)
        if t >= W_('compridinhos') - 0.2:
            card(ctx, 195, 520, 330, 66, '2 lados compridos', 34, '#FF9F43', '#FFFFFF', a,
                 pop(t, W_('compridinhos') - 0.2, 0.3))

    chorus(ctx, t, 2)

    # ---------- final ----------
    tv = [W_('círculo', 4), W_('quadrado', 4), W_('triângulo', 4), W_('retângulo', 4)]
    a = win(t, tv[0] - 0.3, FECHO_T0 + 0.3)
    if a > 0:
        row(ctx, t, a, tv, bounce=W_('agora'))

    confetti(ctx, t, W_('agora'), DUR)
    if t >= FECHO_T0 + 0.4:
        s = pop(t, FECHO_T0 + 0.4, 0.5) * (1 + 0.05 * math.sin(t * 6))
        badge(ctx, 540, 300, s, '+1%')
        star(ctx, 300, 220, 45 * s, rot=t); star(ctx, 790, 180, 35 * s, rot=-t)
    caption(ctx, t, lines)
    watermark(ctx)

if __name__ == '__main__':
    mode = sys.argv[1]
    if mode == 'sheet':
        times = [float(x) for x in sys.argv[2].split(',')]
        sheet(draw_frame, times, '/tmp/sheet.png')
    elif mode == 'still':
        still(draw_frame, float(sys.argv[2]), '/tmp/still.png')
    elif mode == 'render':
        render(draw_frame, DUR, sys.argv[2], float(sys.argv[3]), float(sys.argv[4]))
    print('ok', DUR)
