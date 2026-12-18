"""Biblioteca de desenho do canal Aprendendo de Cedo (Bia Broto).
Tudo desenhado com cairo, 1080x1920, 30 fps. Use em cada clipe com um cena_<slug>.py
que define draw_frame(ctx, t) usando as funções daqui.
"""
import math, json, subprocess, os
import cairocffi as cairo

W, H, FPS = 1080, 1920, 30
GROUND = 1150          # linha do chão (grama)
CAP_Y = 1395           # centro da legenda (fica acima da interface do Shorts)
FONT = "Poppins"
HERE = os.path.dirname(os.path.abspath(__file__))

# ---------- utilidades ----------
def clamp(x, a=0.0, b=1.0):
    return max(a, min(b, x))

def ease(x):
    x = clamp(x)
    return x * x * (3 - 2 * x)

def pop(t, t0, dur=0.35):
    """0 antes de t0; sobe com leve 'mola' até 1."""
    x = (t - t0) / dur
    if x <= 0:
        return 0.0
    if x >= 1:
        return 1.0
    return 1 - math.cos(x * math.pi * 1.5) * (1 - x) ** 1.5

def hexc(h, a=1.0):
    h = h.lstrip('#')
    return (int(h[0:2], 16) / 255, int(h[2:4], 16) / 255, int(h[4:6], 16) / 255, a)

def rrect(ctx, x, y, w, h, r):
    ctx.new_sub_path()
    ctx.arc(x + w - r, y + r, r, -math.pi / 2, 0)
    ctx.arc(x + w - r, y + h - r, r, 0, math.pi / 2)
    ctx.arc(x + r, y + h - r, r, math.pi / 2, math.pi)
    ctx.arc(x + r, y + r, r, math.pi, 3 * math.pi / 2)
    ctx.close_path()

def fill_stroke(ctx, fill, stroke=None, lw=6):
    ctx.set_source_rgba(*hexc(fill) if isinstance(fill, str) else fill)
    if stroke:
        ctx.fill_preserve()
        ctx.set_source_rgba(*hexc(stroke))
        ctx.set_line_width(lw)
        ctx.stroke()
    else:
        ctx.fill()

def text(ctx, s, x, y, size, color='#FFFFFF', outline='#1B4332', ow=10, weight=cairo.FONT_WEIGHT_BOLD, anchor='c'):
    ctx.select_font_face(FONT, cairo.FONT_SLANT_NORMAL, weight)
    ctx.set_font_size(size)
    xb, yb, tw, th, xa, ya = ctx.text_extents(s)
    if anchor == 'c':
        px = x - tw / 2 - xb
    elif anchor == 'l':
        px = x - xb
    else:
        px = x - tw - xb
    py = y + size * 0.35
    ctx.move_to(px, py)
    ctx.text_path(s)
    if outline:
        ctx.set_source_rgba(*hexc(outline))
        ctx.set_line_width(ow)
        ctx.set_line_join(cairo.LINE_JOIN_ROUND)
        ctx.stroke_preserve()
    ctx.set_source_rgba(*hexc(color))
    ctx.fill()
    return tw

def text_width(ctx, s, size, weight=cairo.FONT_WEIGHT_BOLD):
    ctx.select_font_face(FONT, cairo.FONT_SLANT_NORMAL, weight)
    ctx.set_font_size(size)
    return ctx.text_extents(s)[4]

# ---------- cenário ----------
def sky(ctx, t, top='#7EC8F2', bottom='#D7F0FF'):
    g = cairo.LinearGradient(0, 0, 0, GROUND)
    g.add_color_stop_rgba(0, *hexc(top))
    g.add_color_stop_rgba(1, *hexc(bottom))
    ctx.set_source(g)
    ctx.rectangle(0, 0, W, GROUND + 10)
    ctx.fill()

def cloud(ctx, x, y, s=1.0, a=1.0):
    if s <= 0.01 or a <= 0.01:
        return
    ctx.save()
    ctx.translate(x, y)
    ctx.scale(s, s)
    for cx, cy, r in [(-70, 10, 55), (0, -20, 75), (75, 5, 60), (20, 25, 55), (-30, 30, 50)]:
        ctx.arc(cx, cy, r, 0, 2 * math.pi)
        ctx.new_sub_path()
    ctx.set_source_rgba(1, 1, 1, 0.95 * a)
    ctx.fill()
    ctx.restore()

