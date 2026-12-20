"""Clipe 6: Os Cinco Sentidos (visão/olho, audição/orelha, olfato/nariz, paladar/língua, tato/pele).
Uso: python3 cena_cinco-sentidos.py sheet t1,t2,...|still t|render out.mp4 t0 t1
Música cortada com ffmpeg -ss 18.0 (introdução de 20 s) + fade-in; palavras já deslocadas -18 s em words.json.
"""
import sys, json, math
from bia_lib import *
import bia_lib
_card = bia_lib.card
def card(ctx, x, y, w, h, label, size=80, bg='#FFFFFF', fg='#1B4332', a=1.0, s=1.0):
    if s > 0.01 and a > 0.01:
        _card(ctx, x, y, w, h, label, size, bg, fg, a, s)

words = json.load(open('words.json'))['words']
MUSIC_DUR = 70.03
FECHO_T0 = MUSIC_DUR + 0.3
fecho = json.load(open('fecho_words.json'))
for w in fecho:
    w['start'] += FECHO_T0; w['end'] += FECHO_T0
lines = load_lines(words) + load_lines(fecho)
DUR = FECHO_T0 + 4.4
BS = 1.45
BEAT = 60 / 95
SKIN, LINE = '#FFCC99', '#1B4332'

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
    """abre grupo transladado/escalado; devolve False se invisível."""
    if s <= 0.01 or a <= 0.01:
        return False
    ctx.save(); ctx.translate(x, y); ctx.scale(s, s); ctx.push_group()
    return True

def endg(ctx, a):
    ctx.pop_group_to_source(); ctx.paint_with_alpha(a); ctx.restore()

# ---------- ícones dos sentidos (desenhos próprios, simples) ----------
def eye(ctx, t=0.0):
    ctx.save(); ctx.scale(1.0, 0.62); ctx.arc(0, 0, 70, 0, 2 * math.pi); ctx.restore()
    fill_stroke(ctx, '#FFFFFF', LINE, 6)
    dx = 10 * math.sin(t * 1.5)
    ctx.arc(dx, 0, 32, 0, 2 * math.pi); fill_stroke(ctx, '#4FA9F5', LINE, 4)
    ctx.arc(dx, 0, 15, 0, 2 * math.pi); ctx.set_source_rgba(0.1, 0.1, 0.1, 1); ctx.fill()
    ctx.arc(dx + 9, -10, 7, 0, 2 * math.pi); ctx.set_source_rgba(1, 1, 1, 1); ctx.fill()
    for k in range(5):
        ang = math.pi + 0.35 + k * 0.6
        x0, y0 = 70 * math.cos(ang), 43 * math.sin(ang)
        ctx.move_to(x0, y0); ctx.line_to(x0 * 1.25, y0 * 1.25 - 10)
        ctx.set_source_rgba(*hexc(LINE)); ctx.set_line_width(6); ctx.stroke()

def ear(ctx, t=0.0):
    ctx.move_to(-10, 70); ctx.curve_to(-60, 70, -55, -75, 5, -75)
    ctx.curve_to(60, -75, 65, -10, 30, 15); ctx.curve_to(10, 35, 25, 70, -10, 70); ctx.close_path()
    fill_stroke(ctx, SKIN, LINE, 6)
    ctx.move_to(-15, 35); ctx.curve_to(-30, 0, -15, -45, 10, -45); ctx.curve_to(35, -45, 35, -10, 15, 5)
    ctx.set_source_rgba(*hexc('#E0A070')); ctx.set_line_width(7); ctx.stroke()
    for k in range(3):  # ondinhas de som
        r = 90 + k * 22 + 6 * math.sin(t * 6)
        ctx.arc(-20, 0, r, -0.5, 0.5)
        ctx.set_source_rgba(*hexc('#7B5CD6', 0.8 - k * 0.2)); ctx.set_line_width(6); ctx.stroke()

def nose(ctx, t=0.0):
    ctx.move_to(0, -70); ctx.curve_to(15, -40, 30, 0, 50, 25); ctx.curve_to(65, 50, 35, 65, 15, 55)
    ctx.curve_to(5, 65, -5, 65, -15, 55); ctx.curve_to(-35, 65, -65, 50, -50, 25)
    ctx.curve_to(-30, 0, -15, -40, 0, -70); ctx.close_path()
    fill_stroke(ctx, SKIN, LINE, 6)
    for dx in (-20, 20):
        ctx.save(); ctx.translate(dx, 45); ctx.scale(1, 0.6); ctx.arc(0, 0, 9, 0, 2 * math.pi); ctx.restore()
        ctx.set_source_rgba(*hexc('#8D5A3C')); ctx.fill()

