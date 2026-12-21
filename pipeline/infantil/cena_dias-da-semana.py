"""Clipe 9: Os Dias da Semana (domingo a sábado, sete dias, a semana recomeça).
Uso: python3 cena_dias-da-semana.py sheet t1,t2,...|still t|render out.mp4 t0 t1
Música (marchinha) cortada com ffmpeg -ss 6 (8 s de introdução) + fade-in; palavras já deslocadas -6 s em words.json.
Intervalo instrumental de ~8 s entre a estrofe 1 e o refrão 1 (12,4–20,6 s): cartões QUI/SEX/SÁB com "?".
"""
import sys, json, math
from bia_lib import *
import bia_lib
_card = bia_lib.card
def card(ctx, x, y, w, h, label, size=80, bg='#FFFFFF', fg='#1B4332', a=1.0, s=1.0):
    if s > 0.01 and a > 0.01:
        _card(ctx, x, y, w, h, label, size, bg, fg, a, s)

words = json.load(open('words.json'))['words']
MUSIC_DUR = 64.03
FECHO_T0 = MUSIC_DUR + 0.3
fecho = json.load(open('fecho_words.json'))
for w in fecho:
    w['start'] += FECHO_T0; w['end'] += FECHO_T0
def _split(ws):
    out, cur = [], []
    for w in ws:
        cur.append(w)
        tx = w['text'].rstrip()
        if tx[-1:] in '.!?' or tx.lower() in ('quarta,', 'nomes,'):
            out.append(cur); cur = []
    if cur:
        out.append(cur)
    return out
lines = _split(words) + load_lines(fecho)
DUR = FECHO_T0 + 4.4
BS = 1.45
BEAT = 60 / 116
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

DAYS = ['DOMINGO', 'SEGUNDA', 'TERÇA', 'QUARTA', 'QUINTA', 'SEXTA', 'SÁBADO']
KEYS = ['domingo', 'segunda', 'terça', 'quarta', 'quinta', 'sexta', 'sábado']
COL = ['#FF5C5C', '#FF9F43', '#F4C20D', '#6BCB4F', '#4FA9F5', '#7B5CD6', '#FF7EB6']
POS = [(150, 270), (400, 270), (650, 270), (900, 270), (290, 395), (540, 395), (790, 395)]
CW, CH = 230, 92

def day_card(ctx, i, x, y, a, s, t, lit=0.0, label=None, w=CW, h=CH, size=40, wob=0.0):
    if s <= 0.01 or a <= 0.01:
        return
    yy = y - 18 * lit
    if not grp(ctx, x, yy, s * (1 + 0.12 * lit), a):
        return
    ctx.rotate(wob)
    if lit > 0:
        rrect(ctx, -w / 2 - 12, -h / 2 - 12, w + 24, h + 24, 44)
        ctx.set_source_rgba(1, 0.95, 0.4, 0.8 * lit); ctx.fill()
    rrect(ctx, -w / 2, -h / 2, w, h, 30); fill_stroke(ctx, COL[i], LINE, 7)
    text(ctx, label or DAYS[i], 0, 3, size, '#FFFFFF', LINE, 8)
    # número do dia (bolinha)
    ctx.arc(-w / 2 + 6, -h / 2 + 6, 24, 0, 2 * math.pi); fill_stroke(ctx, '#FFFFFF', LINE, 4)
    text(ctx, str(i + 1), -w / 2 + 6, -h / 2 + 8, 30, LINE, None)
    endg(ctx, a)

def q_card(ctx, i, a, s, t):
    x, y = POS[i]
    if not grp(ctx, x, y - 8 * abs(math.sin(t * 3 + i)), s, a):
        return
    rrect(ctx, -CW / 2, -CH / 2, CW, CH, 30); fill_stroke(ctx, '#FFFFFF', LINE, 7)
    ctx.set_dash([]); text(ctx, '?', 0, 3, 64, '#B0B0B0', LINE, 6)
    endg(ctx, a)