def clouds(ctx, t, a=1.0):
    for i, (y, sp, s) in enumerate([(260, 18, 0.9), (420, 11, 0.7), (180, 7, 0.6)]):
        x = ((t * sp + i * 420) % (W + 400)) - 200
        cloud(ctx, x, y, s, a)

def ground(ctx, t, grass='#6BCB4F', soil='#8B5A3C', soil2='#6E4329'):
    g = cairo.LinearGradient(0, GROUND, 0, H)
    g.add_color_stop_rgba(0, *hexc(soil))
    g.add_color_stop_rgba(1, *hexc(soil2))
    ctx.set_source(g)
    ctx.rectangle(0, GROUND, W, H - GROUND)
    ctx.fill()
    # pedrinhas
    for i in range(14):
        px = (i * 173) % W + 30
        py = GROUND + 120 + (i * 97) % 600
        ctx.arc(px, py, 10 + (i % 3) * 4, 0, 2 * math.pi)
        ctx.set_source_rgba(1, 1, 1, 0.08)
        ctx.fill()
    # grama ondulada
    ctx.move_to(0, GROUND + 30)
    for x in range(0, W + 41, 40):
        ctx.line_to(x, GROUND - 8 + 8 * math.sin(x * 0.05 + t * 2))
    ctx.line_to(W, GROUND + 30)
    ctx.close_path()
    fill_stroke(ctx, grass)
    ctx.rectangle(0, GROUND, W, 30)
    fill_stroke(ctx, grass)

def sun(ctx, x, y, r=80, t=0.0, a=1.0, face=True):
    if r <= 1 or a <= 0.01:
        return
    face = face and r > 40
    ctx.save()
    ctx.translate(x, y)
    ctx.rotate(t * 0.6)
    for i in range(12):
        ang = i * math.pi / 6
        ctx.save()
        ctx.rotate(ang)
        ctx.move_to(r + 12, -10)
        ctx.line_to(r + 48 + 8 * math.sin(t * 4 + i), 0)
        ctx.line_to(r + 12, 10)
        ctx.close_path()
        ctx.set_source_rgba(*hexc('#FFC93C', a))
        ctx.fill()
        ctx.restore()
    ctx.restore()
    ctx.arc(x, y, r, 0, 2 * math.pi)
    ctx.set_source_rgba(*hexc('#FFD93D', a))
    ctx.fill_preserve()
    ctx.set_source_rgba(*hexc('#F4A300', a))
    ctx.set_line_width(6)
    ctx.stroke()
    if face:
        for dx in (-26, 26):
            ctx.arc(x + dx, y - 10, 8, 0, 2 * math.pi)
            ctx.set_source_rgba(0.35, 0.2, 0.1, a)
            ctx.fill()
        ctx.arc(x, y + 8, 26, 0.2 * math.pi, 0.8 * math.pi)
        ctx.set_line_width(6)
        ctx.set_source_rgba(0.35, 0.2, 0.1, a)
        ctx.stroke()

def drop(ctx, x, y, s=1.0, a=1.0, color='#4FA9F5'):
    if s <= 0.01 or a <= 0.01:
        return
    ctx.save()
    ctx.translate(x, y)
    ctx.scale(s, s)
    ctx.move_to(0, -50)
    ctx.curve_to(25, -15, 38, 5, 38, 22)
    ctx.curve_to(38, 45, 20, 58, 0, 58)
    ctx.curve_to(-20, 58, -38, 45, -38, 22)
    ctx.curve_to(-38, 5, -25, -15, 0, -50)
    ctx.close_path()
    ctx.set_source_rgba(*hexc(color, a))
    ctx.fill_preserve()
    ctx.set_source_rgba(*hexc('#1F6FB5', a))
    ctx.set_line_width(5)
    ctx.stroke()
    ctx.arc(-14, 18, 8, 0, 2 * math.pi)
    ctx.set_source_rgba(1, 1, 1, 0.7 * a)
    ctx.fill()
    ctx.restore()

def rain(ctx, t, t0, t1, x0=200, x1=880, y0=330, y1=GROUND):
    if t < t0 or t > t1 + 1.0:
        return
    a = clamp((t - t0) / 0.3) * clamp((t1 + 1.0 - t) / 0.5)
    for i in range(26):
        ph = (i * 0.37) % 1.0
        x = x0 + (i * 137) % (x1 - x0)
        y = y0 + ((t * 1.2 + ph) % 1.0) * (y1 - y0)
        drop(ctx, x, y, 0.35, a)

