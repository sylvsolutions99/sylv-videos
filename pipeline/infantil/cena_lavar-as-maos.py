"""Clipe 5: Lavar as Mãos (quando e como lavar: água, sabão, palma, costas, dedos, 20 segundos, enxaguar, secar).
Uso: python3 cena_lavar-as-maos.py sheet t1,t2,...|still t|render out.mp4 t0 t1
Música cortada com ffmpeg -ss 19.5 (introdução longa); palavras já deslocadas -19.5 s em words.json.
"""
import sys, json, math
from bia_lib import *
import bia_lib
_card = bia_lib.card
def card(ctx, x, y, w, h, label, size=80, bg='#FFFFFF', fg='#1B4332', a=1.0, s=1.0):
    if s > 0.01 and a > 0.01:
        _card(ctx, x, y, w, h, label, size, bg, fg, a, s)

words = json.load(open('words.json'))['words']
MUSIC_DUR = 68.54
FECHO_T0 = MUSIC_DUR + 0.3
fecho = json.load(open('fecho_words.json'))
for w in fecho:
    w['start'] += FECHO_T0; w['end'] += FECHO_T0
lines = load_lines(words) + load_lines(fecho)
DUR = FECHO_T0 + 4.4
BS = 1.45
BEAT = 60 / 105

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

# ---------- desenhos novos ----------
def hand(ctx, x, y, s=1.0, a=1.0, mirror=False, dirt=0.0, back=False, rot=0.0):
    """Mão aberta de desenho. dirt 0..1 = manchinhas de terra; back = mostra as costas (unhas)."""
    if s <= 0.01 or a <= 0.01:
        return
    skin, line = '#FFCC99', '#1B4332'
    ctx.save(); ctx.translate(x, y); ctx.rotate(rot); ctx.scale(-s if mirror else s, s)
    ctx.push_group()
    specs = [(-78, -10, -0.9, 34, 70), (-40, -70, 0.12, 30, 92), (-6, -76, 0.0, 30, 102),
             (28, -70, -0.1, 30, 94), (58, -56, -0.25, 26, 72)]
    for i, (fx, fy, r, fw, fl) in enumerate(specs):
        ctx.save(); ctx.translate(fx, fy); ctx.rotate(r)
        rrect(ctx, -fw / 2, -fl, fw, fl + 30, fw / 2)
        fill_stroke(ctx, skin, line, 5)
        if back:
            rrect(ctx, -fw / 2 + 6, -fl + 5, fw - 12, 20, 8)
            fill_stroke(ctx, '#FFE4E1', '#C98B6B', 2)
        ctx.restore()
    rrect(ctx, -75, -70, 150, 140, 50)
    fill_stroke(ctx, skin, line, 5)
    if not back:
        ctx.move_to(-40, 10); ctx.curve_to(-20, 30, 20, 30, 40, 5)
        ctx.set_source_rgba(*hexc('#E0A070')); ctx.set_line_width(4); ctx.stroke()
    if dirt > 0.01:
        for (dx, dy, r) in [(-30, -20, 16), (25, 25, 13), (35, -35, 10), (-10, 40, 11), (-4, -120, 9), (30, -110, 8)]:
            ctx.arc(dx, dy, r, 0, 2 * math.pi)
            ctx.set_source_rgba(*hexc('#7A4A2A', 0.85 * dirt)); ctx.fill()
    ctx.pop_group_to_source(); ctx.paint_with_alpha(a)
    ctx.restore()

def bubble(ctx, x, y, r, a=1.0):
    if r <= 0.5 or a <= 0.01:
        return
    ctx.arc(x, y, r, 0, 2 * math.pi)
    ctx.set_source_rgba(0.85, 0.95, 1.0, 0.45 * a); ctx.fill_preserve()
    ctx.set_source_rgba(0.31, 0.66, 0.96, 0.9 * a); ctx.set_line_width(max(2, r * 0.08)); ctx.stroke()
    ctx.arc(x - r * 0.35, y - r * 0.35, r * 0.22, 0, 2 * math.pi)
    ctx.set_source_rgba(1, 1, 1, 0.9 * a); ctx.fill()

