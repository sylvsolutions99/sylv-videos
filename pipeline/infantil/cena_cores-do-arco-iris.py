"""Clipe 2: Cores do Arco-Íris (as sete cores e como o arco-íris aparece).
Uso: python3 cena_cores-do-arco-iris.py sheet t1,t2,...|still t|render out.mp4 t0 t1
"""
import sys, json, math
from bia_lib import *
import bia_lib
_card = bia_lib.card
def card(ctx, x, y, w, h, label, size=80, bg='#FFFFFF', fg='#1B4332', a=1.0, s=1.0):
    if s > 0.01:
        _card(ctx, x, y, w, h, label, size, bg, fg, a, s)

words = json.load(open('words.json'))['words']
FECHO_T0 = 80.34
fecho = json.load(open('fecho_words.json'))
for w in fecho:
    w['start'] += FECHO_T0; w['end'] += FECHO_T0
lines = load_lines(words) + load_lines(fecho)
DUR = FECHO_T0 + 4.4
BS = 1.45
BEAT = 60 / 115

COLORS = [('VERMELHO', '#E53935'), ('LARANJA', '#FB8C00'), ('AMARELO', '#FDD835'), ('VERDE', '#43A047'),
          ('AZUL', '#1E88E5'), ('ANIL', '#3949AB'), ('VIOLETA', '#8E24AA')]

def W_(word, n=1):
    c = 0
    for w in words:
        if w['text'].strip(' .,!?').lower() == word.lower():
            c += 1
            if c == n:
                return w['start']
    raise KeyError(word)

def chorus_times(n):
    return [W_('vermelho', n), W_('laranja', n), W_('amarelo', n), W_('verde', n),
            W_('azul', n), W_('anil', n), W_('violeta', n)]

CH = [chorus_times(1), chorus_times(2)]
CH_END = [W_('brilhar', 1) + 1.0, W_('brilhar', 2) + 1.0]

def dance(t, amp=0.10):
    return amp * math.sin(2 * math.pi * t / (2 * BEAT)), 18 * abs(math.sin(math.pi * t / BEAT))

def rainbow(ctx, bands=7.0, sweep=1.0, cx=540, cy=GROUND + 10, R=520, bw=40, a=1.0, hi=-1, t=0.0):
    """Arco-íris com 'bands' faixas visíveis (de fora para dentro), desenhado até 'sweep' (0..1)."""
    if a <= 0.01 or sweep <= 0.01 or bands <= 0.01:
        return
    ctx.save()
    ctx.set_line_cap(cairo.LINE_CAP_BUTT)
    end = math.pi + math.pi * clamp(sweep)
    for i, (_, col) in enumerate(COLORS):
        f = clamp(bands - i)
        if f <= 0:
            break
        r = R - i * bw - bw / 2
        lw = bw * (0.3 + 0.7 * f)
        if i == hi:
            lw *= 1.0 + 0.25 * abs(math.sin(t * 8))
        ctx.arc(cx, cy, r, math.pi, end)
        ctx.set_source_rgba(*hexc(col, a * f))
        ctx.set_line_width(lw + 1)
        ctx.stroke()
    ctx.restore()

def color_card(ctx, t, t0, name, col, x=540, y=300):
    s = pop(t, t0, 0.3)
    fg = '#1B4332' if name == 'AMARELO' else '#FFFFFF'
    card(ctx, x, y, 620, 170, name, 96, col, fg, 1.0, s)

def ray(ctx, x0, y0, x1, y1, col, lw=14, a=1.0, prog=1.0):
    if prog <= 0:
        return
    ctx.save(); ctx.set_line_cap(cairo.LINE_CAP_ROUND)
    ctx.move_to(x0, y0); ctx.line_to(x0 + (x1 - x0) * prog, y0 + (y1 - y0) * prog)
    ctx.set_source_rgba(*hexc(col, a)); ctx.set_line_width(lw); ctx.stroke(); ctx.restore()

