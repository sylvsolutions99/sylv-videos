"""Clipe 3: Contando até Dez (números de 1 a 10 e os dez dedinhos das duas mãos).
Uso: python3 cena_contando-ate-dez.py sheet t1,t2,...|still t|render out.mp4 t0 t1
"""
import sys, json, math
from bia_lib import *
import bia_lib
_card = bia_lib.card
def card(ctx, x, y, w, h, label, size=80, bg='#FFFFFF', fg='#1B4332', a=1.0, s=1.0):
    if s > 0.01 and a > 0.01:
        _card(ctx, x, y, w, h, label, size, bg, fg, a, s)

words = json.load(open('words.json'))['words']
# pontuação para quebrar as linhas da legenda nos lugares certos
for w in words:
    for t0, new in [(6.2, 'feliz.'), (10.88, 'um.'), (16.72, 'cinco!'), (51.34, 'cinco!'),
                    (35.96, 'voando.'), (38.1, 'jardim.'), (21.06, 'dez!'), (55.68, 'dez!')]:
        if abs(w['start'] - t0) < 0.03:
            w['text'] = new
FECHO_T0 = 70.33
fecho = json.load(open('fecho_words.json'))
for w in fecho:
    w['start'] += FECHO_T0; w['end'] += FECHO_T0
lines = load_lines(words) + load_lines(fecho)
DUR = FECHO_T0 + 4.4
BS = 1.45
BEAT = 60 / 112

NUM_WORDS = ['um', 'dois', 'três', 'quatro', 'cinco', 'seis', 'sete', 'oito', 'nove', 'dez']
NUM_COLORS = ['#E53935', '#FB8C00', '#F9A825', '#43A047', '#1E88E5', '#3949AB', '#8E24AA', '#D81B60', '#00897B', '#6D4C41']

def W_(word, n=1):
    c = 0
    for w in words:
        if w['text'].strip(' .,!?').lower() == word.lower():
            c += 1
            if c == n:
                return w['start']
    raise KeyError((word, n))

# tempos do refrão: 'um' 3a e 4a ocorrência; demais números
def chorus(k):
    occ = {'um': 3 + k, 'dez': 1 + 2 * k, 'três': 1 + 2 * k}
    ts = []
    for i, nw in enumerate(NUM_WORDS):
        n = occ.get(nw, 1 + k)
        ts.append(W_(nw, n))
    return ts

CH = [chorus(0), chorus(1)]
NAS = [W_('nas', 1), W_('nas', 2)]
CONTA = [W_('conta', 1), W_('conta', 2)]
VEZ_END = [30.5, 64.78]

def dance(t, amp=0.10):
    return amp * math.sin(2 * math.pi * t / (2 * BEAT)), 18 * abs(math.sin(math.pi * t / BEAT))

# ---------- desenhos novos ----------
def apple(ctx, x, y, s=1.0, a=1.0, col='#E53935'):
    if s <= 0.01 or a <= 0.01:
        return
    ctx.save(); ctx.translate(x, y); ctx.scale(s, s)
    ctx.push_group()
    ctx.move_to(0, -30); ctx.curve_to(10, -48, 18, -52, 24, -54)
    ctx.set_source_rgba(*hexc('#6E4329')); ctx.set_line_width(7); ctx.stroke()
    ctx.save(); ctx.translate(14, -44); ctx.rotate(-0.5); ctx.scale(1.0, 0.5)
    ctx.arc(0, 0, 16, 0, 2 * math.pi); ctx.restore()
    fill_stroke(ctx, '#6BCB4F', '#2E7D32', 4)
    ctx.move_to(0, -28)
    ctx.curve_to(-30, -48, -50, -10, -40, 14)
    ctx.curve_to(-30, 40, -10, 44, 0, 36)
    ctx.curve_to(10, 44, 30, 40, 40, 14)
    ctx.curve_to(50, -10, 30, -48, 0, -28)
    ctx.close_path()
    fill_stroke(ctx, col, '#1B4332', 5)
    ctx.arc(-18, -8, 7, 0, 2 * math.pi); ctx.set_source_rgba(1, 1, 1, 0.6); ctx.fill()
    ctx.pop_group_to_source(); ctx.paint_with_alpha(a)
    ctx.restore()