def bubbles(ctx, t, t0, t1, n=14, x0=80, x1=1000, ybot=1100, ytop=150, rmax=38):
    if not (t0 <= t <= t1):
        return
    al = clamp((t - t0) / 0.4) * clamp((t1 - t) / 0.4)
    for i in range(n):
        ph = ((t - t0) * 0.35 + i * 0.618) % 1
        bx = x0 + ((i * 137) % 100) / 100 * (x1 - x0) + 25 * math.sin(t * 2 + i)
        by = ybot - ph * (ybot - ytop)
        if 380 < bx < 700 and 430 < by < 760:
            continue  # não cobrir o rosto da Bia
        bubble(ctx, bx, by, rmax * (0.5 + 0.5 * ((i * 53) % 10) / 10), al * (1 - ph * 0.6))

def foam(ctx, x, y, s, a=1.0, t=0.0):
    for i, (dx, dy, r) in enumerate([(-50, 0, 34), (-15, -20, 40), (25, -10, 36), (55, 8, 28), (0, 18, 30), (-40, 25, 24)]):
        bubble(ctx, x + dx * s, y + dy * s + 3 * math.sin(t * 5 + i), r * s, a)

def soap(ctx, x, y, s=1.0, a=1.0):
    if s <= 0.01 or a <= 0.01:
        return
    ctx.save(); ctx.translate(x, y); ctx.scale(s, s); ctx.push_group()
    rrect(ctx, -80, -45, 160, 90, 40)
    fill_stroke(ctx, '#FF9EC7', '#1B4332', 6)
    rrect(ctx, -55, -30, 70, 22, 11); ctx.set_source_rgba(1, 1, 1, 0.55); ctx.fill()
    text(ctx, 'sabão', 0, 18, 34, '#FFFFFF', '#C2185B', 5)
    ctx.pop_group_to_source(); ctx.paint_with_alpha(a); ctx.restore()

def faucet(ctx, x, y, s=1.0, a=1.0, flow=1.0, t=0.0):
    """Torneira presa em (x,y) com bica virada para baixo; água cai até y+400*s."""
    if s <= 0.01 or a <= 0.01:
        return
    ctx.save(); ctx.translate(x, y); ctx.scale(s, s); ctx.push_group()
    if flow > 0.01:
        L = 330 * flow
        ctx.rectangle(40, 70, 44, L)
        g = cairo.LinearGradient(40, 0, 84, 0)
        g.add_color_stop_rgba(0, 0.31, 0.66, 0.96, 0.75); g.add_color_stop_rgba(0.5, 0.75, 0.9, 1, 0.9)
        g.add_color_stop_rgba(1, 0.31, 0.66, 0.96, 0.75)
        ctx.set_source(g); ctx.fill()
        for k in range(4):
            yy = 70 + ((t * 400 + k * 80) % max(L, 1))
            ctx.arc(62, yy, 6, 0, 2 * math.pi); ctx.set_source_rgba(1, 1, 1, 0.8); ctx.fill()
    rrect(ctx, -140, -30, 200, 60, 20); fill_stroke(ctx, '#B0BEC5', '#37474F', 6)   # cano
    ctx.move_to(40, -30); ctx.line_to(90, -30); ctx.curve_to(110, -30, 110, -10, 110, 10)
    ctx.line_to(110, 70); ctx.line_to(14, 70); ctx.line_to(14, 30); ctx.line_to(40, 30); ctx.close_path()
    fill_stroke(ctx, '#CFD8DC', '#37474F', 6)
    rrect(ctx, -30, -80, 40, 50, 10); fill_stroke(ctx, '#90A4AE', '#37474F', 5)
    rrect(ctx, -70, -100, 120, 30, 15); fill_stroke(ctx, '#4FA9F5', '#1B4332', 5)
    ctx.pop_group_to_source(); ctx.paint_with_alpha(a); ctx.restore()

