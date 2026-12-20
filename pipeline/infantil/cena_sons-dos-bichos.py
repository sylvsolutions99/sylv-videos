"""Clipe 7: Os Sons dos Bichos (vaca muuu, cachorro au au, gato miau, pato quá quá, galo cocoricó).
Uso: python3 cena_sons-dos-bichos.py sheet t1,t2,...|still t|render out.mp4 t0 t1
A música veio sem a 2ª metade da estrofe 1 (cachorro) e com 20 s instrumentais no lugar: cortado
4,20-22,98 s (48 batidas, crossfade 0,3 s) e fade-out no fim; palavras já deslocadas -18,78 s em words.json.
O cachorro aparece no intervalo instrumental logo depois da vaca e no "quiz" instrumental do meio.
"""
import sys, json, math
from bia_lib import *
import bia_lib
_card = bia_lib.card
def card(ctx, x, y, w, h, label, size=80, bg='#FFFFFF', fg='#1B4332', a=1.0, s=1.0):
    if s > 0.01 and a > 0.01:
        _card(ctx, x, y, w, h, label, size, bg, fg, a, s)

words = json.load(open('words.json'))['words']
MUSIC_DUR = 62.06
FECHO_T0 = MUSIC_DUR + 0.3
fecho = json.load(open('fecho_words.json'))
for w in fecho:
    w['start'] += FECHO_T0; w['end'] += FECHO_T0
lines = load_lines(words) + load_lines(fecho)
DUR = FECHO_T0 + 4.4
BS = 1.45
BEAT = 0.3913 * 2
LINE = '#1B4332'

def W_(word, n=1):
    c = 0
    for w in words:
        if w['text'].strip(' .,!?:').lower() == word.lower():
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

def ell(ctx, x, y, rx, ry):
    ctx.save(); ctx.translate(x, y); ctx.scale(rx, ry); ctx.arc(0, 0, 1, 0, 2 * math.pi); ctx.restore()

def eyes(ctx, dx, y, r=11, t=0.0):
    closed = (t % 3.1) < 0.12
    for sx in (-dx, dx):
        if closed:
            ctx.move_to(sx - r, y); ctx.line_to(sx + r, y)
            ctx.set_source_rgba(*hexc('#2B1A10')); ctx.set_line_width(5); ctx.stroke()
        else:
            ctx.arc(sx, y, r, 0, 2 * math.pi); ctx.set_source_rgba(*hexc('#2B1A10')); ctx.fill()
            ctx.arc(sx + r * 0.35, y - r * 0.4, r * 0.35, 0, 2 * math.pi); ctx.set_source_rgba(1, 1, 1, 1); ctx.fill()

def cheeks(ctx, dx, y):
    for sx in (-dx, dx):
        ell(ctx, sx, y, 12, 8); ctx.set_source_rgba(*hexc('#FF8FA3', 0.7)); ctx.fill()

# ---------- cabeças dos bichos (desenhos próprios, frontais, ~140 px) ----------
def cow(ctx, t=0.0):
    for sx in (-1, 1):  # chifres
        ctx.move_to(sx * 35, -55); ctx.curve_to(sx * 45, -85, sx * 60, -90, sx * 62, -100)
        ctx.curve_to(sx * 72, -85, sx * 62, -60, sx * 50, -48); ctx.close_path()
        fill_stroke(ctx, '#FFF3D6', LINE, 4)
    for sx in (-1, 1):  # orelhas
        ctx.save(); ctx.translate(sx * 72, -30); ctx.rotate(sx * 0.35)
        ell(ctx, 0, 0, 30, 15); fill_stroke(ctx, '#FFFFFF', LINE, 5)
        ell(ctx, 0, 0, 18, 7); ctx.set_source_rgba(*hexc('#FFB3C1')); ctx.fill()
        ctx.restore()
    ell(ctx, 0, -5, 58, 65); fill_stroke(ctx, '#FFFFFF', LINE, 6)
    ell(ctx, -26, -38, 20, 16); ctx.set_source_rgba(*hexc('#2B2B2B')); ctx.fill()
    eyes(ctx, 22, -18, 9, t)
    ell(ctx, 0, 35, 50, 30); fill_stroke(ctx, '#FFB3C1', LINE, 5)
    for sx in (-1, 1):
        ell(ctx, sx * 17, 32, 6, 9); ctx.set_source_rgba(*hexc('#C2185B')); ctx.fill()