def hand(ctx, x, y, s=1.0, fingers=5.0, a=1.0, mirror=False, t=0.0):
    """Mão de desenho com 'fingers' dedos levantados (0..5, fracionário anima)."""
    if s <= 0.01 or a <= 0.01:
        return
    skin, line = '#FFCC99', '#1B4332'
    ctx.save(); ctx.translate(x, y); ctx.scale(-s if mirror else s, s)
    ctx.push_group()
    # dedos: polegar, indicador, médio, anelar, mindinho
    specs = [(-78, -10, 0.9, 34, 70), (-40, -70, 0.12, 30, 92), (-6, -76, 0.0, 30, 102),
             (28, -70, -0.1, 30, 94), (58, -56, -0.25, 26, 72)]
    for i, (fx, fy, rot, fw, fl) in enumerate(specs):
        up = clamp(fingers - i)
        L = fl * (0.35 + 0.65 * ease(up))
        ctx.save(); ctx.translate(fx, fy); ctx.rotate(rot if i else -0.9)
        rrect(ctx, -fw / 2, -L, fw, L + 30, fw / 2)
        fill_stroke(ctx, skin, line, 5)
        if up > 0.9:
            rrect(ctx, -fw / 2 + 7, -L + 6, fw - 14, 14, 6)
            ctx.set_source_rgba(1, 1, 1, 0.55); ctx.fill()
        ctx.restore()
    rrect(ctx, -75, -70, 150, 140, 50)
    fill_stroke(ctx, skin, line, 5)
    ctx.pop_group_to_source(); ctx.paint_with_alpha(a)
    ctx.restore()

def bee(ctx, x, y, s=1.0, t=0.0, a=1.0):
    if s <= 0.01 or a <= 0.01:
        return
    ctx.save(); ctx.translate(x, y); ctx.scale(s, s)
    ctx.push_group()
    flap = 0.6 + 0.4 * abs(math.sin(t * 30))
    for dx in (-14, 16):
        ctx.save(); ctx.translate(dx, -38); ctx.scale(0.7, flap)
        ctx.arc(0, -20, 30, 0, 2 * math.pi); ctx.restore()
        fill_stroke(ctx, '#E3F4FF', '#4FA9F5', 4)
    ctx.save(); ctx.scale(1.35, 1.0); ctx.arc(0, 0, 42, 0, 2 * math.pi); ctx.restore()
    fill_stroke(ctx, '#FFD93D', '#1B4332', 5)
    ctx.save(); ctx.scale(1.35, 1.0); ctx.arc(0, 0, 40, 0, 2 * math.pi); ctx.restore()
    ctx.clip()
    for sx in (-18, 8):
        ctx.rectangle(sx, -50, 14, 100)
    ctx.set_source_rgba(*hexc('#3A2A1A')); ctx.fill()
    ctx.reset_clip()
    # rosto (lado direito)
    ctx.arc(34, -8, 6, 0, 2 * math.pi); ctx.set_source_rgba(*hexc('#3A2A1A')); ctx.fill()
    ctx.arc(32, 6, 10, 0.1 * math.pi, 0.9 * math.pi); ctx.set_line_width(4); ctx.stroke()
    ctx.arc(46, 6, 6, 0, 2 * math.pi); ctx.set_source_rgba(1, 0.5, 0.6, 0.6); ctx.fill()
    ctx.pop_group_to_source(); ctx.paint_with_alpha(a)
    ctx.restore()

def num_card(ctx, t, t0, n, x=540, y=290, size=170):
    s = pop(t, t0 - 0.05, 0.3)
    card(ctx, x, y, 230, 230, str(n), size, NUM_COLORS[(n - 1) % 10], '#FFFFFF', 1.0, max(s, 0.01)) if s > 0.01 else None

APPLE_POS = [(110, 820), (230, 820), (350, 820), (170, 940), (290, 940),
             (730, 820), (850, 820), (970, 820), (790, 940), (910, 940)]

def counting(ctx, t, ts, t_end):
    """Números 1..10 aparecendo com maçãs, até t_end."""
    if not (ts[0] - 0.1 <= t <= t_end):
        return
    fade = clamp((t_end - t) / 0.3)
    k = sum(1 for x in ts if t >= x - 0.08)
    for i in range(k):
        ax, ay = APPLE_POS[i]
        apple(ctx, ax, ay + 2 * math.sin(t * 5 + i), 1.05 * pop(t, ts[i] - 0.08, 0.3), fade, NUM_COLORS[i])
    if k:
        n = k
        s = pop(t, ts[n - 1] - 0.08, 0.3) * fade
        if s > 0.01:
            card(ctx, 540, 280, 240, 220, str(n), 170, NUM_COLORS[n - 1], '#FFFFFF', 1.0, s)

