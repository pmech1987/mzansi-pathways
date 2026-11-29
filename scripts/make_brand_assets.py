#!/usr/bin/env python3
"""Regenerates the Mzansi Pathways logo set from ONE geometry definition.

    python3 scripts/make_brand_assets.py

Writes: favicon.svg, logo.svg (horizontal lockup), logo-mono.svg (one colour),
icon-192.png, icon-512.png (rounded, transparent corners), icon-maskable-512.png
(full-bleed, content inside the 80% safe zone), apple-touch-icon.png (180, full-bleed),
og-image.png (1200x630 social/WhatsApp share card).
Needs Pillow only. Idea of the mark (v162, design "A: Sunrise path"): a road climbing a green hill toward a
sun-gold sun, on navy. "Your way forward." It also reads as a person standing under the sun. Flat shapes only,
so it stays clear at 16 px; the road is drawn wide enough to survive tiny sizes.
"""
import math, os
from PIL import Image, ImageDraw, ImageFont

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
NAVY, NAVY2 = '#0e1b3d', '#16285a'
BLUE, GREEN, AMBER, GOLD = '#6ea8ff', '#2fcf8f', '#f2a516', '#ffd24a'
ROAD_W = 9   # road width on the 128 grid (wide enough to see at 16 px)
SUN = (64, 40, 16)                                   # cx, cy, r
HILL = [(22, 108), (53, 61), (64, 75), (75, 61), (106, 108)]
ROAD = [(64, 108), (58, 95), (70, 87), (64, 75)]      # cubic bezier up the middle of the hill
HILL_GREEN, ROAD_WHITE = '#0f8a5f', '#ffffff'


def bez(p, n=60):
    out = []
    for i in range(n + 1):
        t = i / n; u = 1 - t
        out.append((u**3 * p[0][0] + 3 * u * u * t * p[1][0] + 3 * u * t * t * p[2][0] + t**3 * p[3][0],
                    u**3 * p[0][1] + 3 * u * u * t * p[1][1] + 3 * u * t * t * p[2][1] + t**3 * p[3][1]))
    return out


def d(p):
    return 'M%g %g C%g %g, %g %g, %g %g' % (p[0] + p[1] + p[2] + p[3])


def mark_svg(bg=True, mono=None, rounded=True, scale=1.0):
    """Inner SVG elements of the mark. scale<1 shrinks content around the centre (maskable safe zone)."""
    g = 'transform="translate(%g %g) scale(%g)"' % (64 * (1 - scale), 64 * (1 - scale), scale)
    s = ''
    if bg:
        rx = 28 if rounded else 0
        s += '<rect width="128" height="128" rx="%d" fill="%s"/>' % (rx, mono and 'none' or NAVY)
        if not mono:
            s += '<rect width="128" height="128" rx="%d" fill="url(#mpSheen)"/>' % rx
    hill = ' '.join('%g,%g' % q for q in HILL)
    s += '<g %s>' % g
    s += '<circle cx="%g" cy="%g" r="%g" fill="%s"/>' % (SUN[0], SUN[1], SUN[2], mono or AMBER)
    if mono:   # one colour: the road is cut out of the hill so it works on any background
        s += ('<mask id="mpRoad"><rect width="128" height="128" fill="#fff"/><path d="%s" stroke="#000" stroke-width="%d" '
              'stroke-linecap="round" fill="none"/></mask><polygon points="%s" fill="%s" mask="url(#mpRoad)"/>') % (d(ROAD), ROAD_W, hill, mono)
    else:
        s += '<polygon points="%s" fill="%s" stroke="%s" stroke-width="2" stroke-linejoin="round"/>' % (hill, HILL_GREEN, HILL_GREEN)
        s += '<path d="%s" stroke="%s" stroke-width="%d" stroke-linecap="round" fill="none"/>' % (d(ROAD), ROAD_WHITE, ROAD_W)
    s += '</g>'
    return s


DEFS = ('<defs><linearGradient id="mpSheen" x1="0" y1="0" x2="1" y2="1">'
        '<stop offset="0" stop-color="%s" stop-opacity=".0"/><stop offset="1" stop-color="%s" stop-opacity=".9"/>'
        '</linearGradient></defs>') % (NAVY, NAVY2)