def tongue(ctx, t=0.0):
    ctx.move_to(-70, -15); ctx.curve_to(-40, 15, 40, 15, 70, -15)
    ctx.curve_to(60, 50, -60, 50, -70, -15); ctx.close_path()
    fill_stroke(ctx, '#7A1F2B', LINE, 6)
    wig = 4 * math.sin(t * 8)
    ctx.move_to(-32, 15); ctx.curve_to(-35, 70 + wig, 35, 70 + wig, 32, 15); ctx.close_path()
    fill_stroke(ctx, '#FF7E9D', '#C2185B', 4)
    ctx.move_to(0, 18); ctx.line_to(0, 45 + wig)
    ctx.set_source_rgba(*hexc('#C2185B')); ctx.set_line_width(4); ctx.stroke()
    ctx.move_to(-70, -15); ctx.curve_to(-40, -45, 40, -45, 70, -15)
    ctx.set_source_rgba(*hexc('#E57373')); ctx.set_line_width(12); ctx.stroke()

def hand(ctx, t=0.0, back=False):
    specs = [(-78, -10, -0.9, 34, 70), (-40, -70, 0.12, 30, 92), (-6, -76, 0.0, 30, 102),
             (28, -70, -0.1, 30, 94), (58, -56, -0.25, 26, 72)]
    for (fx, fy, r, fw, fl) in specs:
        ctx.save(); ctx.translate(fx, fy); ctx.rotate(r)
        rrect(ctx, -fw / 2, -fl, fw, fl + 30, fw / 2); fill_stroke(ctx, SKIN, LINE, 5)
        ctx.restore()
    rrect(ctx, -75, -70, 150, 140, 50); fill_stroke(ctx, SKIN, LINE, 5)
    ctx.move_to(-40, 10); ctx.curve_to(-20, 30, 20, 30, 40, 5)
    ctx.set_source_rgba(*hexc('#E0A070')); ctx.set_line_width(4); ctx.stroke()

ICONS = [eye, ear, nose, tongue, hand]
COLS = ['#4FA9F5', '#7B5CD6', '#FF9F43', '#FF7EB6', '#6BCB4F']

def icon(ctx, k, x, y, s, a, t, ring=True):
    if not grp(ctx, x, y, s, a):
        return
    if ring:
        ctx.arc(0, 0, 80, 0, 2 * math.pi); fill_stroke(ctx, '#FFFFFF', COLS[k], 8)
        ctx.scale(0.72, 0.72)
    if k == 4:
        ctx.translate(0, 22); ctx.scale(0.8, 0.8)
    ICONS[k](ctx, t)
    endg(ctx, a)

# ---------- objetos ----------
def bird(ctx, x, y, s, a, t):
    if not grp(ctx, x, y + 8 * math.sin(t * 5), s, a):
        return
    ctx.save(); ctx.scale(1.15, 1); ctx.arc(0, 0, 55, 0, 2 * math.pi); ctx.restore()
    fill_stroke(ctx, '#FFD93D', LINE, 6)
    ctx.save(); ctx.rotate(-0.4 * abs(math.sin(t * 8))); ctx.move_to(-10, 0)
    ctx.curve_to(-60, -10, -70, 30, -20, 30); ctx.close_path(); fill_stroke(ctx, '#FFB300', LINE, 5); ctx.restore()
    ctx.move_to(58, -8); ctx.line_to(92, 2); ctx.line_to(58, 14); ctx.close_path(); fill_stroke(ctx, '#FF9F43', LINE, 4)
    ctx.arc(30, -18, 9, 0, 2 * math.pi); ctx.set_source_rgba(0.1, 0.1, 0.1, 1); ctx.fill()
    ctx.arc(33, -21, 3, 0, 2 * math.pi); ctx.set_source_rgba(1, 1, 1, 1); ctx.fill()
    endg(ctx, a)

