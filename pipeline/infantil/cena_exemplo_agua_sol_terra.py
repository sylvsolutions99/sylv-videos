"""Clipe 1: Água, Sol e Terra (a plantinha cresce).
Uso: python3 cena_agua_sol_terra.py sheet|render
"""
import sys, json, math
from bia_lib import *

words = json.load(open('words.json'))['words']
FECHO_T0 = 70.3
fecho = json.load(open('fecho_words.json'))
for w in fecho:
    w['start'] += FECHO_T0; w['end'] += FECHO_T0
lines = load_lines(words) + load_lines([w for w in fecho if not w['text'].startswith('[')])
DUR = FECHO_T0 + 4.4
BS = 1.45
BEAT = 60 / 110

def W_(word, n=1):
    """tempo de início da n-ésima ocorrência de uma palavra (sem pontuação)."""
    c = 0
    for w in words:
        if w['text'].strip(' .,!?').lower() == word.lower():
            c += 1
            if c == n:
                return w['start']
    raise KeyError(word)

T_AGUA = [W_('Água', i) for i in range(1, 6)]
T_SOL = [W_('sol', i) for i in (1, 2, 4, 5, 6)]
T_TERRA = [W_('terra', i) for i in range(1, 6)]

def dance(t, amp=0.10):
    return amp * math.sin(2 * math.pi * t / (2 * BEAT)), 18 * abs(math.sin(math.pi * t / BEAT))

def chorus_icons(ctx, t, c0, c1):
    if not (c0 - 0.2 <= t <= c1 + 0.4):
        return
    fade = clamp((c1 + 0.4 - t) / 0.4)
    ta = [x for x in T_AGUA if c0 - 0.2 <= x <= c1]
    ts = [x for x in T_SOL if c0 - 0.2 <= x <= c1]
    tt = [x for x in T_TERRA if c0 - 0.2 <= x <= c1]
    def pulse(ts_list):
        p = 0
        for x in ts_list:
            if t >= x:
                p = max(p, 1 - clamp((t - x) / 0.35))
        return 1 + 0.25 * p
    if ta:
        s = pop(t, ta[0]) * pulse(ta)
        drop(ctx, 170, 300, 1.5 * s, fade)
        if s > 0.5: text(ctx, 'ÁGUA', 170, 430, 54, '#FFFFFF', '#1F6FB5', 10)
    if ts:
        s = pop(t, ts[0]) * pulse(ts)
        sun(ctx, 540, 250, 80 * s, t, fade)
        if s > 0.5: text(ctx, 'SOL', 540, 390, 54, '#FFFFFF', '#E08A00', 10)
    if tt:
        s = pop(t, tt[0]) * pulse(tt)
        soil_mound(ctx, 910, 320, 1.2 * s, fade)
        if s > 0.5: text(ctx, 'TERRA', 910, 430, 54, '#FFFFFF', '#5A3520', 10)