def towel(ctx, x, y, s=1.0, a=1.0, t=0.0):
    if s <= 0.01 or a <= 0.01:
        return
    ctx.save(); ctx.translate(x, y); ctx.scale(s, s); ctx.rotate(0.05 * math.sin(t * 3)); ctx.push_group()
    ctx.move_to(-110, -20); ctx.line_to(110, -20); ctx.line_to(100, 170); ctx.line_to(-100, 170); ctx.close_path()
    fill_stroke(ctx, '#FFD93D', '#1B4332', 6)
    for yy in (120, 140):
        ctx.move_to(-100, yy); ctx.line_to(100, yy)
        ctx.set_source_rgba(*hexc('#FF7EB6')); ctx.set_line_width(10); ctx.stroke()
    rrect(ctx, -140, -40, 280, 30, 15); fill_stroke(ctx, '#8D6E63', '#3E2723', 5)
    ctx.pop_group_to_source(); ctx.paint_with_alpha(a); ctx.restore()

def germ(ctx, x, y, s=1.0, a=1.0, t=0.0, col='#9CCC65'):
    """Germinho fofo e engraçado (não assustador)."""
    if s <= 0.01 or a <= 0.01:
        return
    ctx.save(); ctx.translate(x, y); ctx.scale(s, s); ctx.push_group()
    for k in range(8):
        ang = k * math.pi / 4 + 0.2 * math.sin(t * 6)
        ctx.move_to(36 * math.cos(ang), 36 * math.sin(ang)); ctx.line_to(52 * math.cos(ang), 52 * math.sin(ang))
        ctx.set_source_rgba(*hexc('#1B4332')); ctx.set_line_width(5); ctx.stroke()
        ctx.arc(52 * math.cos(ang), 52 * math.sin(ang), 6, 0, 2 * math.pi); fill_stroke(ctx, col, '#1B4332', 3)
    ctx.arc(0, 0, 40, 0, 2 * math.pi); fill_stroke(ctx, col, '#1B4332', 5)
    for dx in (-13, 13):
        ctx.arc(dx, -6, 7, 0, 2 * math.pi); ctx.set_source_rgba(0.1, 0.1, 0.1, 1); ctx.fill()
        ctx.arc(dx + 2, -8, 2.5, 0, 2 * math.pi); ctx.set_source_rgba(1, 1, 1, 1); ctx.fill()
    ctx.move_to(-10, 12); ctx.line_to(10, 12)
    ctx.arc(0, 12, 10, 0, math.pi); ctx.close_path(); fill_stroke(ctx, '#7A1F2B', '#1B4332', 3)
    ctx.pop_group_to_source(); ctx.paint_with_alpha(a); ctx.restore()

def drain(ctx, x, y, s=1.0, a=1.0):
    if s <= 0.01 or a <= 0.01:
        return
    ctx.save(); ctx.translate(x, y); ctx.scale(s, s); ctx.push_group()
    ctx.save(); ctx.scale(1.6, 0.6); ctx.arc(0, 0, 70, 0, 2 * math.pi); ctx.restore()
    fill_stroke(ctx, '#ECEFF1', '#37474F', 6)
    ctx.save(); ctx.scale(1.6, 0.6); ctx.arc(0, 0, 32, 0, 2 * math.pi); ctx.restore()
    fill_stroke(ctx, '#546E7A', '#263238', 4)
    for dx in (-24, 0, 24):
        ctx.move_to(dx, -14); ctx.line_to(dx, 14); ctx.set_source_rgba(*hexc('#B0BEC5')); ctx.set_line_width(5); ctx.stroke()
    ctx.pop_group_to_source(); ctx.paint_with_alpha(a); ctx.restore()