def soil_mound(ctx, x, y, s=1.0, a=1.0):
    if s <= 0.01 or a <= 0.01:
        return
    ctx.save()
    ctx.translate(x, y)
    ctx.scale(s, s)
    ctx.move_to(-90, 40)
    ctx.curve_to(-70, -40, 70, -40, 90, 40)
    ctx.close_path()
    ctx.set_source_rgba(*hexc('#8B5A3C', a))
    ctx.fill_preserve()
    ctx.set_source_rgba(*hexc('#5A3520', a))
    ctx.set_line_width(6)
    ctx.stroke()
    for dx, dy in [(-35, 10), (10, -5), (40, 18)]:
        ctx.arc(dx, dy, 7, 0, 2 * math.pi)
        ctx.set_source_rgba(*hexc('#5A3520', a))
        ctx.fill()
    ctx.restore()

def flower(ctx, x, y, s=1.0, a=1.0, petal='#FF7EB6', center='#FFD93D'):
    if s <= 0.01 or a <= 0.01:
        return
    ctx.save()
    ctx.translate(x, y)
    ctx.scale(s, s)
    for i in range(6):
        ctx.save()
        ctx.rotate(i * math.pi / 3)
        ctx.scale(1, 1.6)
        ctx.arc(0, -22, 16, 0, 2 * math.pi)
        ctx.restore()
        ctx.set_source_rgba(*hexc(petal, a))
        ctx.fill_preserve()
        ctx.set_source_rgba(*hexc('#D94F8C', a))
        ctx.set_line_width(3)
        ctx.stroke()
    ctx.arc(0, 0, 17, 0, 2 * math.pi)
    ctx.set_source_rgba(*hexc(center, a))
    ctx.fill_preserve()
    ctx.set_source_rgba(*hexc('#E0A800', a))
    ctx.set_line_width(3)
    ctx.stroke()
    ctx.restore()

def star(ctx, x, y, r, color='#FFD93D', a=1.0, rot=0.0):
    if r <= 1:
        return
    ctx.save()
    ctx.translate(x, y)
    ctx.rotate(rot)
    for i in range(10):
        rr = r if i % 2 == 0 else r * 0.45
        ang = -math.pi / 2 + i * math.pi / 5
        (ctx.move_to if i == 0 else ctx.line_to)(rr * math.cos(ang), rr * math.sin(ang))
    ctx.close_path()
    ctx.set_source_rgba(*hexc(color, a))
    ctx.fill_preserve()
    ctx.set_source_rgba(*hexc('#E0A800', a))
    ctx.set_line_width(4)
    ctx.stroke()
    ctx.restore()

def note(ctx, x, y, s=1.0, a=1.0, color='#7B5CD6'):
    if s <= 0.01 or a <= 0.01:
        return
    ctx.save()
    ctx.translate(x, y)
    ctx.scale(s, s)
    ctx.set_source_rgba(*hexc(color, a))
    ctx.save(); ctx.translate(-12, 30); ctx.scale(1.3, 1); ctx.arc(0, 0, 14, 0, 2 * math.pi); ctx.restore()
    ctx.fill()
    ctx.rectangle(2, -40, 8, 72)
    ctx.fill()
    ctx.move_to(10, -40); ctx.curve_to(40, -30, 40, -5, 22, 5); ctx.curve_to(30, -10, 25, -22, 10, -24)
    ctx.fill()
    ctx.restore()

def confetti(ctx, t, t0, t1, n=40):
    if t < t0 or t > t1:
        return
    a = clamp((t - t0) / 0.3) * clamp((t1 - t) / 0.4)
    cols = ['#FF7EB6', '#FFD93D', '#4FA9F5', '#6BCB4F', '#B388FF', '#FF9F43']
    for i in range(n):
        x = (i * 97 + 40 * math.sin(t * 2 + i)) % W
        y = ((t - t0) * (120 + (i * 13) % 160) + (i * 61) % 400) % (GROUND - 250) + 250
        ctx.save()
        ctx.translate(x, y)
        ctx.rotate(t * 3 + i)
        ctx.rectangle(-9, -5, 18, 10)
        ctx.set_source_rgba(*hexc(cols[i % len(cols)], a))
        ctx.fill()
        ctx.restore()

