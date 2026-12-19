"""Clipe 4: As Vogais (A, E, I, O, U e uma palavra para cada vogal).
Uso: python3 cena_as-vogais.py sheet t1,t2,...|still t|render out.mp4 t0 t1
"""
import sys, json, math, unicodedata, subprocess
from bia_lib import *
import bia_lib
_card = bia_lib.card
def card(ctx, x, y, w, h, label, size=80, bg='#FFFFFF', fg='#1B4332', a=1.0, s=1.0):
    if s > 0.01 and a > 0.01:
        _card(ctx, x, y, w, h, label, size, bg, fg, a, s)

def plain(s):
    s = unicodedata.normalize('NFD', s)
    return ''.join(c for c in s if unicodedata.category(c) != 'Mn')

words = [w for w in json.load(open('words.json'))['words'] if w.get('type', 'word') == 'word']
for w in words:
    core = w['text'].strip(' .,!?')
    if len(core) == 1 and plain(core).upper() in 'AEIOU':   # letra sozinha: legenda sem acento
        w['text'] = w['text'].replace(core, plain(core).upper())
    w['text'] = w['text'].replace('aaar', 'ar').replace('ooo', 'o')
    if w['text'] in ('jardim,', 'ovo,'):   # quebra da legenda no fim do verso
        w['text'] = w['text'][:-1] + '.'
MUS_DUR = float(subprocess.check_output(['ffprobe', '-v', 'error', '-show_entries', 'format=duration',
                                         '-of', 'csv=p=0', 'musica.mp3']).decode())
FECHO_T0 = round(MUS_DUR + 0.3, 2)
fecho = json.load(open('fecho_words.json'))
for w in fecho:
    w['start'] += FECHO_T0; w['end'] += FECHO_T0
lines = load_lines(words) + load_lines(fecho)
DUR = FECHO_T0 + 4.4
BS = 1.45
BEAT = 60 / 118

VOW = 'AEIOU'
VCOL = {'A': '#E53935', 'E': '#FB8C00', 'I': '#43A047', 'O': '#1E88E5', 'U': '#8E24AA'}

def key(w):
    return plain(w['text'].strip(' .,!?')).lower()

def W_(word, n=1):
    c = 0
    for w in words:
        if key(w) == word:
            c += 1
            if c == n:
                return w['start']
    raise KeyError((word, n))

# letras sozinhas: as seguidas de "de" são da estrofe 2; as outras formam os grupos do refrão
CH_GROUPS, V2 = [], []
cur = []
for i, w in enumerate(words):
    k = key(w)
    if len(k) == 1 and k.upper() in VOW and not (i + 1 < len(words) and key(words[i + 1]) == 'bia'):
        nxt = key(words[i + 1]) if i + 1 < len(words) else ''
        if nxt == 'de':
            V2.append((k.upper(), w['start'], key(words[i + 2]) if i + 2 < len(words) else ''))
            continue
        cur.append((k.upper(), w['start'], w['end']))
        if len(cur) == 5:
            CH_GROUPS.append(cur); cur = []
FIRST = words[0]['start']
HAS_V1 = any(key(w) == 'abriu' for w in words)
V1_END = W_('encontrar') + 1.8 if any(key(w) == 'encontrar' for w in words) else CH_GROUPS[0][0][1] - 0.2

def dance(t, amp=0.10):
    return amp * math.sin(2 * math.pi * t / (2 * BEAT)), 18 * abs(math.sin(math.pi * t / BEAT))

def alpha_group(ctx, a):
    ctx.pop_group_to_source(); ctx.paint_with_alpha(a)