def dog(ctx, t=0.0):
    ell(ctx, 0, 0, 62, 60); fill_stroke(ctx, '#C98B4F', LINE, 6)
    for sx in (-1, 1):  # orelhas caídas
        ctx.save(); ctx.translate(sx * 58, -10); ctx.rotate(sx * (0.25 + 0.08 * math.sin(t * 6)))
        ell(ctx, 0, 25, 20, 42); fill_stroke(ctx, '#7A4A25', LINE, 5)
        ctx.restore()
    ell(ctx, 22, -22, 18, 16); ctx.set_source_rgba(*hexc('#F1D2A8')); ctx.fill()
    eyes(ctx, 22, -18, 10, t)
    ell(ctx, 0, 25, 34, 24); fill_stroke(ctx, '#F1D2A8', LINE, 4)
    ell(ctx, 0, 12, 14, 10); ctx.set_source_rgba(*hexc('#2B1A10')); ctx.fill()
    ctx.move_to(-10, 40); ctx.curve_to(-10, 62 + 3 * math.sin(t * 9), 10, 62 + 3 * math.sin(t * 9), 10, 40)
    ctx.close_path(); fill_stroke(ctx, '#FF7E9D', '#C2185B', 3)

def cat(ctx, t=0.0):
    for sx in (-1, 1):
        ctx.move_to(sx * 20, -50); ctx.line_to(sx * 58, -90); ctx.line_to(sx * 58, -25); ctx.close_path()
        fill_stroke(ctx, '#FFA94D', LINE, 5)
        ctx.move_to(sx * 32, -48); ctx.line_to(sx * 52, -72); ctx.line_to(sx * 52, -38); ctx.close_path()
        ctx.set_source_rgba(*hexc('#FFB3C1')); ctx.fill()
    ell(ctx, 0, 0, 65, 55); fill_stroke(ctx, '#FFA94D', LINE, 6)
    for k in (-1, 0, 1):  # listras
        ctx.move_to(k * 16, -54); ctx.line_to(k * 12, -34)
        ctx.set_source_rgba(*hexc('#E07B1A')); ctx.set_line_width(6); ctx.stroke()
    eyes(ctx, 25, -10, 10, t)
    ctx.move_to(-8, 12); ctx.line_to(8, 12); ctx.line_to(0, 21); ctx.close_path()
    ctx.set_source_rgba(*hexc('#FF7E9D')); ctx.fill()
    ctx.move_to(0, 21); ctx.curve_to(-4, 32, -16, 32, -18, 24)
    ctx.move_to(0, 21); ctx.curve_to(4, 32, 16, 32, 18, 24)
    ctx.set_source_rgba(*hexc(LINE)); ctx.set_line_width(4); ctx.stroke()
    for sx in (-1, 1):
        for dy in (-6, 6):
            ctx.move_to(sx * 30, 18 + dy); ctx.line_to(sx * 80, 12 + dy * 2.2)
            ctx.set_source_rgba(*hexc(LINE)); ctx.set_line_width(3); ctx.stroke()
    cheeks(ctx, 42, 14)

def duck(ctx, t=0.0):
    ctx.move_to(0, -62); ctx.curve_to(-10, -85, 8, -92, 12, -78)
    ctx.curve_to(18, -88, 30, -80, 14, -62); ctx.close_path()
    fill_stroke(ctx, '#FFD93D', LINE, 4)
    ell(ctx, 0, 0, 62, 62); fill_stroke(ctx, '#FFE066', LINE, 6)
    eyes(ctx, 24, -18, 10, t)
    op = 4 + 6 * abs(math.sin(t * 7))
    ell(ctx, 0, 22 + op / 2, 42, 12); fill_stroke(ctx, '#FF9F43', LINE, 4)
    ell(ctx, 0, 18 - op / 2, 44, 14); fill_stroke(ctx, '#FFB347', LINE, 4)
    cheeks(ctx, 44, 2)

def rooster(ctx, t=0.0):
    for k, (cx, cy, r) in enumerate([(-22, -62, 18), (0, -72, 22), (22, -62, 18)]):
        ctx.arc(cx, cy, r, 0, 2 * math.pi); fill_stroke(ctx, '#E53935', LINE, 4)
    ell(ctx, 0, 0, 55, 62); fill_stroke(ctx, '#FFFFFF', LINE, 6)
    eyes(ctx, 22, -18, 10, t)
    ctx.move_to(-18, 4); ctx.line_to(18, 4); ctx.line_to(0, 34); ctx.close_path()
    fill_stroke(ctx, '#FFB300', LINE, 4)
    ell(ctx, 0, 48, 12, 16); fill_stroke(ctx, '#E53935', LINE, 4)
    cheeks(ctx, 38, 14)