def bread(ctx, x, y, s, a, t):
    if not grp(ctx, x, y, s, a):
        return
    for k in range(3):  # fumacinha do cheiro
        ox = -40 + k * 40
        ctx.move_to(ox, -70)
        for j in range(1, 6):
            ctx.line_to(ox + 12 * math.sin(t * 4 + j + k), -70 - j * 22)
        ctx.set_source_rgba(1, 1, 1, 0.85); ctx.set_line_width(9); ctx.stroke()
    rrect(ctx, -110, -60, 220, 110, 55); fill_stroke(ctx, '#D99A4E', '#6E4329', 6)
    for dx in (-50, 0, 50):
        ctx.move_to(dx - 18, -30); ctx.line_to(dx + 18, 0)
        ctx.set_source_rgba(*hexc('#F5D29A')); ctx.set_line_width(8); ctx.stroke()
    endg(ctx, a)

def lollipop(ctx, x, y, s, a, t):
    if not grp(ctx, x, y, s, a):
        return
    rrect(ctx, -7, 20, 14, 120, 7); fill_stroke(ctx, '#FFFFFF', LINE, 4)
    ctx.arc(0, 0, 62, 0, 2 * math.pi); fill_stroke(ctx, '#FF7EB6', LINE, 6)
    ctx.rotate(t * 1.5)
    for i in range(60):
        ang = i * 0.35; r = 2 + i * 0.95
        ctx.line_to(r * math.cos(ang), r * math.sin(ang))
    ctx.set_source_rgba(1, 1, 1, 0.9); ctx.set_line_width(9); ctx.stroke()
    endg(ctx, a)

def pretzel_salt(ctx, x, y, s, a, t):
    """Saleiro (salgado)."""
    if not grp(ctx, x, y, s, a):
        return
    rrect(ctx, -45, -30, 90, 110, 20); fill_stroke(ctx, '#FFFFFF', LINE, 6)
    ctx.arc(0, -30, 45, math.pi, 2 * math.pi); ctx.close_path(); fill_stroke(ctx, '#B0BEC5', LINE, 6)
    for dx, dy in [(-15, -52), (0, -62), (15, -52)]:
        ctx.arc(dx, dy, 5, 0, 2 * math.pi); ctx.set_source_rgba(*hexc(LINE)); ctx.fill()
    text(ctx, 'sal', 0, 28, 40, '#1B4332', None)
    endg(ctx, a)

def ice(ctx, x, y, s, a, t):
    if not grp(ctx, x, y, s, a):
        return
    ctx.rotate(0.12 * math.sin(t * 2))
    rrect(ctx, -60, -60, 120, 120, 22); fill_stroke(ctx, '#D7F0FF', '#4FA9F5', 7)
    rrect(ctx, -40, -42, 30, 50, 12); ctx.set_source_rgba(1, 1, 1, 0.9); ctx.fill()
    for k in range(3):
        star(ctx, -80 + k * 80, -85 - 10 * math.sin(t * 3 + k), 12, '#FFFFFF', 0.9)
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
    sc = pop(t, t0, 0.35)
    if grp(ctx, x, y, max(sc, .01), a):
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

def row(ctx, t, a, times, labels, size=40, pulse=None):
    for k in range(5):
        s = pop(t, times[k] - 0.15, 0.3)
        if pulse is not None and pulse[k] <= t <= pulse[k] + 0.5:
            s *= 1 + 0.18 * math.sin(math.pi * (t - pulse[k]) / 0.5)
        icon(ctx, k, ROW_X[k], ROW_Y, 1.0 * s, a, t)
        card(ctx, ROW_X[k], ROW_Y + 118, 195, 62, labels[k], size, COLS[k], '#FFFFFF', a, s)

def chorus(ctx, t, k):
    c0, c1 = W_('cinco', 1 + 2 * (k - 1)), W_('cinco', 2 + 2 * (k - 1))
    tv = [W_(w, k) for w in ('ver', 'ouvir', 'cheirar', 'provar', 'tocar')]
    to = [W_('olho', k), W_('orelha', k), W_('nariz', 1 + k), W_('língua', 1 + 2 * (k - 1)), W_('pele', 1 + 2 * (k - 1))]
    end = W_('brincar', k) + 1.0
    # título
    big_text(ctx, t, c0 - 0.2, tv[0] - 0.1, '5 SENTIDOS!', 540, 300, 120)
    # verbos
    a = win(t, tv[0] - 0.25, to[0] - 0.2)
    if a > 0:
        row(ctx, t, a, tv, ['VER', 'OUVIR', 'CHEIRAR', 'PROVAR', 'TOCAR'], 40)
    # partes do corpo
    a = win(t, to[0] - 0.2, c1 - 0.15)
    if a > 0:
        row(ctx, t, a, [to[0] - 1] * 5, ['OLHO', 'ORELHA', 'NARIZ', 'LÍNGUA', 'PELE'], 40, pulse=to)
    # cinco pra brincar
    a = win(t, c1 - 0.2, end)
    if a > 0:
        big_text(ctx, t, c1 - 0.2, end, '5', 540, 300, 260, '#FFFFFF')
        for i in range(5):
            ang = -math.pi / 2 + i * 2 * math.pi / 5 + t * 0.8
            icon(ctx, i, 540 + 330 * math.cos(ang), 330 + 150 * math.sin(ang),
                 0.75 * pop(t, c1 - 0.1 + i * 0.1, 0.3), a, t)
        notes_float(ctx, t, c1, end)