def badge(ctx, x, y, s, label, color='#FF9F43', a=1.0):
    if s <= 0.01 or a <= 0.01:
        return
    """Selo redondo com texto (ex.: +1%)."""
    ctx.save()
    ctx.translate(x, y)
    ctx.scale(s, s)
    for i in range(16):
        ang = i * math.pi / 8
        ctx.line_to(150 * math.cos(ang), 150 * math.sin(ang))
        ctx.line_to(128 * math.cos(ang + math.pi / 16), 128 * math.sin(ang + math.pi / 16))
    ctx.close_path()
    ctx.set_source_rgba(*hexc(color, a))
    ctx.fill_preserve()
    ctx.set_source_rgba(*hexc('#B35C00', a))
    ctx.set_line_width(6)
    ctx.stroke()
    text(ctx, label, 0, 0, 96, '#FFFFFF', '#B35C00', 12)
    ctx.restore()

def card(ctx, x, y, w, h, label, size=80, bg='#FFFFFF', fg='#1B4332', a=1.0, s=1.0):
    """Placa com uma palavra (ensino de palavras, números, cores)."""
    ctx.save()
    ctx.translate(x, y)
    ctx.scale(s, s)
    rrect(ctx, -w / 2, -h / 2, w, h, 36)
    ctx.set_source_rgba(*hexc(bg, a))
    ctx.fill_preserve()
    ctx.set_source_rgba(*hexc('#1B4332', a))
    ctx.set_line_width(8)
    ctx.stroke()
    text(ctx, label, 0, 0, size, fg, None)
    ctx.restore()

# ---------- personagem: Bia Broto ----------
GREEN = '#7DC242'; GREEN_D = '#2E7D32'; STEM = '#6DB33F'

def seed(ctx, x, y, s=1.0, sleeping=True, t=0.0):
    ctx.save()
    ctx.translate(x, y)
    ctx.scale(s, s)
    ctx.save(); ctx.scale(1.35, 1.0); ctx.arc(0, 0, 55, 0, 2 * math.pi); ctx.restore()
    fill_stroke(ctx, '#C68B59', '#7A4A26', 6)
    if sleeping:
        for dx in (-28, 28):
            ctx.arc(dx, -2, 12, 0.15 * math.pi, 0.85 * math.pi)
            ctx.set_source_rgba(0.25, 0.15, 0.08, 1)
            ctx.set_line_width(5)
            ctx.stroke()
    else:
        for dx in (-28, 28):
            ctx.arc(dx, -4, 9, 0, 2 * math.pi)
            ctx.set_source_rgba(0.25, 0.15, 0.08, 1)
            ctx.fill()
    ctx.arc(0, 18, 12, 0.15 * math.pi, 0.85 * math.pi)
    ctx.set_source_rgba(0.25, 0.15, 0.08, 1)
    ctx.set_line_width(5)
    ctx.stroke()
    ctx.restore()
    if sleeping:
        for i in range(3):
            ph = (t * 0.6 + i / 3) % 1.0
            text(ctx, 'z', x + 60 + ph * 60, y - 70 - ph * 140, 40 + i * 10, '#FFFFFF', '#5A3520', 6)

def roots(ctx, x, y, g):
    """Raízes descendo do ponto (x,y); g de 0 a 1."""
    if g <= 0:
        return
    ctx.set_line_cap(cairo.LINE_CAP_ROUND)
    ctx.set_source_rgba(*hexc('#E8D3A8'))
    for dx, ln, w in [(0, 260, 14), (-60, 170, 9), (60, 180, 9), (-30, 120, 6), (35, 130, 6)]:
        L = ln * ease(g)
        ctx.set_line_width(w)
        ctx.move_to(x, y)
        ctx.curve_to(x + dx * 0.3, y + L * 0.3, x + dx, y + L * 0.6, x + dx * 1.2, y + L)
        ctx.stroke()