def plate(ctx, x, y, s=1.0, a=1.0):
    if s <= 0.01 or a <= 0.01:
        return
    ctx.save(); ctx.translate(x, y); ctx.scale(s, s); ctx.push_group()
    ctx.save(); ctx.scale(1.0, 0.45); ctx.arc(0, 0, 120, 0, 2 * math.pi); ctx.restore()
    fill_stroke(ctx, '#FFFFFF', '#1B4332', 6)
    ctx.save(); ctx.scale(1.0, 0.45); ctx.arc(0, 0, 80, 0, 2 * math.pi); ctx.restore()
    ctx.set_source_rgba(*hexc('#E3F2FD')); ctx.fill()
    # maçã e banana
    ctx.arc(-25, -30, 34, 0, 2 * math.pi); fill_stroke(ctx, '#E53935', '#1B4332', 5)
    ctx.move_to(-25, -62); ctx.line_to(-20, -78); ctx.set_source_rgba(*hexc('#6E4329')); ctx.set_line_width(6); ctx.stroke()
    ctx.move_to(10, -10); ctx.curve_to(30, -60, 80, -60, 95, -40); ctx.curve_to(70, -40, 40, -30, 10, -10)
    fill_stroke(ctx, '#FFD93D', '#1B4332', 5)
    ctx.pop_group_to_source(); ctx.paint_with_alpha(a); ctx.restore()

def clock(ctx, x, y, s, t, t0, a=1.0):
    """Relógio de 20 segundos: o ponteiro dá uma volta."""
    if s <= 0.01 or a <= 0.01:
        return
    ctx.save(); ctx.translate(x, y); ctx.scale(s, s); ctx.push_group()
    ctx.arc(0, 0, 110, 0, 2 * math.pi); fill_stroke(ctx, '#FFFFFF', '#1B4332', 8)
    p = clamp((t - t0) / 3.0)
    ctx.move_to(0, 0); ctx.arc(0, 0, 95, -math.pi / 2, -math.pi / 2 + 2 * math.pi * max(p, 0.001)); ctx.close_path()
    ctx.set_source_rgba(*hexc('#4FA9F5', 0.45)); ctx.fill()
    for k in range(12):
        ang = k * math.pi / 6
        ctx.move_to(85 * math.cos(ang), 85 * math.sin(ang)); ctx.line_to(100 * math.cos(ang), 100 * math.sin(ang))
        ctx.set_source_rgba(*hexc('#1B4332')); ctx.set_line_width(5); ctx.stroke()
    ang = -math.pi / 2 + 2 * math.pi * p
    ctx.move_to(0, 0); ctx.line_to(80 * math.cos(ang), 80 * math.sin(ang))
    ctx.set_source_rgba(*hexc('#E53935')); ctx.set_line_width(9); ctx.stroke()
    ctx.arc(0, 0, 10, 0, 2 * math.pi); ctx.set_source_rgba(*hexc('#1B4332')); ctx.fill()
    ctx.pop_group_to_source(); ctx.paint_with_alpha(a); ctx.restore()

def door_wc(ctx, x, y, s=1.0, a=1.0):
    """Portinha do banheiro com placa WC."""
    if s <= 0.01 or a <= 0.01:
        return
    ctx.save(); ctx.translate(x, y); ctx.scale(s, s); ctx.push_group()
    rrect(ctx, -80, -130, 160, 260, 14); fill_stroke(ctx, '#80DEEA', '#1B4332', 6)
    ctx.arc(50, 10, 10, 0, 2 * math.pi); fill_stroke(ctx, '#FFD93D', '#1B4332', 4)
    rrect(ctx, -50, -100, 100, 60, 12); fill_stroke(ctx, '#FFFFFF', '#1B4332', 4)
    text(ctx, 'WC', 0, -70, 44, '#1B4332', '#FFFFFF', 2)
    ctx.pop_group_to_source(); ctx.paint_with_alpha(a); ctx.restore()

def big_text(ctx, t, t0, t1, s_, x, y, size, col='#FFD93D'):
    a = win(t, t0, t1)
    if a <= 0:
        return
    sc = pop(t, t0, 0.35)
    ctx.save(); ctx.translate(x, y); ctx.scale(max(sc, .01), max(sc, .01)); ctx.push_group()
    text(ctx, s_, 0, 0, size, col, '#1B4332', 14)
    ctx.pop_group_to_source(); ctx.paint_with_alpha(a); ctx.restore()