HEADS = [cow, dog, cat, duck, rooster]
COLS = ['#8D6E63', '#C98B4F', '#FF9F43', '#4FA9F5', '#E53935']
NAMES = ['VACA', 'CACHORRO', 'GATO', 'PATO', 'GALO']
SOUNDS = ['MUUU', 'AU AU', 'MIAU', 'QUÁ QUÁ', 'COCORICÓ']

def icon(ctx, k, x, y, s, a, t, ring=True):
    if not grp(ctx, x, y, s, a):
        return
    if ring:
        ctx.arc(0, 0, 80, 0, 2 * math.pi); fill_stroke(ctx, '#FFFFFF', COLS[k], 8)
        ctx.translate(0, 8); ctx.scale(0.72, 0.72)
    HEADS[k](ctx, t)
    endg(ctx, a)

def bubble(ctx, x, y, label, s, a, size=64, tail=-1, bg='#FFFFFF', fg='#E53935'):
    """Balão de fala; tail = -1 cauda para baixo-esquerda, 1 para baixo-direita."""
    if not grp(ctx, x, y, s, a):
        return
    ctx.select_font_face(FONT, cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD); ctx.set_font_size(size)
    w = ctx.text_extents(label)[2] + 70; h = size + 50
    rrect(ctx, -w / 2, -h / 2, w, h, h / 2)
    ctx.move_to(tail * 20, h / 2 - 4); ctx.line_to(tail * 60, h / 2 + 45); ctx.line_to(tail * 55, h / 2 - 4)
    ctx.set_source_rgba(*hexc(bg)); ctx.fill_preserve(); ctx.set_source_rgba(*hexc(LINE)); ctx.set_line_width(7); ctx.stroke()
    ctx.move_to(tail * 22, h / 2 - 8); ctx.line_to(tail * 53, h / 2 - 8)
    ctx.set_source_rgba(*hexc(bg)); ctx.set_line_width(9); ctx.stroke()
    text(ctx, label, 0, 0, size, fg, None)
    endg(ctx, a)

def barn(ctx, x, y, s, a):
    if not grp(ctx, x, y, s, a):
        return
    ctx.move_to(-120, 0); ctx.line_to(-120, -170); ctx.line_to(0, -260); ctx.line_to(120, -170); ctx.line_to(120, 0)
    ctx.close_path(); fill_stroke(ctx, '#D84343', '#7F1D1D', 7)
    ctx.move_to(-140, -160); ctx.line_to(0, -275); ctx.line_to(140, -160)
    ctx.set_source_rgba(*hexc('#FFFFFF')); ctx.set_line_width(16); ctx.stroke()
    rrect(ctx, -50, -120, 100, 120, 6); fill_stroke(ctx, '#FFFFFF', '#7F1D1D', 6)
    ctx.move_to(-50, -120); ctx.line_to(50, 0); ctx.move_to(50, -120); ctx.line_to(-50, 0)
    ctx.set_source_rgba(*hexc('#D84343')); ctx.set_line_width(8); ctx.stroke()
    endg(ctx, a)

def lake(ctx, x, y, s, a, t):
    if not grp(ctx, x, y, s, a):
        return
    ell(ctx, 0, 0, 180, 55); fill_stroke(ctx, '#4FA9F5', '#1565C0', 6)
    for k in range(3):
        ctx.arc(-70 + k * 70, 0, 22 + 6 * math.sin(t * 3 + k), math.pi * 1.15, math.pi * 1.85)
        ctx.set_source_rgba(1, 1, 1, 0.8); ctx.set_line_width(5); ctx.stroke()
    endg(ctx, a)

def heart(ctx, x, y, s, a, col='#FF5C8A'):
    if not grp(ctx, x, y, s, a):
        return
    ctx.move_to(0, 40); ctx.curve_to(-70, -5, -45, -65, 0, -30); ctx.curve_to(45, -65, 70, -5, 0, 40)
    ctx.close_path(); fill_stroke(ctx, col, LINE, 5)
    endg(ctx, a)

def big_text(ctx, t, t0, t1, s_, x, y, size, col='#FFD93D'):
    a = win(t, t0, t1)
    if a <= 0:
        return
    if grp(ctx, x, y, max(pop(t, t0, 0.35), .01), a):
        text(ctx, s_, 0, 0, size, col, '#1B4332', 14)
        endg(ctx, a)

def notes_float(ctx, t, a0, a1):
    if a0 <= t <= a1:
        al = clamp((t - a0) / 0.3) * clamp((a1 - t) / 0.3)
        for i in range(6):
            ph = ((t - a0) * 0.5 + i / 6) % 1
            note(ctx, 120 + i * 165, 1050 - ph * 500, 1.2, al * (1 - ph),
                 ['#7B5CD6', '#FF7EB6', '#4FA9F5', '#FF9F43'][i % 4])