def big_text(ctx, t, t0, t1, s_, x, y, size, col='#FFD93D'):
    a = win(t, t0, t1)
    if a <= 0:
        return
    sc = pop(t, t0, 0.35)
    if grp(ctx, x, y, max(sc, .01), a):
        text(ctx, s_, 0, 0, size, col, LINE, 14)
        endg(ctx, a)

def arrow(ctx, x0, y0, x1, y1, k, a, col='#FF9F43', lw=16):
    if k <= 0 or a <= 0:
        return
    xe, ye = x0 + (x1 - x0) * k, y0 + (y1 - y0) * k
    ctx.move_to(x0, y0); ctx.line_to(xe, ye)
    ctx.set_source_rgba(*hexc(col, a)); ctx.set_line_width(lw); ctx.set_line_cap(cairo.LINE_CAP_ROUND); ctx.stroke()
    ang = math.atan2(y1 - y0, x1 - x0)
    ctx.move_to(xe, ye)
    ctx.line_to(xe - 40 * math.cos(ang - 0.5), ye - 40 * math.sin(ang - 0.5))
    ctx.line_to(xe - 40 * math.cos(ang + 0.5), ye - 40 * math.sin(ang + 0.5))
    ctx.close_path(); ctx.fill()

def cycle_arrow(ctx, cx, cy, r, k, a, t):
    """seta circular (a semana recomeça)."""
    if k <= 0 or a <= 0:
        return
    a0 = -math.pi / 2 + t * 1.5
    a1 = a0 + 2 * math.pi * 0.82 * k
    ctx.arc(cx, cy, r, a0, a1)
    ctx.set_source_rgba(*hexc('#FF9F43', a)); ctx.set_line_width(18); ctx.set_line_cap(cairo.LINE_CAP_ROUND); ctx.stroke()
    xe, ye = cx + r * math.cos(a1), cy + r * math.sin(a1)
    tang = a1 + math.pi / 2
    ctx.move_to(xe + 34 * math.cos(tang), ye + 34 * math.sin(tang))
    ctx.line_to(xe + 30 * math.cos(a1), ye + 30 * math.sin(a1))
    ctx.line_to(xe - 30 * math.cos(a1), ye - 30 * math.sin(a1))
    ctx.close_path(); ctx.fill()

def kite(ctx, x, y, s, a, t):
    if not grp(ctx, x + 15 * math.sin(t * 2), y + 10 * math.sin(t * 3), s, a):
        return
    ctx.rotate(0.15 * math.sin(t * 2.5))
    ctx.move_to(0, -90); ctx.line_to(65, 0); ctx.line_to(0, 110); ctx.line_to(-65, 0); ctx.close_path()
    fill_stroke(ctx, '#FFD93D', LINE, 6)
    ctx.move_to(0, -90); ctx.line_to(0, 110); ctx.move_to(-65, 0); ctx.line_to(65, 0)
    ctx.set_source_rgba(*hexc('#FF5C5C')); ctx.set_line_width(5); ctx.stroke()
    ctx.move_to(0, 110)
    for k in range(1, 5):
        ctx.line_to(18 * math.sin(t * 4 + k), 110 + k * 28)
    ctx.set_source_rgba(*hexc(LINE)); ctx.set_line_width(4); ctx.stroke()
    for k in (1, 3):
        ctx.arc(18 * math.sin(t * 4 + k), 110 + k * 28, 9, 0, 2 * math.pi)
        ctx.set_source_rgba(*hexc('#FF7EB6')); ctx.fill()
    endg(ctx, a)

def seven(ctx, t, t0, t1, x=540, y=300):
    a = win(t, t0, t1)
    if a <= 0:
        return
    s = pop(t, t0, 0.4) * (1 + 0.04 * math.sin(t * 6))
    if grp(ctx, x, y, s, a):
        ctx.arc(0, 0, 120, 0, 2 * math.pi); fill_stroke(ctx, '#FF9F43', '#B35C00', 8)
        text(ctx, '7', 0, -8, 150, '#FFFFFF', '#B35C00', 12)
        endg(ctx, a)
        card(ctx, x, y + 120, 300, 70, '7 DIAS', 46, '#FFFFFF', LINE, a, s)