# ---------- desenhos ----------
def book(ctx, x, y, s=1.0, open_=1.0, a=1.0):
    if s <= 0.01 or a <= 0.01:
        return
    ctx.save(); ctx.translate(x, y); ctx.scale(s, s); ctx.push_group()
    o = ease(open_)
    # capa de trás
    rrect(ctx, -250 * (0.5 + 0.5 * o), -150, 500 * (0.5 + 0.5 * o), 300, 24)
    fill_stroke(ctx, '#FF7EB6', '#1B4332', 7)
    # páginas
    for side in (-1, 1):
        if side == -1 and o < 0.05:
            continue
        ctx.save(); ctx.scale(-o if side == -1 else 1.0, 1.0)
        ctx.move_to(0, -130); ctx.curve_to(70, -150, 160, -150, 230, -130)
        ctx.line_to(230, 130); ctx.curve_to(160, 110, 70, 110, 0, 130); ctx.close_path()
        fill_stroke(ctx, '#FFFDF5', '#1B4332', 6)
        for r in range(4):
            ctx.move_to(40, -80 + r * 50); ctx.line_to(190, -80 + r * 50)
        ctx.set_source_rgba(*hexc('#BFD8C6')); ctx.set_line_width(6); ctx.stroke()
        ctx.restore()
    ctx.move_to(0, -130); ctx.line_to(0, 130)
    ctx.set_source_rgba(*hexc('#1B4332')); ctx.set_line_width(6); ctx.stroke()
    alpha_group(ctx, a); ctx.restore()

def bee(ctx, x, y, s=1.0, t=0.0, a=1.0):
    if s <= 0.01 or a <= 0.01:
        return
    ctx.save(); ctx.translate(x, y); ctx.scale(s, s); ctx.push_group()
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
    ctx.arc(34, -8, 6, 0, 2 * math.pi); ctx.set_source_rgba(*hexc('#3A2A1A')); ctx.fill()
    ctx.arc(32, 6, 10, 0.1 * math.pi, 0.9 * math.pi); ctx.set_line_width(4); ctx.stroke()
    ctx.arc(46, 6, 6, 0, 2 * math.pi); ctx.set_source_rgba(1, 0.5, 0.6, 0.6); ctx.fill()
    alpha_group(ctx, a); ctx.restore()

def elephant(ctx, x, y, s=1.0, t=0.0, a=1.0):
    if s <= 0.01 or a <= 0.01:
        return
    G, L = '#A9B4C2', '#1B4332'
    ctx.save(); ctx.translate(x, y); ctx.scale(s, s); ctx.push_group()
    for lx in (-70, -20, 30, 75):  # pernas
        rrect(ctx, lx - 20, 30, 40, 80, 14); fill_stroke(ctx, G, L, 5)
    ctx.save(); ctx.scale(1.3, 0.9); ctx.arc(0, 0, 100, 0, 2 * math.pi); ctx.restore()
    fill_stroke(ctx, G, L, 6)
    # rabinho
    ctx.move_to(-128, -10); ctx.curve_to(-150, 0, -150, 20, -140, 40)
    ctx.set_source_rgba(*hexc(L)); ctx.set_line_width(5); ctx.stroke()
    # cabeça
    ctx.arc(120, -50, 70, 0, 2 * math.pi); fill_stroke(ctx, G, L, 6)
    # tromba balançando
    sw = 12 * math.sin(t * 4)
    ctx.move_to(165, -40); ctx.curve_to(215, -10, 215 + sw, 50, 190 + sw, 90)
    ctx.set_source_rgba(*hexc(L)); ctx.set_line_width(36); ctx.set_line_cap(cairo.LINE_CAP_ROUND); ctx.stroke_preserve()
    ctx.set_source_rgba(*hexc(G)); ctx.set_line_width(26); ctx.stroke()
    ctx.set_line_cap(cairo.LINE_CAP_BUTT)
    # orelha
    ctx.save(); ctx.translate(85, -45); ctx.scale(0.75, 1.0); ctx.arc(0, 0, 55, 0, 2 * math.pi); ctx.restore()
    fill_stroke(ctx, '#C7D0DB', L, 5)
    ctx.arc(140, -70, 9, 0, 2 * math.pi); ctx.set_source_rgba(*hexc(L)); ctx.fill()
    ctx.arc(150, -40, 10, 0, 2 * math.pi); ctx.set_source_rgba(1, 0.55, 0.65, 0.6); ctx.fill()
    alpha_group(ctx, a); ctx.restore()