def bia(ctx, x, y, t, s=1.0, grow=1.0, sway=0.0, bounce=0.0, mouth=0.0, leaves_open=1.0,
        flower_on=0.0, blink=True, wave=0.0):
    """Bia Broto plantada em (x,y) = ponto do chão. grow 0..1 = altura do caule.
    sway em radianos, bounce em px, mouth 0..1 (cantando), flower_on 0..1."""
    if grow <= 0:
        return
    stem_h = 330 * ease(grow) + bounce * ease(grow)
    ctx.save()
    ctx.translate(x, y + 10)
    ctx.scale(s, s)
    ctx.rotate(sway)
    # caule
    ctx.set_line_cap(cairo.LINE_CAP_ROUND)
    ctx.move_to(0, 0)
    ctx.curve_to(-12, -stem_h * 0.4, 12, -stem_h * 0.7, 0, -stem_h)
    ctx.set_source_rgba(*hexc(GREEN_D))
    ctx.set_line_width(42)
    ctx.stroke()
    ctx.move_to(0, 0)
    ctx.curve_to(-12, -stem_h * 0.4, 12, -stem_h * 0.7, 0, -stem_h)
    ctx.set_source_rgba(*hexc(STEM))
    ctx.set_line_width(30)
    ctx.stroke()
    # folhas (cabeça)
    hs = ease(clamp(grow * 1.6 - 0.3)) * (0.35 + 0.65 * ease(leaves_open))
    if hs > 0.01:
        ctx.translate(0, -stem_h)
        ctx.scale(hs, hs)
        for side in (-1, 1):
            ctx.save()
            ctx.translate(side * 88, -55)
            ctx.rotate(side * (0.38 + 0.05 * math.sin(t * 6)) + (side * wave * 0.4 if side == 1 else 0))
            ctx.save(); ctx.scale(1.25, 0.82); ctx.arc(0, 0, 92, 0, 2 * math.pi); ctx.restore()
            fill_stroke(ctx, GREEN, GREEN_D, 9)
            ctx.save(); ctx.scale(1.2, 0.6); ctx.arc(-side * 28, -55, 18, 0, 2 * math.pi); ctx.restore()
            ctx.set_source_rgba(1, 1, 1, 0.55)
            ctx.fill()
            ctx.restore()
        # rosto
        closed = blink and (t % 3.7) < 0.12
        for dx in (-48, 48):
            if closed:
                ctx.move_to(dx - 14, -40); ctx.line_to(dx + 14, -40)
                ctx.set_source_rgba(0.24, 0.13, 0.08, 1); ctx.set_line_width(6); ctx.stroke()
            else:
                ctx.arc(dx, -40, 15, 0, 2 * math.pi)
                ctx.set_source_rgba(0.24, 0.13, 0.08, 1); ctx.fill()
                ctx.arc(dx + 5, -46, 5, 0, 2 * math.pi)
                ctx.set_source_rgba(1, 1, 1, 1); ctx.fill()
            ctx.arc(dx * 1.45, -8, 15, 0, 2 * math.pi)
            ctx.set_source_rgba(*hexc('#FF8FA3', 0.8)); ctx.fill()
        m = clamp(mouth)
        if m > 0.05:
            ctx.save(); ctx.translate(0, -2); ctx.scale(1, 0.4 + 0.9 * m)
            ctx.arc(0, 0, 20, 0, math.pi); ctx.close_path(); ctx.restore()
            fill_stroke(ctx, '#7A1F2B', '#3D1A0E', 4)
        else:
            ctx.arc(0, -8, 24, 0.15 * math.pi, 0.85 * math.pi)
            ctx.set_source_rgba(0.24, 0.13, 0.08, 1); ctx.set_line_width(6); ctx.stroke()
        if flower_on > 0:
            flower(ctx, 70, -150, 1.1 * pop(flower_on, 0, 1))
    ctx.restore()

# ---------- legenda karaokê ----------
def load_lines(words, extra=None):
    """Agrupa palavras em linhas pela pontuação. words: lista {text,start,end}."""
    lines, cur = [], []
    for w in words:
        if w.get('type', 'word') != 'word':
            continue
        cur.append(w)
        if w['text'].rstrip()[-1:] in '.!?' or len(cur) >= 7:
            lines.append(cur); cur = []
    if cur:
        lines.append(cur)
    return lines