def all_cards(ctx, t, a, t_show, lit_times=None, bounce=None):
    for i in range(7):
        x, y = POS[i]
        s = pop(t, t_show[i] - 0.15, 0.35) if t_show[i] is not None else 0
        if bounce is not None and t >= bounce:
            y -= 14 * abs(math.sin((t - bounce) * 5 + i))
        lit = 0.0
        if lit_times:
            t0 = lit_times[i]; t1 = lit_times[i + 1] if i < 6 else t0 + 0.6
            lit = clamp((t - t0 + 0.1) / 0.12) * clamp((t1 - t) / 0.15) if t0 - 0.1 <= t <= t1 else 0.0
        day_card(ctx, i, x, y, a, s, t, lit)

def chorus(ctx, t, k):
    # ocorrência de cada palavra no refrão k (estrofe 1 usa 'quarta-feira', que não conta como 'quarta')
    idx = {'domingo': (2, 4), 'segunda': (2, 3), 'terça': (2, 3), 'quarta': (1, 3),
           'quinta': (1, 3), 'sexta': (1, 3), 'sábado': (1, 3)}
    tl = [W_(d, idx[d][k - 1]) for d in KEYS]
    tsete = W_('sete', 2 if k == 1 else 3)
    tcanta = W_('canta', k)
    end = W_('animado', k) + 1.0
    a = win(t, tl[0] - 0.4, end)
    if a <= 0:
        return
    a_cards = a
    all_cards(ctx, t, a_cards, tl, lit_times=tl + [tsete], bounce=tsete)
    if t >= tcanta - 0.2:
        for i, (sx, sy) in enumerate([(110, 560), (230, 700), (850, 700), (970, 560)]):
            note(ctx, sx, sy - 20 * math.sin(t * 4 + i), pop(t, tcanta - 0.2 + i * 0.1, 0.3), a,
                 ['#7B5CD6', '#FF5C5C', '#4FA9F5', '#FF9F43'][i])