def draw_frame(ctx, t):
    sky(ctx, t)
    clouds(ctx, t)
    X = 540
    mouth = singing(t, lines)
    sw, bo = dance(t) if t >= 2.4 else dance(t, 0.05)
    ground(ctx, t)

    if t < 2.4:  # abertura
        bia(ctx, X, GROUND, t, BS, 1.0, *dance(t, 0.06), wave=abs(math.sin(t * 4)))
        a = pop(t, 0.2, 0.6)
        ctx.save(); ctx.translate(540, 280); ctx.scale(max(a, 0.01), max(a, 0.01))
        text(ctx, 'Os Cinco', 0, -70, 120, '#FFFFFF', '#1B4332', 16)
        text(ctx, 'Sentidos', 0, 70, 130, '#FF9F43', '#1B4332', 16)
        ctx.restore()
        caption(ctx, t, lines); watermark(ctx)
        return

    # ---------- estrofe 1 (atrás e na frente da Bia) ----------
    tO, tE, tN, tS = W_('olhos'), W_('orelhas'), W_('nariz', 1), W_('são')
    if tO - 0.3 <= t <= tE - 0.15:
        a = win(t, tO - 0.3, tE - 0.15)
        flower(ctx, 900, 520, 2.6 * pop(t, tO - 0.1, 0.4), a)
        flower(ctx, 960, 680, 1.6 * pop(t, tO + 0.2, 0.4), a, '#B388FF')
    if tE - 0.15 <= t <= tN - 0.1:
        a = win(t, tE - 0.15, tN - 0.1)
        bird(ctx, 900, 540, 1.3 * pop(t, tE, 0.4), a, t)
        for i in range(3):
            note(ctx, 790 + i * 100, 400 - 20 * math.sin(t * 4 + i), 1.1, a * clamp((t - tE - 0.3) / 0.3),
                 ['#7B5CD6', '#FF7EB6', '#4FA9F5'][i])
    if tN - 0.1 <= t <= tS - 0.2:
        a = win(t, tN - 0.1, tS - 0.2)
        bread(ctx, 905, 580, 1.2 * pop(t, tN, 0.4), a, t)

    bia(ctx, X, GROUND, t, BS, 1.0, sw, bo, mouth, wave=abs(math.sin(t * 4)) if t > FECHO_T0 else 0)

    for (k, t0, t1, lbl) in [(0, tO, tE, 'VER'), (1, tE, tN, 'OUVIR'), (2, tN, tS, 'CHEIRAR')]:
        a = win(t, t0 - 0.3, t1 - 0.15)
        if a > 0:
            icon(ctx, k, 210, 470, 1.5 * pop(t, t0 - 0.3, 0.35), a, t)
            card(ctx, 540, 250, 420, 100, lbl, 72, COLS[k], '#FFFFFF', a, pop(t, t0 - 0.2, 0.3))
    if tS - 0.2 <= t <= W_('cinco', 1) - 0.25:
        a = win(t, tS - 0.2, W_('cinco', 1) - 0.25)
        row(ctx, t, a, [W_('meus') + i * 0.25 for i in range(5)], ['VER', 'OUVIR', 'CHEIRAR', 'PROVAR', 'TOCAR'], 40)
        big_text(ctx, t, W_('preste') - 0.2, W_('cinco', 1) - 0.25, 'Atenção!', 540, 600 - 420, 90, '#FFFFFF')

    chorus(ctx, t, 1)

    # ---------- estrofe 2 ----------
    tL, tP, tAb, tM = W_('língua', 2), W_('pele', 2), W_('um'), W_('meu')
    if tL - 0.3 <= t <= tP - 0.15:
        a = win(t, tL - 0.3, tP - 0.15)
        icon(ctx, 3, 210, 470, 1.5 * pop(t, tL - 0.3, 0.35), a, t)
        card(ctx, 540, 250, 420, 100, 'PROVAR', 72, COLS[3], '#FFFFFF', a, pop(t, tL - 0.2, 0.3))
        lollipop(ctx, 905, 430, 1.0 * pop(t, W_('doce') - 0.2, 0.35), a, t)
        card(ctx, 905, 590, 220, 70, 'doce', 50, '#FFFFFF', '#C2185B', a, pop(t, W_('doce') - 0.1, 0.3))
        pretzel_salt(ctx, 905, 790, 1.0 * pop(t, W_('salgado') - 0.2, 0.35), a, t)
        card(ctx, 905, 930, 240, 70, 'salgado', 50, '#FFFFFF', '#37474F', a, pop(t, W_('salgado') - 0.1, 0.3))
    if tP - 0.15 <= t <= tAb - 0.1:
        a = win(t, tP - 0.15, tAb - 0.1)
        icon(ctx, 4, 210, 470, 1.5 * pop(t, tP - 0.2, 0.35), a, t)
        card(ctx, 540, 250, 420, 100, 'TOCAR', 72, COLS[4], '#FFFFFF', a, pop(t, tP - 0.1, 0.3))
        sun(ctx, 905, 470, 70 * pop(t, W_('quentinho') - 0.2, 0.35), t, a)
        card(ctx, 905, 600, 260, 70, 'quentinho', 46, '#FFFFFF', '#E65100', a, pop(t, W_('quentinho') - 0.1, 0.3))
        ice(ctx, 905, 800, 1.0 * pop(t, W_('gelado') - 0.2, 0.35), a, t)
        card(ctx, 905, 930, 220, 70, 'gelado', 50, '#FFFFFF', '#1565C0', a, pop(t, W_('gelado') - 0.1, 0.3))
    if tAb - 0.1 <= t <= tM - 0.2:
        a = win(t, tAb - 0.1, tM - 0.2)
        big_text(ctx, t, tAb - 0.1, tM - 0.2, 'Abraço!', 540, 250, 110, '#FFFFFF')
        for i, (hx, hy) in enumerate([(170, 520), (910, 520), (250, 850), (830, 850), (130, 700), (950, 700)]):
            heart(ctx, hx, hy - 10 * math.sin(t * 3 + i), 1.0 * pop(t, tAb + i * 0.15, 0.35), a,
                  ['#FF5C8A', '#FF7EB6', '#E53935'][i % 3])
        if t >= W_('carinho') - 0.2:
            icon(ctx, 4, 540, 420, 0.9 * pop(t, W_('carinho') - 0.2, 0.3), a, t)
    if tM - 0.2 <= t <= W_('cinco', 3) - 0.25:
        a = win(t, tM - 0.2, W_('cinco', 3) - 0.25)
        big_text(ctx, t, tM - 0.2, W_('cinco', 3) - 0.25, 'Que esperto!', 540, 250, 100)
        for i, (sx, sy) in enumerate([(140, 450), (330, 520), (760, 520), (950, 450), (200, 750), (880, 750)]):
            star(ctx, sx, sy, 38 * pop(t, tM + i * 0.15, 0.3), '#FFD93D', a, rot=t * 2 + i)
        notes_float(ctx, t, tM, W_('cinco', 3) - 0.25)

    chorus(ctx, t, 2)

    # ---------- final ----------
    tv = [W_('vejo', 2), W_('escuto', 2), W_('cheiro'), W_('provo', 2), W_('toco')]
    c5 = W_('cinco', 5)
    a = win(t, tv[0] - 0.25, FECHO_T0 + 0.3)
    if a > 0:
        row(ctx, t, a, tv, ['VEJO', 'ESCUTO', 'CHEIRO', 'PROVO', 'TOCO'], 40)
        if t >= c5 - 0.1:
            for i, (sx, sy) in enumerate([(140, 650), (330, 720), (760, 720), (950, 650)]):
                star(ctx, sx, sy, 36 * pop(t, c5 + i * 0.12, 0.3), '#FFD93D', a, rot=t * 2 + i)
    confetti(ctx, t, c5, DUR)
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