def notes_float(ctx, t, a0, a1):
    if a0 <= t <= a1:
        al = clamp((t - a0) / 0.3) * clamp((a1 - t) / 0.3)
        for i in range(6):
            ph = ((t - a0) * 0.5 + i / 6) % 1
            note(ctx, 120 + i * 165, 1050 - ph * 500, 1.2, al * (1 - ph),
                 ['#7B5CD6', '#FF7EB6', '#4FA9F5', '#FF9F43'][i % 4])

def chorus(ctx, t, k):
    """Refrão k (1 ou 2)."""
    tL, tC, tP, tF = W_('lava', 1 + 3 * (k - 1)), W_('com', 1 + 2 * (k - 1) if k == 1 else 4), W_('palma', k), W_('faz', k)
    tE = W_('segredo', k) + 0.9
    # Lava, lava, lava a mão: mãos esfregando
    a = win(t, tL - 0.2, tE)
    if a > 0:
        rub = 30 * math.sin(t * 12) if t < tC or t > tP else 0
        hand(ctx, 240 + rub, 920, 1.1 * pop(t, tL - 0.2, 0.3), a, mirror=True, rot=0.25)
        hand(ctx, 840 - rub, 920, 1.1 * pop(t, tL - 0.2, 0.3), a, rot=-0.25)
        if t < tC:
            big_text(ctx, t, tL - 0.1, tC - 0.1, 'LAVA, LAVA!', 540, 300, 110)
    # água limpa e sabão
    if tC - 0.2 <= t <= tP - 0.1:
        a2 = win(t, tC - 0.2, tP - 0.1)
        faucet(ctx, 120, 230, 1.0 * pop(t, tC - 0.2, 0.3), a2, 1.0, t)
        soap(ctx, 640, 300, 1.2 * pop(t, W_('sabão', 1 + k) - 0.2, 0.3), a2)
    # palma, costas, cada dedo
    if tP - 0.15 <= t <= tF - 0.1:
        a3 = win(t, tP - 0.15, tF - 0.1)
        for j, (lbl, tw, col) in enumerate([('PALMA', W_('palma', k), '#FF9F43'), ('COSTAS', W_('costas', k), '#4FA9F5'),
                                           ('DEDOS', W_('cada', k), '#7B5CD6')]):
            card(ctx, 540, 175 + j * 110, 380, 95, lbl, 66, col, '#FFFFFF', a3, pop(t, tw - 0.1, 0.3))
    # faz espuma
    if tF - 0.15 <= t <= tE:
        a4 = win(t, tF - 0.15, tE)
        foam(ctx, 240, 860, 1.3 * pop(t, tF - 0.15, 0.4), a4, t)
        foam(ctx, 840, 860, 1.3 * pop(t, tF - 0.05, 0.4), a4, t)
        big_text(ctx, t, tF - 0.1, tE, 'ESPUMA!', 540, 300, 120, '#FFFFFF')
    bubbles(ctx, t, tF - 0.2, tE + 0.5, n=12)