def draw_frame(ctx, t):
    sky(ctx, t)
    clouds(ctx, t)
    X = 540
    mouth = singing(t, lines)
    sw, bo = dance(t) if t >= 1.8 else dance(t, 0.05)
    ground(ctx, t)
    bia(ctx, X, GROUND, t, BS, 1.0, sw, bo, mouth,
        wave=abs(math.sin(t * 4)) if (t < 1.8 or t > FECHO_T0 or 12.6 < t < 20.4) else 0)

    # ---------- abertura / estrofe 1 ----------
    ts = W_('semana', 1)
    a = win(t, 0.0, ts + 0.2)
    if a > 0:
        s = pop(t, 0.15, 0.6)
        if grp(ctx, 540, 280, s, a):
            text(ctx, 'Os Dias', 0, -60, 120, '#FFFFFF', LINE, 16)
            text(ctx, 'da Semana', 0, 70, 120, '#FFD93D', LINE, 16)
            endg(ctx, a)
    tv = W_('vamos')
    seven(ctx, t, W_('sete', 1) - 0.3, tv + 0.2)
    # contar comigo: 1..7 bolinhas
    tdom1 = W_('domingo', 1)
    a = win(t, tv - 0.2, tdom1 - 0.3)
    if a > 0:
        tc = W_('contar')
        for i in range(7):
            x = 120 + i * 140
            s = pop(t, tc - 0.1 + i * 0.12, 0.25)
            if grp(ctx, x, 320 - 12 * abs(math.sin(t * 5 + i)), s, a):
                ctx.arc(0, 0, 52, 0, 2 * math.pi); fill_stroke(ctx, COL[i], LINE, 6)
                text(ctx, str(i + 1), 0, 2, 60, '#FFFFFF', LINE, 6)
                endg(ctx, a)
    # domingo, segunda, terça, quarta (estrofe 1) e intervalo com "?"
    tv1 = [W_('domingo', 1), W_('segunda', 1), W_('terça', 1), W_('quarta-feira')]
    tch1 = W_('domingo', 2)
    a = win(t, tv1[0] - 0.4, tch1 - 0.5)
    if a > 0:
        tq = W_('também')
        for i in range(4):
            x, y = POS[i]
            if t >= tq + 0.8:
                y -= 14 * abs(math.sin((t - tq) * 4 + i))
            lit = win(t, tv1[i] - 0.1, (tv1[i + 1] if i < 3 else tq + 0.6) - 0.05, 0.12, 0.15)
            day_card(ctx, i, x, y, a, pop(t, tv1[i] - 0.15, 0.35), t, lit)
        tend1 = W_('também') + 0.9
        if t >= tend1:
            for i in range(4, 7):
                q_card(ctx, i, a, pop(t, tend1 + (i - 4) * 0.4, 0.35), t)
            # notas musicais no intervalo
            for i, (sx, sy) in enumerate([(120, 600), (960, 600), (200, 760), (880, 760)]):
                note(ctx, sx, sy - 25 * math.sin(t * 3 + i), pop(t, tend1 + 0.3 + i * 0.2, 0.3), a,
                     ['#7B5CD6', '#FF5C5C', '#4FA9F5', '#FF9F43'][i])

    chorus(ctx, t, 1)

    # ---------- estrofe 2 ----------
    tdep = W_('depois'); tq3 = W_('quarta', 2); tqi = W_('quinta', 2)
    tE = W_('sexta', 2); tsab = W_('sábado', 2); tdomv = W_('domingo', 3); tch2 = W_('domingo', 4)
    a = win(t, tdep - 0.3, tE - 0.4)
    if a > 0:
        day_card(ctx, 3, 250, 300, a, pop(t, tq3 - 0.3, 0.35), t, 0.0, w=330, h=120, size=56)
        arrow(ctx, 430, 300, 640, 300, clamp((t - tq3 - 0.3) / 0.5), a)
        day_card(ctx, 4, 830, 300, a, pop(t, tqi - 0.2, 0.35), t, win(t, tqi - 0.1, tE, 0.15, 0.2), w=330, h=120, size=56)
    a = win(t, tE - 0.3, tsab - 0.4)
    if a > 0:
        wob = 0.18 * math.sin(t * 2 * math.pi / BEAT)
        day_card(ctx, 5, 540, 290, a, pop(t, tE - 0.2, 0.35), t, 0.0, w=380, h=130, size=64, wob=wob)
        for i, (sx, sy) in enumerate([(160, 250), (920, 330), (180, 420)]):
            note(ctx, sx, sy - 20 * math.sin(t * 4 + i), pop(t, W_('dançar') - 0.2 + i * 0.15, 0.3), a,
                 ['#7B5CD6', '#FF5C5C', '#4FA9F5'][i])
    a = win(t, tsab - 0.3, tdomv - 0.4)
    if a > 0:
        day_card(ctx, 6, 400, 290, a, pop(t, tsab - 0.2, 0.35), t, 0.0, w=380, h=130, size=64)
        if t >= W_('brinca') - 0.6:
            kite(ctx, 850, 280, 1.0 * pop(t, W_('brinca') - 0.5, 0.35), a, t)
    a = win(t, tdomv - 0.3, tch2 - 0.4)
    if a > 0:
        cycle_arrow(ctx, 540, 300, 150, clamp((t - tdomv) / 1.2), a, 0)
        day_card(ctx, 6, 250, 300, a, pop(t, tdomv - 0.3, 0.35), t, 0.0, w=260, h=100, size=44)
        day_card(ctx, 0, 830, 300, a, pop(t, tdomv - 0.1, 0.35), t, win(t, tdomv, tch2, 0.15, 0.2), w=280, h=100, size=44)
        if t >= W_('chegar') - 0.2:
            card(ctx, 540, 300, 150, 70, 'DE NOVO!', 30, '#FFFFFF', LINE, a, pop(t, W_('chegar') - 0.2, 0.3))

    chorus(ctx, t, 2)

    # ---------- final ----------
    ts4 = W_('sete', 4)
    a = win(t, ts4 - 0.3, FECHO_T0 + 0.3)
    if a > 0:
        all_cards(ctx, t, a, [ts4 + i * 0.12 for i in range(7)], bounce=W_('recomeçar'))

    confetti(ctx, t, W_('recomeçar'), DUR)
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