def island(ctx, x, y, s=1.0, t=0.0, a=1.0):
    if s <= 0.01 or a <= 0.01:
        return
    ctx.save(); ctx.translate(x, y); ctx.scale(s, s); ctx.push_group()
    ctx.save(); ctx.scale(2.4, 0.5); ctx.arc(0, 60, 100, 0, 2 * math.pi); ctx.restore()
    fill_stroke(ctx, '#4FA9F5', '#1E6FB8', 5)
    for i in range(3):  # ondinhas
        wx = -170 + i * 150 + 10 * math.sin(t * 3 + i)
        ctx.move_to(wx, 50); ctx.curve_to(wx + 15, 40, wx + 30, 40, wx + 45, 50)
    ctx.set_source_rgba(1, 1, 1, 0.8); ctx.set_line_width(5); ctx.stroke()
    ctx.move_to(-120, 40); ctx.curve_to(-80, -30, 80, -30, 120, 40); ctx.close_path()
    fill_stroke(ctx, '#F4D58D', '#B8860B', 5)
    # coqueiro
    ctx.move_to(-10, 0); ctx.curve_to(-20, -80, 10, -150, 30, -190)
    ctx.set_source_rgba(*hexc('#8B5A3C')); ctx.set_line_width(20); ctx.stroke()
    for ang in (-2.6, -1.9, -1.2, -0.5, 0.2):
        ctx.save(); ctx.translate(30, -190); ctx.rotate(ang + 0.05 * math.sin(t * 2))
        ctx.move_to(0, 0); ctx.curve_to(40, -30, 90, -20, 110, 10); ctx.curve_to(80, 0, 40, 5, 0, 0)
        fill_stroke(ctx, '#6BCB4F', '#2E7D32', 4); ctx.restore()
    alpha_group(ctx, a); ctx.restore()

def egg(ctx, x, y, s=1.0, t=0.0, a=1.0):
    if s <= 0.01 or a <= 0.01:
        return
    ctx.save(); ctx.translate(x, y); ctx.rotate(0.08 * math.sin(t * 5)); ctx.scale(s, s); ctx.push_group()
    ctx.move_to(0, -120); ctx.curve_to(70, -120, 95, 20, 85, 50); ctx.curve_to(70, 110, -70, 110, -85, 50)
    ctx.curve_to(-95, 20, -70, -120, 0, -120); ctx.close_path()
    fill_stroke(ctx, '#FFF4DC', '#1B4332', 6)
    ctx.save(); ctx.translate(-35, -50); ctx.scale(0.5, 1); ctx.arc(0, 0, 18, 0, 2 * math.pi); ctx.restore()
    ctx.set_source_rgba(1, 1, 1, 0.9); ctx.fill()
    alpha_group(ctx, a); ctx.restore()

def grapes(ctx, x, y, s=1.0, t=0.0, a=1.0):
    if s <= 0.01 or a <= 0.01:
        return
    ctx.save(); ctx.translate(x, y); ctx.scale(s, s); ctx.push_group()
    ctx.move_to(0, -110); ctx.curve_to(5, -140, 15, -150, 25, -160)
    ctx.set_source_rgba(*hexc('#6E4329')); ctx.set_line_width(9); ctx.stroke()
    ctx.save(); ctx.translate(40, -120); ctx.rotate(-0.4); ctx.scale(1, 0.55); ctx.arc(0, 0, 40, 0, 2 * math.pi); ctx.restore()
    fill_stroke(ctx, '#6BCB4F', '#2E7D32', 4)
    rows = [(-3, -90), (-2, -40), (-1, 10), (0, 60)]
    for r, (n, yy) in enumerate([(4, -80), (3, -30), (2, 20), (1, 70)]):
        for i in range(n):
            gx = (i - (n - 1) / 2) * 50
            ctx.arc(gx, yy, 30, 0, 2 * math.pi); fill_stroke(ctx, '#8E44AD', '#4A148C', 4)
            ctx.arc(gx - 9, yy - 10, 7, 0, 2 * math.pi); ctx.set_source_rgba(1, 1, 1, 0.5); ctx.fill()
    alpha_group(ctx, a); ctx.restore()