def sparkles(ctx, t, t0, t1):
    if not (t0 <= t <= t1):
        return
    al = clamp((t - t0) / 0.3) * clamp((t1 - t) / 0.3)
    for i, (x, y) in enumerate([(150, 520), (930, 560), (260, 300), (820, 420), (540, 220)]):
        s = 0.7 + 0.3 * math.sin(t * 6 + i)
        star(ctx, x, y, 34 * s, '#FFFFFF', al, rot=t + i)

def draw_frame(ctx, t):
    sky(ctx, t)
    clouds(ctx, t)
    X = 540
    mouth = singing(t, lines)
    sw, bo = dance(t) if t >= 20 else dance(t, 0.05)

    if t < 4.1:  # intro
        rainbow(ctx, 7, ease(t / 1.6), t=t)
        bia(ctx, X, GROUND, t, BS, 1.0, *dance(t, 0.06), wave=abs(math.sin(t * 4)))
        a = pop(t, 0.3, 0.6)
        ctx.save(); ctx.translate(540, 290); ctx.scale(max(a, 0.01), max(a, 0.01))
        text(ctx, 'Cores do', 0, -60, 116, '#FFFFFF', '#1B4332', 16)
        text(ctx, 'Arco-Íris', 0, 70, 124, '#FFD93D', '#1B4332', 16)
        ctx.restore()
        if t > 1.2:
            text(ctx, 'com a Bia Broto', 540, 470, 50, '#FFFFFF', '#2E7D32', 8)
        if t > 3.6:
            ctx.set_source_rgba(1, 1, 1, clamp((t - 3.6) / 0.5)); ctx.paint()
        ground(ctx, t)
        caption(ctx, t, lines); watermark(ctx)
        return

    # ---------- fundo por seção ----------
    t_chuva, t_sol, t_arco = W_('chuva', 1), W_('sol', 1), W_('arco', 1)
    t_v2, t_costas, t_olha = W_('luz'), W_('costas'), W_('olha')
    if t < t_v2 - 0.4:
        # estrofe 1 e refrão 1
        rc = clamp((t - 4.0) / 0.4) * (1 - clamp((t - 6.4) / 0.8))
        if rc > 0:
            cloud(ctx, 540, 330, 2.3, rc)
        rain(ctx, t, 4.1, 5.6, 260, 820, 400)
        sun(ctx, 900, 360, 66 * pop(t, t_sol - 0.1, 0.5), t)
        if t < CH[0][0] - 0.3:
            rainbow(ctx, 7, ease((t - t_arco) / 2.2), t=t)
        else:
            k = sum(1 for x in CH[0] if t >= x - 0.1)
            cur = k - 1 if t < W_('são', 2) - 0.2 else -1
            rainbow(ctx, k + clamp((t - CH[0][max(k - 1, 0)]) / 0.3) - 1 if k else 0, 1, hi=cur, t=t)
    elif t < t_costas - 0.3:
        # estrofe 2a: a luz entra na gota e sai em cores
        fa = clamp((t - (t_v2 - 0.4)) / 0.4) * clamp((t_costas - 0.3 - t) / 0.4)
        sun(ctx, 130, 210, 62 * pop(t, t_v2 - 0.3, 0.5), t, fa)
        dx, dy = 470, 300
        t_entra, t_sai = W_('entra'), W_('sai')
        ray(ctx, 200, 235, dx - 55, dy - 5, '#FFFFFF', 22, fa, ease((t - t_entra + 0.6) / 0.8))
        if t > t_entra - 0.8:
            text(ctx, 'LUZ', 300, 185, 56, '#FFFFFF', '#E08A00', 10)
        for i, (_, col) in enumerate(COLORS):
            ray(ctx, dx + 50, dy + 25, 1040, 265 + i * 34, col, 14, fa, ease((t - t_sai - i * 0.12) / 0.7))
        drop(ctx, dx, dy, 2.0 * pop(t, W_('gotinha') - 0.6, 0.4), fa)
        if t > W_('gotinha') - 0.3:
            text(ctx, 'GOTINHA', 720, 195, 56, '#FFFFFF', '#1F6FB5', 10)
    else:
        # sol nas costas, chuva na frente -> arco-íris
        fa = clamp((t - (t_costas - 0.3)) / 0.4)
        sun(ctx, 150, 480, 60 * pop(t, t_costas - 0.2, 0.4), t, fa)
        if t < t_olha:
            text(ctx, 'SOL ATRÁS', 240, 330, 52, '#FFFFFF', '#E08A00', 10)
        t_ch = W_('chuva', 2)
        cf = pop(t, t_ch - 0.3, 0.4) * (1 - clamp((t - (CH[1][0] - 0.5)) / 0.6))
        if cf > 0:
            cloud(ctx, 790, 330, 1.6, cf)
            rain(ctx, t, t_ch - 0.2, CH[1][0] - 1.2, 640, 940, 430)
            if t < t_olha:
                text(ctx, 'CHUVA', 790, 300, 52, '#FFFFFF', '#1F6FB5', 10); text(ctx, 'NA FRENTE', 790, 370, 52, '#FFFFFF', '#1F6FB5', 10)
        if t < CH[1][0] - 0.3:
            rainbow(ctx, 7, ease((t - t_olha) / 2.0), t=t)
        elif t < 70.5:
            k = sum(1 for x in CH[1] if t >= x - 0.1)
            cur = k - 1 if t < W_('são', 3) - 0.2 else -1
            rainbow(ctx, k + clamp((t - CH[1][max(k - 1, 0)]) / 0.3) - 1 if k else 0, 1, hi=cur, t=t)
        else:
            rainbow(ctx, 7, 1, t=t)

    ground(ctx, t)
    wave = abs(math.sin(t * 4)) if t > FECHO_T0 else 0
    bia(ctx, X, GROUND, t, BS, 1.0, sw, bo, mouth, wave=wave)

    # ---------- elementos de ensino ----------
    t_sete = W_('sete', 1)
    if t_sete - 0.2 <= t <= W_('contar') + 0.9:
        card(ctx, 330, 300, 460, 170, '7 CORES', 90, '#FFFFFF', '#1B4332', 1.0, pop(t, t_sete - 0.2))
    sparkles(ctx, t, W_('olhinho') - 0.3, W_('cantar') + 0.8)
    for n in (0, 1):
        ts = CH[n]
        t_sao = W_('são', 2 + n)
        for i, (name, col) in enumerate(COLORS):
            t1 = ts[i + 1] - 0.1 if i < 6 else t_sao - 0.3
            if ts[i] - 0.1 <= t < t1:
                color_card(ctx, t, ts[i] - 0.1, name, col, 440, 300)
        if t_sao - 0.3 <= t <= CH_END[n]:
            card(ctx, 440, 300, 560, 170, '7 CORES!', 96, '#FFFFFF', '#1B4332', 1.0, pop(t, t_sao - 0.3))
    t_o = W_('sete', 4)
    if t_o - 0.2 <= t <= 74.8:
        card(ctx, 540, 300, 520, 170, '7 CORES', 96, '#FFFFFF', '#1B4332', 1.0, pop(t, t_o - 0.2))
    if 74.9 <= t <= 79.5:
        a = clamp((79.5 - t) / 0.4)
        ctx.save(); ctx.translate(540, 300); s = pop(t, 74.9, 0.5); ctx.scale(max(s, .01), max(s, .01))
        ctx.push_group()
        text(ctx, 'ARCO-ÍRIS', 0, 0, 120, '#FFD93D', '#1B4332', 16)
        ctx.pop_group_to_source(); ctx.paint_with_alpha(a); ctx.restore()
    # notas musicais nas pausas
    for a0, a1 in [(69.6, 70.8)]:
        if a0 <= t <= a1:
            al = clamp((t - a0) / 0.3) * clamp((a1 - t) / 0.3)
            for i in range(6):
                ph = ((t - a0) * 0.5 + i / 6) % 1
                note(ctx, 120 + i * 165, 1050 - ph * 500, 1.2, al * (1 - ph),
                     ['#7B5CD6', '#FF7EB6', '#4FA9F5', '#FF9F43'][i % 4])
    confetti(ctx, t, 76.0, DUR)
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