def two_hands(ctx, t, t0, t1, label='10'):
    if not (t0 <= t <= t1):
        return
    fade = clamp((t1 - t) / 0.3)
    s = pop(t, t0, 0.4)
    f = 5 * ease((t - t0) / 1.0)
    hand(ctx, 210, 900, 1.15 * s, f, fade, mirror=True, t=t)
    hand(ctx, 870, 900, 1.15 * s, f, fade, t=t)
    if t > t0 + 0.6:
        card(ctx, 540, 280, 300, 200, label, 150, '#FFFFFF', '#1B4332', fade, pop(t, t0 + 0.6, 0.3))

def notes_float(ctx, t, a0, a1):
    if a0 <= t <= a1:
        al = clamp((t - a0) / 0.3) * clamp((a1 - t) / 0.3)
        for i in range(6):
            ph = ((t - a0) * 0.5 + i / 6) % 1
            note(ctx, 120 + i * 165, 1050 - ph * 500, 1.2, al * (1 - ph),
                 ['#7B5CD6', '#FF7EB6', '#4FA9F5', '#FF9F43'][i % 4])

def draw_frame(ctx, t):
    sky(ctx, t)
    clouds(ctx, t)
    X = 540
    mouth = singing(t, lines)
    sw, bo = dance(t) if t >= 13.5 else dance(t, 0.05)

    if t < 4.4:  # abertura
        bia(ctx, X, GROUND, t, BS, 1.0, *dance(t, 0.06), wave=abs(math.sin(t * 4)))
        a = pop(t, 0.3, 0.6)
        ctx.save(); ctx.translate(540, 300); ctx.scale(max(a, 0.01), max(a, 0.01))
        text(ctx, 'Contando', 0, -60, 116, '#FFFFFF', '#1B4332', 16)
        text(ctx, 'até Dez', 0, 70, 124, '#FFD93D', '#1B4332', 16)
        ctx.restore()
        if t > 1.2:
            text(ctx, 'com a Bia Broto', 540, 480, 50, '#FFFFFF', '#2E7D32', 8)
        for i in range(10):
            if t > 1.4 + i * 0.2:
                ax, ay = APPLE_POS[i][0], APPLE_POS[i][1] + 18 * math.sin(t * 4 + i)
                apple(ctx, ax, ay, 0.7 * pop(t, 1.4 + i * 0.2, 0.3), 1.0, NUM_COLORS[i])
        if t > 3.9:
            ctx.set_source_rgba(1, 1, 1, clamp((t - 3.9) / 0.5)); ctx.paint()
        ground(ctx, t)
        caption(ctx, t, lines); watermark(ctx)
        return

    # ---------- fundo ----------
    if t < 9.1:  # Bia acordou feliz: sol nascendo
        sun(ctx, 840, 560 - 280 * ease((t - 4.4) / 1.6), 70, t, 1.0)
    elif t < 13.5 or (30.5 <= t < 48.0):
        sun(ctx, 900, 300, 60, t, 0.9)

    ground(ctx, t)
    # flores de verso 2 ficam no chão
    if 36.9 <= t <= 43.6:
        fa = clamp((43.6 - t) / 0.3)
        flower(ctx, 200, GROUND - 40, 1.6 * pop(t, W_('duas', 2) - 0.1, 0.4), fa)
        flower(ctx, 880, GROUND - 40, 1.6 * pop(t, W_('flores') - 0.1, 0.4), fa, '#B388FF')
    wave = abs(math.sin(t * 4)) if t > FECHO_T0 or (11.0 <= t <= 12.9) else 0
    bia(ctx, X, GROUND, t, BS, 1.0, sw, bo, mouth, wave=wave)

    # ---------- estrofe 1 ----------
    if 4.4 <= t < 9.1:
        if t > W_('feliz') - 0.2:
            text(ctx, 'Bom dia!', 380, 300, 84, '#FFD93D', '#1B4332', 12)
        if t > W_('contar', 1) - 0.3:
            s = pop(t, W_('contar', 1) - 0.3, 0.4)
            for i, (qx, qy) in enumerate([(180, 860), (900, 860), (290, 990)]):
                apple(ctx, qx, qy, 0.9 * pop(t, W_('contar', 1) - 0.3 + i * 0.25, 0.3), 1.0, NUM_COLORS[i * 3])
            text(ctx, '?', 540, 430, 110 * s, '#FFFFFF', '#1B4332', 10)
    if 9.1 <= t < 13.6:
        ts = [W_('dedos') + 0.1, W_('um', 1), W_('por'), W_('um', 2), W_('vem')]
        f = sum(clamp((t - x) / 0.25) for x in ts)
        fa = clamp((13.6 - t) / 0.3)
        hand(ctx, 230, 900, 1.3 * pop(t, 9.1, 0.4), f, fa, t=t)
        if f >= 0.9:
            text(ctx, str(int(min(5, f + 0.1))), 540, 280, 150, '#FFD93D', '#1B4332', 14)
        if t > W_('você') - 0.2:
            for i, (sx, sy) in enumerate([(200, 300), (880, 520), (220, 600)]):
                star(ctx, sx, sy, 40 * pop(t, W_('você') - 0.2 + i * 0.1, 0.3), rot=t + i)

    # ---------- refrões ----------
    for k in (0, 1):
        counting(ctx, t, CH[k], NAS[k] - 0.15)
        two_hands(ctx, t, NAS[k] - 0.1, CONTA[k] - 0.15)
        if CONTA[k] - 0.15 <= t <= VEZ_END[k] + 0.4:
            fade = clamp((VEZ_END[k] + 0.4 - t) / 0.3)
            s = pop(t, CONTA[k] - 0.15, 0.4)
            ctx.save(); ctx.translate(540, 330); ctx.scale(max(s, .01), max(s, .01)); ctx.push_group()
            text(ctx, 'DE NOVO!', 0, 0, 120, '#FFD93D', '#1B4332', 16)
            ctx.pop_group_to_source(); ctx.paint_with_alpha(fade); ctx.restore()
            for i in range(10):
                ang = t * 1.4 + i * 2 * math.pi / 10
                apple(ctx, 540 + 430 * math.cos(ang), 330 + 90 * math.sin(ang), 0.6 * s, fade, NUM_COLORS[i])

    notes_float(ctx, t, 30.9, 34.6)
    notes_float(ctx, t, 43.6, 47.9)

    # ---------- estrofe 2 ----------
    if 34.7 <= t <= 37.0:
        fa = clamp((37.0 - t) / 0.3)
        bx = 200 + 640 * ease((t - 34.7) / 2.2)
        bee(ctx, bx, 880 + 40 * math.sin(t * 6), 1.3 * pop(t, 34.7, 0.4), t, fa)
        card(ctx, 540, 280, 200, 200, '1', 150, NUM_COLORS[0], '#FFFFFF', fa, pop(t, W_('uma', 2) - 0.1, 0.3))
    if 36.9 <= t <= 39.3:
        card(ctx, 540, 280, 200, 200, '2', 150, NUM_COLORS[1], '#FFFFFF', clamp((39.3 - t) / 0.3), pop(t, W_('duas', 2) - 0.1, 0.3))
    if 39.2 <= t <= 41.3:
        fa = clamp((41.3 - t) / 0.3)
        card(ctx, 540, 280, 200, 200, '3', 150, NUM_COLORS[2], '#FFFFFF', fa, pop(t, W_('três', 2) - 0.1, 0.3))
        for i, (sx, sy) in enumerate([(200, 820), (880, 820), (760, 980)]):
            star(ctx, sx, sy, 60 * pop(t, W_('estrelas') - 0.2 + i * 0.3, 0.3), '#FFD93D', fa, rot=0.3 * math.sin(t * 3 + i))
    if 41.2 <= t <= 43.6:
        fa = clamp((43.6 - t) / 0.3)
        for i in range(3):
            card(ctx, 260 + 280 * i, 300 + 14 * math.sin(t * 6 + i), 190, 190, str(i + 1), 140, NUM_COLORS[i],
                 '#FFFFFF', fa, pop(t, 41.2 + i * 0.25, 0.3))
        bee(ctx, 880, 860, 1.1 * pop(t, 41.3, 0.3), t, fa)
        star(ctx, 200, 860, 60 * pop(t, 41.5, 0.3), '#FFD93D', fa, rot=t)

    # ---------- final ----------
    two_hands(ctx, t, W_('dez', 5) - 0.1, 67.2)
    if 67.2 <= t <= FECHO_T0 + 0.4:
        fa = clamp((FECHO_T0 + 0.4 - t) / 0.3)
        s = pop(t, 67.2, 0.4)
        for i in range(10):
            ax, ay = APPLE_POS[i]
            apple(ctx, ax, ay - 30 * abs(math.sin(t * 6 + i)), 0.9 * s, fa, NUM_COLORS[i])
        ctx.save(); ctx.translate(540, 290); ctx.scale(max(s, .01), max(s, .01)); ctx.push_group()
        text(ctx, '1 a 10!', 0, 0, 130, '#FFD93D', '#1B4332', 16)
        ctx.pop_group_to_source(); ctx.paint_with_alpha(fa); ctx.restore()
    confetti(ctx, t, 67.4, DUR)
    if t >= FECHO_T0 + 0.6:
        s = pop(t, FECHO_T0 + 0.6, 0.5) * (1 + 0.05 * math.sin(t * 6))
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