def draw_frame(ctx, t):
    # céu: amanhecer no começo, dia depois
    dawn = clamp((t - 6) / 1) * (1 - clamp((t - 22) / 1.5))
    if dawn > 0:
        sky(ctx, t, '#8FA7E0', '#F9D7C4')
        ctx.push_group(); sky(ctx, t); ctx.pop_group_to_source(); ctx.paint_with_alpha(1 - dawn)
    else:
        sky(ctx, t)
    clouds(ctx, t)
    # nuvem de chuva
    rc = clamp((t - 13.8) / 0.6) * (1 - clamp((t - 18.6) / 0.8))
    if rc > 0:
        cloud(ctx, 540, 300, 2.4, rc)
    rain(ctx, t, 14.4, 17.9, 260, 820, 380)
    # sol fixo depois que a folha abre
    if W_('sol', 3) - 0.3 <= t < W_('Água', 3) - 0.3:
        sun(ctx, 850, 360, 75 * pop(t, W_('sol', 3) - 0.3, 0.5), t)
    ground(ctx, t)

    # ---- personagem e cenas ----
    X, Y = 540, GROUND
    mouth = singing(t, lines)
    if t < 6.4:  # intro
        bia(ctx, X, Y, t, BS, 1.0, *dance(t, 0.06), wave=abs(math.sin(t * 4)))
        a = pop(t, 0.3, 0.6)
        ctx.save(); ctx.translate(540, 290); ctx.scale(max(a, 0.01), max(a, 0.01))
        text(ctx, 'Água, Sol', 0, -60, 120, '#FFFFFF', '#1B4332', 16)
        text(ctx, 'e Terra', 0, 70, 120, '#FFD93D', '#1B4332', 16)
        ctx.restore()
        if t > 1.2:
            text(ctx, 'com a Bia Broto', 540, 470, 50, '#FFFFFF', '#2E7D32', 8)
        # fade da intro para a semente
        if t > 5.6:
            ctx.set_source_rgba(1, 1, 1, clamp((t - 5.6) / 0.4)); ctx.paint()
    elif t < 23.0:  # semente dorme, chove, acorda e brota
        awake = t >= W_('acordou') - 0.4
        g = ease((t - (W_('acordou') - 0.2)) / 2.6)
        sd = 1 - clamp((t - 21.5) / 0.6)
        if sd > 0:
            ctx.push_group()
            seed(ctx, X, Y + 110, 1.6, not awake, t)
            ctx.pop_group_to_source(); ctx.paint_with_alpha(sd)
        roots(ctx, X, Y + 110, g * 0.5)
        bia(ctx, X, Y, t, BS, g, mouth=mouth * g)
        if t < 6.8:
            ctx.set_source_rgba(1, 1, 1, 1 - clamp((t - 6.4) / 0.4)); ctx.paint()
    else:
        sw, bo = dance(t)
        fl = 0.0
        tf = W_('florzinha') - 0.2
        if t >= tf:
            fl = t - tf
        lo = 1.0
        tl = W_('folha')
        if W_('caule') <= t < tl + 1.2:
            lo = 0.7 + 0.3 * ease((t - tl) / 1.2)
        up = 0.0
        tc = W_('caule')
        if tc - 0.2 <= t <= tc + 3.0:
            up = 45 * math.sin(math.pi * clamp((t - tc + 0.2) / 3.2))
        # raízes (cortes no solo)
        tr = W_('raiz') - 0.3
        if tr <= t <= tr + 6:
            ra = clamp((tr + 6 - t) / 0.6)
            ctx.push_group(); roots(ctx, X, Y + 25, (t - tr) / 2.2); ctx.pop_group_to_source(); ctx.paint_with_alpha(ra)
            if t < tr + 3:
                text(ctx, 'RAIZ', X - 270, Y + 90, 56, '#FFFFFF', '#5A3520', 10)
        if tc - 0.2 <= t <= tc + 2.8:
            text(ctx, 'CAULE', X - 290, Y - 230, 64, '#FFFFFF', '#2E7D32', 10)
            ctx.save(); ctx.translate(X - 290, Y - 340 - 30 * math.sin(t * 6))
            ctx.move_to(0, -50); ctx.line_to(35, 0); ctx.line_to(-35, 0); ctx.close_path()
            fill_stroke(ctx, '#FFD93D', '#2E7D32', 6); ctx.restore()
        bia(ctx, X, Y, t, BS, 1.0, sw, bo + up, mouth, lo, fl, wave=(abs(math.sin(t * 4)) if t > FECHO_T0 else 0))
        if tl - 0.2 <= t <= tl + 2.4:
            text(ctx, 'FOLHA', X - 260, Y - 760, 70, '#FFFFFF', '#2E7D32', 10)
        if tf <= t <= tf + 2.6:
            text(ctx, 'FLOR', X - 260, Y - 760, 70, '#FFFFFF', '#D94F8C', 10)
        # refrões
        chorus_icons(ctx, t, W_('Água', 1), W_('sorriso', 1) + 0.6)
        chorus_icons(ctx, t, W_('Água', 3), W_('sorriso', 2) + 0.6)
        chorus_icons(ctx, t, W_('Água', 5), 69.6)
        # partes instrumentais: notas musicais
        for a0, a1 in [(32.6, 40.4), (51.8, 56.6)]:
            if a0 <= t <= a1:
                al = clamp((t - a0) / 0.4) * clamp((a1 - t) / 0.4)
                for i in range(6):
                    ph = ((t - a0) * 0.35 + i / 6) % 1
                    note(ctx, 120 + i * 165 + 30 * math.sin(t * 2 + i), 1050 - ph * 700, 1.2, al * (1 - ph),
                         ['#7B5CD6', '#FF7EB6', '#4FA9F5', '#FF9F43'][i % 4])
        confetti(ctx, t, 66.0, DUR)
        # fecho +1%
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