def svg(inner, vb='0 0 128 128', label='Mzansi Pathways Emblem', defs=True, extra=''):
    return ('<svg xmlns="http://www.w3.org/2000/svg" viewBox="%s" role="img" aria-label="%s"%s>%s%s</svg>\n'
            % (vb, label, extra, DEFS if defs else '', inner))


def render_png(size, rounded=True, scale=1.0, ss=4):
    S = size * ss; k = S / 128
    im = Image.new('RGBA', (S, S), (0, 0, 0, 0))
    dr = ImageDraw.Draw(im)
    if rounded:
        dr.rounded_rectangle([0, 0, S - 1, S - 1], radius=28 * k, fill=NAVY)
    else:
        dr.rectangle([0, 0, S, S], fill=NAVY)
    # soft sheen toward bottom-right, like the SVG
    sheen = Image.new('RGBA', (S, S), (0, 0, 0, 0)); sp = sheen.load()
    c1 = tuple(int(NAVY2[i:i + 2], 16) for i in (1, 3, 5))
    for y in range(0, S, 2):
        for x in range(0, S, 2):
            a = int(230 * ((x + y) / (2 * S)))
            for dy in (0, 1):
                for dx in (0, 1):
                    if x + dx < S and y + dy < S:
                        sp[x + dx, y + dy] = c1 + (a,)
    mask = Image.new('L', (S, S), 0)
    ImageDraw.Draw(mask).rounded_rectangle([0, 0, S - 1, S - 1], radius=(28 * k if rounded else 0), fill=255)
    im = Image.composite(Image.alpha_composite(im, sheen), im, mask)
    dr = ImageDraw.Draw(im)
    f = lambda x, y: (k * (64 + (x - 64) * scale), k * (64 + (y - 64) * scale))
    cx, cy = f(SUN[0], SUN[1]); rr = SUN[2] * k * scale
    dr.ellipse([cx - rr, cy - rr, cx + rr, cy + rr], fill=AMBER)
    dr.polygon([f(*q) for q in HILL], fill=HILL_GREEN)
    r = ROAD_W * k * scale / 2
    for x, y in bez(ROAD, 500):
        px, py = f(x, y)
        dr.ellipse([px - r, py - r, px + r, py + r], fill=ROAD_WHITE)
    return im.resize((size, size), Image.LANCZOS)



def _load_font(size, weight='regular'):
    candidates = {
        'bold': [
            '/usr/share/fonts/opentype/inter/InterDisplay-Bold.otf',
            '/usr/share/fonts/opentype/inter/Inter-Bold.otf',
            '/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',
            '/usr/share/fonts/truetype/liberation2/LiberationSans-Bold.ttf',
        ],
        'semibold': [
            '/usr/share/fonts/opentype/inter/InterDisplay-SemiBold.otf',
            '/usr/share/fonts/opentype/inter/Inter-SemiBold.otf',
            '/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',
            '/usr/share/fonts/truetype/liberation2/LiberationSans-Bold.ttf',
        ],
        'regular': [
            '/usr/share/fonts/opentype/inter/Inter-Regular.otf',
            '/usr/share/fonts/opentype/inter/InterDisplay-Medium.otf',
            '/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',
            '/usr/share/fonts/truetype/liberation2/LiberationSans-Regular.ttf',
        ],
    }
    for fp in candidates.get(weight, candidates['regular']):
        if os.path.isfile(fp):
            try:
                return ImageFont.truetype(fp, size)
            except Exception:
                pass
    return ImageFont.load_default()