PICS = {'abelha': bee, 'elefante': elephant, 'ilha': island, 'ovo': egg, 'uva': grapes}
PIC_S = {'abelha': 1.5, 'elefante': 0.85, 'ilha': 0.9, 'ovo': 0.95, 'uva': 0.95}
PIC_Y = {'abelha': 340, 'elefante': 330, 'ilha': 390, 'ovo': 340, 'uva': 370}

def letter_row(ctx, t, grp, t_end, y=330):
    """Cinco placas A E I O U em fila, cada uma aparece quando é cantada."""
    t0 = grp[0][1] - 0.1
    if not (t0 <= t <= t_end):
        return
    fade = clamp((t_end - t) / 0.3)
    for i, (L, ts, te) in enumerate(grp):
        s = pop(t, ts - 0.08, 0.3)
        active = ts - 0.08 <= t <= te + 0.15
        bob = -18 * abs(math.sin((t - ts) * 6)) if active else 6 * math.sin(t * 3 + i)
        card(ctx, 140 + i * 200, y + bob, 180, 200, L, 150, VCOL[L], '#FFFFFF', fade, s * (1.12 if active else 1.0))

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
    sw, bo = dance(t) if t >= FIRST else dance(t, 0.05)

    if t < FIRST - 0.6:  # abertura
        ground(ctx, t)
        bia(ctx, X, GROUND, t, BS, 1.0, *dance(t, 0.06), wave=abs(math.sin(t * 4)))
        a = pop(t, 0.3, 0.6)
        ctx.save(); ctx.translate(540, 300); ctx.scale(max(a, 0.01), max(a, 0.01))
        text(ctx, 'As Vogais', 0, -60, 130, '#FFD93D', '#1B4332', 16)
        ctx.restore()
        if t > 1.2:
            text(ctx, 'com a Bia Broto', 540, 345, 50, '#FFFFFF', '#2E7D32', 8)
        for i, L in enumerate(VOW):
            t0 = 2.0 + i * 0.7
            if t > t0:
                lx = 140 + i * 200
                card(ctx, lx, 470 + 14 * math.sin(t * 3 + i), 150, 160, L, 120, VCOL[L], '#FFFFFF', 1.0, pop(t, t0, 0.3))
        notes_float(ctx, t, 6.0, FIRST - 0.6)
        caption(ctx, t, lines); watermark(ctx)
        return

    ground(ctx, t)
    bia(ctx, X, GROUND, t, BS, 1.0, sw, bo, mouth, wave=abs(math.sin(t * 4)) if t > FECHO_T0 else 0)

    # ---------- estrofe 1: o livro ----------
    if HAS_V1 and FIRST - 0.6 <= t < V1_END:
        fa = clamp((V1_END - t) / 0.3) * clamp((t - FIRST + 0.6) / 0.3)
        op = clamp((t - W_('abriu') + 0.1) / 0.6)
        book(ctx, 540, 520, 1.0, op, fa)
        tl = W_('letras', 1)
        if t > tl - 0.1:
            for i, L in enumerate(VOW):
                k = clamp((t - tl - i * 0.15) / 0.8)
                lx = 540 + (i - 2) * 190 * ease(k)
                ly = 470 - 230 * ease(k) + 10 * math.sin(t * 4 + i)
                card(ctx, lx, ly, 150, 160, L, 120, VCOL[L], '#FFFFFF', fa, 0.4 + 0.6 * ease(k))
        tc = W_('cinco', 1)
        if t > tc - 0.1:
            badge(ctx, 860, 720, 0.7 * pop(t, tc - 0.1, 0.4), '5', '#FF9F43', fa)
        if any(key(w) == 'encontrar' for w in words) and t > W_('encontrar') - 0.2:
            for i, (sx, sy) in enumerate([(160, 700), (920, 160), (200, 160)]):
                star(ctx, sx, sy, 40 * pop(t, W_('encontrar') - 0.2 + i * 0.12, 0.3), a=fa, rot=t + i)

    # ---------- refrões e final (filas A E I O U) ----------
    for g, grp in enumerate(CH_GROUPS):
        nxt = CH_GROUPS[g + 1][0][1] - 0.15 if g + 1 < len(CH_GROUPS) else FECHO_T0 + 0.4
        last = g == len(CH_GROUPS) - 1
        end = nxt if (last or nxt - grp[-1][2] < 5.0) else grp[-1][2] + 2.6
        if V2 and grp[-1][1] < V2[0][1] < end:
            end = min(end, V2[0][1] - 0.3)
        letter_row(ctx, t, grp, end, 350)
        # texto de apoio embaixo da fila
        if grp[-1][2] < t < end:
            ws = [w for w in words if grp[-1][2] < w['start'] < end]
            txt = None
            if ws and key(ws[0]) == 'as':
                txt = ('VOGAIS!', '#FFD93D')
            elif ws and key(ws[0]) == 'cinco':
                txt = ('5 LETRAS!', '#FFFFFF')
            elif ws and key(ws[0]) == 'ja':
                txt = ('JÁ SEI!', '#FFD93D')
            if txt:
                fa = clamp((end - t) / 0.3)
                s = pop(t, ws[0]['start'] - 0.1, 0.35)
                ctx.save(); ctx.translate(500, 180); ctx.scale(max(s, .01), max(s, .01)); ctx.push_group()
                text(ctx, txt[0], 0, 0, 100, txt[1], '#1B4332', 16)
                alpha_group(ctx, fa); ctx.restore()

    # ---------- estrofe 2: uma palavra para cada vogal ----------
    for j, (L, ts, wd) in enumerate(V2):
        te = V2[j + 1][1] - 0.12 if j + 1 < len(V2) else ts + 2.95
        if ts - 0.12 <= t <= te:
            fa = clamp((te - t) / 0.2)
            card(ctx, 170, 340, 220, 250, L, 190, VCOL[L], '#FFFFFF', fa, pop(t, ts - 0.12, 0.3))
            fn = PICS.get(wd)
            if fn:
                tw = min(next((w['start'] for w in words if w['start'] > ts and key(w) == wd), ts + 0.3), ts + 0.5)
                s = pop(t, tw - 0.15, 0.4)
                fn(ctx, 740, PIC_Y[wd], PIC_S[wd] * s, t, fa)
                if t > tw - 0.15:
                    ctx.push_group()
                    text(ctx, wd.upper(), 450, 190, 66, VCOL[L], '#FFFFFF', 12)
                    alpha_group(ctx, fa)

    # "Vem comigo, aprende": as cinco vogais dançando em roda
    if any(key(w) == 'vem' for w in words):
        tv = W_('vem')
        tn = min([g[0][1] for g in CH_GROUPS if g[0][1] > tv] + [tv + 3]) - 0.15
        if tv - 0.15 <= t <= tn:
            fa = clamp((tn - t) / 0.25)
            s = pop(t, tv - 0.15, 0.4)
            for i, L in enumerate(VOW):
                ang = t * 1.6 + i * 2 * math.pi / 5
                card(ctx, 540 + 380 * math.cos(ang), 400 + 120 * math.sin(ang), 150, 160, L, 120,
                     VCOL[L], '#FFFFFF', fa, s)
            for i, (sx, sy) in enumerate([(540, 250)]):
                star(ctx, sx, sy, 70 * s, '#FFD93D', fa, rot=t)

    # notas nos trechos instrumentais
    gaps = [(a['end'] + 0.4, b['start'] - 0.4) for a, b in zip(words, words[1:]) if b['start'] - a['end'] > 3.0]
    for a0, a1 in gaps:
        notes_float(ctx, t, a0, a1)

    confetti(ctx, t, (W_('sei') if any(key(w) == 'sei' for w in words) else FECHO_T0 - 2), DUR)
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
    elif mode == 'info':
        print('groups', CH_GROUPS); print('v2', V2); print('fecho', FECHO_T0)
    print('ok', DUR)