def caption(ctx, t, lines, y=CAP_Y, size=64, maxw=960):
    for ln in lines:
        if ln[0]['start'] - 0.25 <= t <= ln[-1]['end'] + 0.35:
            words = [w['text'].strip(' .,!?') if i == len(ln) - 1 else w['text'].strip() for i, w in enumerate(ln)]
            # quebra em até 2 linhas
            full = ' '.join(words)
            rows = [list(range(len(ln)))]
            if text_width(ctx, full, size) > maxw:
                half = len(ln) // 2 + (1 if len(ln) % 2 else 0)
                rows = [list(range(half)), list(range(half, len(ln)))]
            a = clamp((t - ln[0]['start'] + 0.25) / 0.2) * clamp((ln[-1]['end'] + 0.35 - t) / 0.2)
            box_h = 110 * len(rows) + 30
            rrect(ctx, 50, y - box_h / 2, W - 100, box_h, 40)
            ctx.set_source_rgba(0, 0, 0, 0.35 * a); ctx.fill()
            for r, idxs in enumerate(rows):
                ry = y - (len(rows) - 1) * 55 + r * 110
                tw = sum(text_width(ctx, words[i] + ' ', size) for i in idxs)
                xs = {}
                x = W / 2 - tw / 2
                for i in idxs:
                    xs[i] = x
                    x += text_width(ctx, words[i] + ' ', size)
                act = [i for i in idxs if ln[i]['start'] - 0.05 <= t < ln[i]['end']]
                order = [i for i in idxs if i not in act] + act
                for i in order:
                    x = xs[i]
                    w = ln[i]
                    on = w['start'] - 0.05 <= t
                    col = '#FFD93D' if on else '#FFFFFF'
                    sc = 1.0 + 0.07 * (1 - clamp((t - w['start']) / 0.25)) if on and t < w['end'] else 1.0
                    ctx.save()
                    ww = text_width(ctx, words[i], size)
                    ctx.translate(x + ww / 2, ry); ctx.scale(sc, sc)
                    ctx.push_group()
                    text(ctx, words[i], 0, 0, size, col, '#1B4332', 12)
                    ctx.pop_group_to_source(); ctx.paint_with_alpha(a)
                    ctx.restore()
            return

def singing(t, lines):
    """0..1 abertura de boca quando há palavra cantada."""
    for ln in lines:
        for w in ln:
            if w['start'] <= t <= w['end']:
                return 0.5 + 0.5 * abs(math.sin((t - w['start']) * 14))
    return 0.0

# ---------- marca d'água ----------
_WM = None
def watermark(ctx, size=150, margin=40, a=0.9):
    global _WM
    if _WM is None:
        _WM = cairo.ImageSurface.create_from_png(os.path.join(HERE, 'marca_icone.png'))
    s = size / _WM.get_width()
    ctx.save()
    ctx.translate(W - margin - size, margin + 40)
    ctx.scale(s, s)
    ctx.set_source_surface(_WM, 0, 0)
    ctx.paint_with_alpha(a)
    ctx.restore()

# ---------- render ----------
def render(draw_frame, duration, out, start=0.0, end=None, fps=FPS):
    end = duration if end is None else end
    surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H)
    ctx = cairo.Context(surf)
    p = subprocess.Popen(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'bgra',
                          '-s', f'{W}x{H}', '-r', str(fps), '-i', '-', '-c:v', 'libx264', '-preset', 'veryfast',
                          '-crf', '20', '-pix_fmt', 'yuv420p', out], stdin=subprocess.PIPE)
    n0, n1 = int(round(start * fps)), int(round(end * fps))
    for n in range(n0, n1):
        ctx.save()
        draw_frame(ctx, n / fps)
        ctx.restore()
        surf.flush()
        p.stdin.write(bytes(surf.get_data()))
    p.stdin.close()
    p.wait()

def still(draw_frame, t, out):
    surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H)
    ctx = cairo.Context(surf)
    draw_frame(ctx, t)
    surf.write_to_png(out)

def sheet(draw_frame, times, out, cols=4, scale=0.25):
    """Folha de quadros para conferir visualmente."""
    rows = (len(times) + cols - 1) // cols
    sw, sh = int(W * scale), int(H * scale)
    big = cairo.ImageSurface(cairo.FORMAT_ARGB32, sw * cols, sh * rows)
    bc = cairo.Context(big)
    bc.set_source_rgb(1, 1, 1); bc.paint()
    surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H)
    for i, t in enumerate(times):
        ctx = cairo.Context(surf)
        ctx.set_source_rgb(0, 0, 0); ctx.paint()
        draw_frame(ctx, t)
        bc.save()
        bc.translate((i % cols) * sw, (i // cols) * sh)
        bc.scale(scale, scale)
        bc.set_source_surface(surf, 0, 0)
        bc.paint()
        bc.restore()
        text(bc, f'{t:.1f}s', (i % cols) * sw + 60, (i // cols) * sh + 30, 28, '#FF0000', '#FFFFFF', 4)
    big.write_to_png(out)