def render_og_image():
    """Render a crisp 1200x630 WhatsApp/OpenGraph share card in the app's navy & sun-gold palette."""
    W_OG, H_OG = 1200, 630
    im = Image.new('RGBA', (W_OG, H_OG), NAVY)
    # Subtle diagonal navy sheen matching the emblem
    sheen = Image.new('RGBA', (W_OG, H_OG), (0, 0, 0, 0))
    sp = sheen.load()
    c1 = tuple(int(NAVY2[i:i + 2], 16) for i in (1, 3, 5))
    for y in range(0, H_OG, 2):
        for x in range(0, W_OG, 2):
            a = int(215 * ((x / W_OG + y / H_OG) / 2))
            for dy in (0, 1):
                for dx in (0, 1):
                    if x + dx < W_OG and y + dy < H_OG:
                        sp[x + dx, y + dy] = c1 + (a,)
    im = Image.alpha_composite(im, sheen)
    dr = ImageDraw.Draw(im)

    # Top tri-colour thread (Plan A blue, Plan B green, Plan C sun-gold)
    dr.rectangle([0, 0, 400, 10], fill=BLUE)
    dr.rectangle([400, 0, 800, 10], fill=GREEN)
    dr.rectangle([800, 0, W_OG, 10], fill=AMBER)

    # Subtle outer card frame for clean preview borders on light & dark WhatsApp themes
    dr.rounded_rectangle([36, 36, W_OG - 36, H_OG - 36], radius=28, outline='#263c78', width=2)

    # Emblem on the left
    mark = render_png(240, rounded=True, scale=1.0, ss=3)
    im.alpha_composite(mark, (84, 178))

    # Typography on the right
    f_kicker = _load_font(22, 'semibold')
    f_title = _load_font(68, 'bold')
    f_sub = _load_font(31, 'semibold')
    f_body = _load_font(24, 'regular')
    f_pill = _load_font(21, 'semibold')

    tx = 372
    dr.text((tx, 140), 'SOUTH AFRICAN STUDY, APS & WORK GUIDE', font=f_kicker, fill=GOLD)
    dr.text((tx, 182), 'Mzansi Pathways', font=f_title, fill='#ffffff')
    dr.text((tx, 272), 'Your results. Your options. Your next step.', font=f_sub, fill='#dbe7ff')
    dr.text((tx, 330), 'Enter your Matric marks to compare university, TVET,', font=f_body, fill='#a9bce3')
    dr.text((tx, 364), 'QCTO, bursary & Plan A/B/C routes — privately on your phone.', font=f_body, fill='#a9bce3')

    # Three route / trust pills at bottom-right
    pills = [
        ('100% Free & Offline', '#16355e', '#6ea8ff', '#dbeafe'),
        ('All 11 SA Languages', '#0f3d32', '#2fcf8f', '#d1fae5'),
        ('Private on Your Phone', '#47300d', '#f2a516', '#fef3c7'),
    ]
    px, py = tx, 444
    for label, bg_col, bd_col, fg_col in pills:
        bbox = dr.textbbox((0, 0), label, font=f_pill)
        pw = (bbox[2] - bbox[0]) + 34
        ph = 44
        dr.rounded_rectangle([px, py, px + pw, py + ph], radius=22, fill=bg_col, outline=bd_col, width=2)
        dr.text((px + 17, py + 9), label, font=f_pill, fill=fg_col)
        px += pw + 14

    return im.convert('RGB')

def main():
    w = lambda n, t: open(os.path.join(ROOT, n), 'w', encoding='utf-8', newline='\n').write(t)
    w('favicon.svg', svg(mark_svg()))
    w('logo-mono.svg', svg(mark_svg(bg=False, mono='currentColor'), defs=False, label='Mzansi Pathways emblem (one colour)'))
    # horizontal lockup: mark + wordmark (system font stack; the PNG/SVG mark itself has no font dependency)
    lock = ('<g transform="translate(0 0)">%s</g>'
            '<text x="146" y="62" font-family="Inter,system-ui,-apple-system,Segoe UI,Roboto,sans-serif" font-size="46" font-weight="900" letter-spacing="-1.2" fill="%s">Mzansi Pathways</text>'
            '<text x="148" y="94" font-family="Inter,system-ui,-apple-system,Segoe UI,Roboto,sans-serif" font-size="19" font-weight="600" fill="#5b6785">Your results. Your options. Your next step.</text>'
            ) % (mark_svg(), '#0e1b3d')
    w('logo.svg', svg(lock, vb='0 0 560 128', label='Mzansi Pathways'))
    render_png(192).save(os.path.join(ROOT, 'icon-192.png'), optimize=True)
    render_png(512).save(os.path.join(ROOT, 'icon-512.png'), optimize=True)
    render_png(512, rounded=False, scale=0.8).save(os.path.join(ROOT, 'icon-maskable-512.png'), optimize=True)
    render_png(180, rounded=False, scale=0.9).convert('RGB').save(os.path.join(ROOT, 'apple-touch-icon.png'), optimize=True)
    render_og_image().save(os.path.join(ROOT, 'og-image.png'), optimize=True)
    print('brand assets written')


if __name__ == '__main__':
    main()