ROW_X = [130, 335, 540, 745, 950]
ROW_Y = 330

def feature(ctx, t, k, t0, t1, tsound, nm=None):
    """Bicho em destaque: cabeça grande à direita, nome no topo, balão com o som."""
    a = win(t, t0 - 0.3, t1)
    if a <= 0:
        return
    hop = 14 * abs(math.sin(t * 5)) if t >= tsound else 0
    icon(ctx, k, 880, 400 - hop, 1.35 * pop(t, t0 - 0.3, 0.4), a, t)
    card(ctx, 470, 220, 420, 100, nm or NAMES[k], 72 if len(nm or NAMES[k]) <= 6 else 58, COLS[k], '#FFFFFF', a, pop(t, t0 - 0.2, 0.3))
    if t >= tsound - 0.1:
        bubble(ctx, 420, 365, SOUNDS[k] + '!', pop(t, tsound - 0.1, 0.35), a, 70 if k != 4 else 60, tail=1)

def chorus(ctx, t, k):
    c0 = W_('cada', k)
    tm = [W_('muuu', 1 + k), W_('au au', k), W_('miau', 1 if k == 1 else 3), W_('quá', 1 if k == 1 else 5)]
    tos = W_('os', k)
    end = W_('falar', k) + 0.7
    a = win(t, c0 - 0.25, tm[0] - 0.2)
    if a > 0:
        big_text(ctx, t, c0 - 0.25, tm[0] - 0.2, 'Cada bicho', 540, 230, 110)
        big_text(ctx, t, c0 + 0.3, tm[0] - 0.2, 'tem sua voz!', 540, 360, 100, '#FFFFFF')
        if t >= W_('vem', 2 * k - 1) - 0.1:
            notes_float(ctx, t, W_('vem', 2 * k - 1) - 0.1, tm[0] - 0.2)
    a = win(t, tm[0] - 0.25, end)
    if a > 0:
        xs = [165, 395, 685, 915]
        for i in range(4):
            s = pop(t, tm[i] - 0.15, 0.3)
            if tm[i] <= t <= tm[i] + 0.5:
                s *= 1 + 0.2 * math.sin(math.pi * (t - tm[i]) / 0.5)
            yy = ROW_Y + (14 * math.sin(t * 6 + i) if t >= tos else 0)
            icon(ctx, i, xs[i], yy, 1.15 * s, a, t)
            card(ctx, xs[i], ROW_Y + 130, 220, 66, SOUNDS[i], 42, COLS[i], '#FFFFFF', a, s)
        notes_float(ctx, t, tos, end)