def draw_frame(ctx, t):
    sky(ctx, t)
    clouds(ctx, t)
    X = 540
    mouth = singing(t, lines)
    sw, bo = dance(t) if t >= 3.0 else dance(t, 0.05)

    if t < 3.0:  # abertura
        ground(ctx, t)
        bia(ctx, X, GROUND, t, BS, 1.0, *dance(t, 0.06), wave=abs(math.sin(t * 4)))
        a = pop(t, 0.2, 0.6)
        ctx.save(); ctx.translate(540, 290); ctx.scale(max(a, 0.01), max(a, 0.01))
        text(ctx, 'Lavar', 0, -70, 130, '#FFFFFF', '#1B4332', 16)
        text(ctx, 'as Mãos', 0, 70, 130, '#4FA9F5', '#1B4332', 16)
        ctx.restore()
        bubbles(ctx, t, 0.4, 3.0, n=14)
        if t > 2.5:
            ctx.set_source_rgba(1, 1, 1, clamp((t - 2.5) / 0.5) * clamp((3.0 - t) / 0.1 + 0.0)); ctx.paint()
        caption(ctx, t, lines); watermark(ctx)
        return

    if 3.0 <= t < 13.0 or 26.2 <= t < 30.6 or 42.0 <= t < 44.5 or 53.6 <= t < W_('mão', 3) - 0.3:
        sun(ctx, 900, 300, 60, t, 0.9)
    ground(ctx, t)

    # ---------- estrofe 1 ----------
    tB, tM, tA, tAg = W_('brinquei'), W_('minhas'), W_('antes', 1), W_('água', 1)
    if tB - 0.2 <= t <= tM:
        a = win(t, tB - 0.2, tM)
        soil_mound(ctx, 200, GROUND - 10, 1.4 * pop(t, tB, 0.4), a)
        flower(ctx, 880, GROUND - 40, 1.6 * pop(t, W_('jardim') - 0.2, 0.4), a)
        flower(ctx, 760, GROUND - 30, 1.2 * pop(t, W_('jardim'), 0.4), a, '#B388FF')
        big_text(ctx, t, tB - 0.1, tM, 'Brincar!', 540, 290, 110)
    bia_mouth = mouth
    bia(ctx, X, GROUND, t, BS, 1.0, sw, bo, bia_mouth, wave=abs(math.sin(t * 4)) if t > FECHO_T0 else 0)

    if tM - 0.2 <= t <= tA - 0.1:
        a = win(t, tM - 0.2, tA - 0.1)
        hand(ctx, 220, 900, 1.15 * pop(t, tM - 0.2, 0.3), a, mirror=True, dirt=1.0, rot=0.2)
        hand(ctx, 860, 900, 1.15 * pop(t, tM, 0.3), a, dirt=1.0, rot=-0.2)
        big_text(ctx, t, W_('assim') - 0.2, tA - 0.1, 'Que sujeira!', 540, 290, 100, '#FFFFFF')
    if tA - 0.2 <= t <= tAg - 0.1:
        a = win(t, tA - 0.2, tAg - 0.1)
        plate(ctx, 220, 930, 1.2 * pop(t, tA - 0.2, 0.4), a)
        hand(ctx, 860, 900, 1.15, a, dirt=1.0, rot=-0.2)
        big_text(ctx, t, W_('lavar', 1) - 0.2, tAg - 0.1, 'Vou lavar!', 540, 290, 110)
    if tAg - 0.2 <= t <= 13.4:
        a = win(t, tAg - 0.2, 13.4)
        faucet(ctx, 120, 230, 1.0 * pop(t, tAg - 0.2, 0.3), a, clamp((t - tAg) / 0.4), t)
        soap(ctx, 600, 300, 1.2 * pop(t, W_('sabão', 1) - 0.2, 0.3), a)
        bubbles(ctx, t, W_('ajudar') - 0.2, 13.4, n=10)
    notes_float(ctx, t, 13.3, 16.8)

    # ---------- refrões ----------
    chorus(ctx, t, 1)
    chorus(ctx, t, 2)
    notes_float(ctx, t, 27.0, 30.5)
    notes_float(ctx, t, 54.0, 57.9)

    # ---------- estrofe 2 ----------
    tV, tD, tT, tE_ = W_('vinte'), W_('depois', 1), W_('toalha') - 0.5, W_('germes') - 0.5
    if tV - 0.2 <= t <= tD - 0.1:
        a = win(t, tV - 0.2, tD - 0.1)
        clock(ctx, 540, 250, 1.0 * pop(t, tV - 0.2, 0.3), t, tV, a)
        rub = 30 * math.sin(t * 12)
        hand(ctx, 240 + rub, 920, 1.1, a, mirror=True, rot=0.25)
        hand(ctx, 840 - rub, 920, 1.1, a, rot=-0.25)
        foam(ctx, 240, 860, 1.0, a, t); foam(ctx, 840, 860, 1.0, a, t)
        if a > 0:
            ctx.save(); ctx.push_group()
            text(ctx, '20 segundos', 540, 410, 70, '#FFD93D', '#1B4332', 10)
            ctx.pop_group_to_source(); ctx.paint_with_alpha(a * clamp((t - tV) / 0.3)); ctx.restore()
    if tD - 0.2 <= t <= tT:
        a = win(t, tD - 0.2, tT)
        faucet(ctx, 120, 230, 1.0 * pop(t, tD - 0.2, 0.3), a, 1.0, t)
        hand(ctx, 280, 870, 1.0, a, mirror=True, rot=0.3)
        hand(ctx, 840, 920, 1.1, a, rot=-0.25, back=True)
        big_text(ctx, t, W_('enxaguar') - 0.2, tT, 'Enxaguar!', 680, 330, 90, '#FFFFFF')
    if tT - 0.1 <= t <= tE_ - 0.1:
        a = win(t, tT - 0.1, tE_ - 0.1)
        towel(ctx, 300, 240, 1.2 * pop(t, tT, 0.4), a, t)
        hand(ctx, 220, 900, 1.1, a, mirror=True, rot=0.2)
        hand(ctx, 860, 900, 1.1, a, rot=-0.2)
        big_text(ctx, t, W_('secar') - 0.2, tE_ - 0.1, 'Secar!', 760, 330, 100, '#FFFFFF')
    if tE_ - 0.2 <= t <= 42.0:
        a = win(t, tE_ - 0.2, 42.0)
        drain(ctx, 540, 360, 1.5 * pop(t, tE_ - 0.2, 0.3), a)
        for i, (gx, gy, col) in enumerate([(180, 220, '#9CCC65'), (880, 200, '#BA68C8'), (300, 420, '#FFB74D')]):
            p = clamp((t - W_('ralo') + 0.3 - i * 0.15) / 0.9)
            x = gx + (540 - gx) * ease(p)
            y = gy + (360 - gy) * ease(p)
            germ(ctx, x, y, 1.1 * (1 - 0.9 * ease(p)) * pop(t, W_('germes') - 0.2 + i * 0.12, 0.3), a * (1 - ease(clamp(p * 1.2 - 0.2))), t, col)
        big_text(ctx, t, W_('já') - 0.1, 42.0, 'Tchau, germes!', 540, 180, 84, '#FFFFFF')
        bubbles(ctx, t, tE_, 42.0, n=8)

    # ---------- final ----------
    tO, tMa = W_('antes', 2), W_('mão', 3)
    if tO - 0.2 <= t <= tMa - 0.1:
        a = win(t, tO - 0.2, tMa - 0.1)
        plate(ctx, 220, 930, 1.2 * pop(t, tO - 0.2, 0.4), a)
        door_wc(ctx, 860, 930, 1.1 * pop(t, W_('depois', 2) - 0.2, 0.4), a)
        card(ctx, 300, 260, 380, 100, 'ANTES', 70, '#FF9F43', '#FFFFFF', a, pop(t, tO - 0.2, 0.3))
        card(ctx, 780, 380, 400, 100, 'DEPOIS', 70, '#4FA9F5', '#FFFFFF', a, pop(t, W_('depois', 2) - 0.2, 0.3))
    if tMa - 0.2 <= t <= FECHO_T0 + 0.4:
        a = win(t, tMa - 0.2, FECHO_T0 + 0.4)
        s = pop(t, tMa - 0.2, 0.4)
        hand(ctx, 220, 900, 1.15 * s, a, mirror=True, rot=0.2 + 0.1 * math.sin(t * 5))
        hand(ctx, 860, 900, 1.15 * s, a, rot=-0.2 - 0.1 * math.sin(t * 5))
        for i, (sx, sy) in enumerate([(120, 760), (330, 770), (760, 760), (980, 790), (230, 1060), (880, 1070)]):
            star(ctx, sx, sy, 34 * pop(t, tMa + i * 0.12, 0.3), '#FFD93D', a, rot=t * 2 + i)
        big_text(ctx, t, tMa - 0.1, FECHO_T0 + 0.4, 'Mão limpinha!', 540, 290, 100)
        bubbles(ctx, t, tMa, FECHO_T0 + 0.4, n=10)
    confetti(ctx, t, 63.0, DUR)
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