def quiz(ctx, t, k, t0, t1):
    a = win(t, t0, t1)
    if a <= 0:
        return
    rev = t0 + 2.0
    q = 'Quem faz ' + SOUNDS[k] + '?'
    big_text(ctx, t, t0, t1, q, 540, 230, 84 if len(q) < 14 else 76, '#FFFFFF')
    if t < rev:
        if grp(ctx, 880, 420, 0.85 * pop(t, t0 + 0.2, 0.35) * (1 + 0.06 * math.sin(t * 8)), a):
            ctx.arc(0, 0, 110, 0, 2 * math.pi); fill_stroke(ctx, '#FFFFFF', COLS[k], 10)
            text(ctx, '?', 0, 0, 160, COLS[k], '#1B4332', 10)
            endg(ctx, a)
    else:
        icon(ctx, k, 880, 420 - 12 * abs(math.sin(t * 5)), 1.35 * pop(t, rev, 0.4), a, t)
        card(ctx, 450, 380, 440, 96, NAMES[k] + '!', 66, COLS[k], '#FFFFFF', a, pop(t, rev + 0.1, 0.3))
        for i in range(4):
            star(ctx, 730 + 300 * (i % 2), 300 + 250 * (i // 2), 26 * pop(t, rev + i * 0.1, 0.3), '#FFD93D', a, rot=t * 2 + i)

def draw_frame(ctx, t):
    sky(ctx, t)
    clouds(ctx, t)
    X = 540
    mouth = singing(t, lines)
    sw, bo = dance(t)
    # sol nascendo para o galo
    tg = W_('galo', 1)
    if tg - 2.0 <= t <= W_('cocoricó') + 1.5:
        a = win(t, tg - 2.0, W_('cocoricó') + 1.5, 0.6, 0.6)
        sy = 820 - 300 * ease((t - tg + 2.0) / 3.0)
        sun(ctx, 140, sy, 80, t, a)
    ground(ctx, t)

    # celeiro da fazenda no início
    a = win(t, 0, W_('cada', 1) - 0.2, 0.01)
    barn(ctx, 160, GROUND + 5, 0.95, a)
    # lago do pato
    tp = W_('patinho', 1)
    a = win(t, tp - 0.3, W_('cada', 2) - 0.3)
    lake(ctx, 880, GROUND - 10, 1.0 * pop(t, tp - 0.3, 0.4), a, t)

    bia(ctx, X, GROUND, t, BS, 1.0, sw, bo, mouth, wave=abs(math.sin(t * 4)) if t > FECHO_T0 else 0)

    # título
    if t < W_('vaca', 1) - 0.2:
        a = win(t, 0, W_('vaca', 1) - 0.2, 0.01)
        if grp(ctx, 540, 270, max(pop(t, 0.0, 0.4), .01), a):
            text(ctx, 'Os Sons', 0, -65, 120, '#FFFFFF', '#1B4332', 16)
            text(ctx, 'dos Bichos', 0, 70, 120, '#FF9F43', '#1B4332', 16)
            endg(ctx, a)

    # estrofe 1: vaca; intervalo: cachorro
    tmu = W_('muuu', 1)
    feature(ctx, t, 0, W_('vaca', 1), tmu + 0.5, tmu)
    feature(ctx, t, 1, tmu + 0.55, W_('cada', 1) - 0.25, tmu + 0.9)

    chorus(ctx, t, 1)

    # estrofe 2: gato e pato
    tgt, tmi = W_('gatinho', 1), W_('miau', 2)
    feature(ctx, t, 2, tgt, tp - 0.2, tmi)
    if W_('carinho') - 0.2 <= t <= tp - 0.2:
        a = win(t, W_('carinho') - 0.2, tp - 0.2)
        for i, (hx, hy) in enumerate([(700, 420), (1010, 430), (720, 790), (1000, 780)]):
            heart(ctx, hx, hy - 10 * math.sin(t * 3 + i), 0.6 * pop(t, W_('carinho') + i * 0.12, 0.35), a)
    feature(ctx, t, 3, tp, W_('quá', 4) + 1.0, W_('quá', 3))

    # intervalo instrumental: quiz
    q0 = W_('quá', 4) + 1.1
    q1 = W_('cada', 2) - 0.3
    step = (q1 - q0) / 3
    quiz(ctx, t, 1, q0, q0 + step - 0.1)
    quiz(ctx, t, 2, q0 + step, q0 + 2 * step - 0.1)
    quiz(ctx, t, 0, q0 + 2 * step, q1)

    chorus(ctx, t, 2)

    # final: galo
    tc = W_('cocoricó')
    feature(ctx, t, 4, tg, tc + 1.4, tc)
    if W_('cedinho') - 0.2 <= t <= tc - 0.1:
        a = win(t, W_('cedinho') - 0.2, tc - 0.1)
        card(ctx, 420, 360, 360, 80, 'de manhã', 52, '#FFFFFF', '#E65100', a, pop(t, W_('cedinho') - 0.2, 0.3))

    # desfile final: nomes e depois os sons
    f0 = tc + 1.5
    mid = f0 + (FECHO_T0 - f0) / 2
    a = win(t, f0, FECHO_T0 + 0.3)
    if a > 0:
        names = t < mid
        for k in range(5):
            s = pop(t, f0 + k * 0.4, 0.3)
            yy = ROW_Y + 12 * math.sin(t * 6 + k)
            icon(ctx, k, ROW_X[k], yy, 1.0 * s, a, t)
            lbl = NAMES[k] if names else SOUNDS[k]
            sz = 40 if len(lbl) <= 6 else 30
            card(ctx, ROW_X[k], ROW_Y + 118, 198, 62, lbl, sz, COLS[k], '#FFFFFF', a,
                 s * (pop(t, mid + k * 0.25, 0.3) if not names else 1))
        notes_float(ctx, t, f0, FECHO_T0)
        card(ctx, 540, CAP_Y, 900, 120, 'Os bichos da fazenda!', 62, '#FFFFFF', '#2E7D32', win(t, f0 + 2.3, mid - 0.1), pop(t, f0 + 2.3, 0.35))
        card(ctx, 540, CAP_Y, 900, 120, 'Cada um tem sua voz!', 62, '#FFFFFF', '#E65100', win(t, mid + 1.5, FECHO_T0 - 0.2), pop(t, mid + 1.5, 0.35))
    confetti(ctx, t, tc, DUR)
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
