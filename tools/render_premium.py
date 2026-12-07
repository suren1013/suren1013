"""Compose the premium profile from original 3D art and genuine interface captures.

python tools/render_premium.py [--still-only]
Typography is stationary; the hero's sculpture floats gently on a 12-second cycle.
"""
import json
import math
import sys
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont, ImageOps

ROOT = Path(__file__).resolve().parents[1]
ASSETS = ROOT / 'assets'
CONTENT = json.loads((ROOT / 'profile/content.json').read_text(encoding='utf-8-sig'))
INK, PAPER, MUTED, GOLD, LINE = '#111416', '#f0ece3', '#a6aaa9', '#c4ad83', '#34393b'
LANCZOS = Image.Resampling.LANCZOS

def font(size, style='sans'):
    names = {'sans':'segoeui.ttf', 'medium':'segoeuib.ttf', 'serif':'georgia.ttf', 'italic':'georgiai.ttf'}
    fallback = {'sans':'DejaVuSans.ttf', 'medium':'DejaVuSans-Bold.ttf', 'serif':'DejaVuSerif.ttf', 'italic':'DejaVuSerif-Italic.ttf'}
    candidates = [Path('C:/Windows/Fonts') / names[style], Path('/usr/share/fonts/truetype/dejavu') / fallback[style]]
    for path in candidates:
        if path.exists():
            return ImageFont.truetype(str(path), size)
    raise RuntimeError('Install Segoe UI + Georgia or fonts-dejavu-core.')

def text(draw, xy, value, size, fill=PAPER, style='sans'):
    draw.text(xy, value, font=font(size, style), fill=fill, anchor='lt')

def tracked(draw, xy, value, size=18, fill=MUTED, spacing=3):
    x, y = xy
    f = font(size, 'medium')
    for letter in value:
        draw.text((x, y), letter, font=f, fill=fill, anchor='lt')
        x += draw.textlength(letter, font=f) + spacing
    return x

def base(size):
    return Image.new('RGB', size, INK)

def stamp(im, name):
    im.save(ASSETS / (name + '.png'), optimize=True)
    print('Rendered', name, im.size, flush=True)

def hero():
    w, h = 1600, 660
    im = base((w, h))
    d = ImageDraw.Draw(im)
    tracked(d, (72, 52), CONTENT['name'].upper(), 23, PAPER, 6)
    tracked(d, (72, 108), CONTENT['discipline'], 16, MUTED, 2)
    d.line((72, 155, 1528, 155), LINE, 1)
    text(d, (68, 219), CONTENT['headline'][0], 106, PAPER, 'serif')
    text(d, (68, 345), CONTENT['headline'][1], 106, GOLD, 'italic')
    text(d, (76, 505), CONTENT['tagline'], 27, MUTED)
    d.line((72, 594, 1528, 594), LINE, 1)
    tracked(d, (76, 619), 'THERMAL SYSTEMS  /  SIMULATION  /  SOFTWARE', 14, MUTED, 2)
    tracked(d, (1194, 619), 'SUREN1013', 14, GOLD, 3)
    # Keep art isolated from all lettering, including during float extrema.
    art = Image.open(ASSETS / 'continuity-study.png').convert('RGBA').resize((670, 670), LANCZOS)
    def compose(phase):
        frame = im.copy()
        frame.paste(art, (881, -3 + round(8 * math.sin(phase))), art)
        return frame
    still = compose(0)
    stamp(still, 'profile-hero')
    if '--still-only' not in sys.argv:
        # One shared palette avoids typography shimmer from frame-by-frame quantization.
        display_size = (1200, 495)
        palette = still.resize(display_size, LANCZOS).quantize(colors=256)
        frames = [compose(i * math.tau / 240).resize(display_size, LANCZOS).quantize(
            palette=palette, dither=Image.Dither.NONE) for i in range(240)]
        frames[0].save(ASSETS / 'profile-hero.gif', save_all=True, append_images=frames[1:],
                       duration=50, loop=0, optimize=True, disposal=1)
        print('Rendered profile-hero.gif / 12-second loop', flush=True)

    mobile = base((720, 820))
    d = ImageDraw.Draw(mobile)
    tracked(d, (40, 38), CONTENT['name'].upper(), 21, PAPER, 5)
    d.line((40, 91, 680, 91), LINE, 1)
    text(d, (37, 128), CONTENT['headline'][0], 70, PAPER, 'serif')
    text(d, (37, 215), CONTENT['headline'][1], 70, GOLD, 'italic')
    text(d, (40, 319), CONTENT['tagline'], 26, MUTED)
    art = art.resize((510, 510), LANCZOS)
    mobile.paste(art, (108, 321), art)
    d = ImageDraw.Draw(mobile)
    d.line((40, 750, 680, 750), LINE, 1)
    tracked(d, (40, 777), 'MECHANICAL ENGINEERING + COMPUTATION', 14, MUTED, 1.4)
    stamp(mobile, 'profile-hero-mobile')

def project_panel(project, index, mobile=False, source_path=None, save=True):
    w, h = (720, 610) if mobile else (1600, 750)
    im = base((w, h))
    d = ImageDraw.Draw(im)
    if mobile:
        tracked(d, (32, 30), f"0{index} / {project['category']}", 16, GOLD, 1.3)
        for row, line in enumerate(project['headline']):
            text(d, (30, 76 + row * 58), line, 47, PAPER, 'serif')
        box = (32, 231, 656, 320)
        foot_y = 576
    else:
        tracked(d, (64, 52), f"SELECTED WORK  /  0{index}", 17, GOLD, 2.7)
        tracked(d, (64, 202), project['category'], 16, MUTED, 1.8)
        title_size = min(58, int(390 / max(d.textlength(line, font=font(58, 'serif')) for line in project['headline']) * 58))
        for row, line in enumerate(project['headline']):
            text(d, (60, 253 + row * 75), line, title_size, PAPER, 'serif')
        d.line((64, 467, 451, 467), LINE, 1)
        # Project captions remain real Markdown; this is a visual index.
        text(d, (64, 499), project['name'].replace(' Dashboard', ''), 24, MUTED)
        box = (534, 61, 1002, 609)
        foot_y = 702
    x, y, bw, bh = box
    d.rounded_rectangle((x-1, y-1, x+bw+1, y+bh+1), radius=12, fill='#0a0d0f', outline='#42484a', width=1)
    d.line((x, y+30, x+bw, y+30), LINE, 1)
    for n, color in enumerate(('#696152', '#686f68', '#48595c')):
        d.ellipse((x+14+n*15, y+11, x+20+n*15, y+17), fill=color)
    source = Image.open(source_path or (ASSETS / project['image'])).convert('RGB')
    capture = ImageOps.contain(source, (bw-24, bh-51), LANCZOS)
    im.paste(capture, (x+(bw-capture.width)//2, y+37+(bh-49-capture.height)//2))
    d = ImageDraw.Draw(im)
    tracked(d, (32 if mobile else 64, foot_y), 'APPLICATION WALKTHROUGH / DEC 2026', 13 if mobile else 15, MUTED, 1.5)
    if not mobile:
        tracked(d, (1203, foot_y), 'VIEW PROJECT', 15, GOLD, 1.5)
    if not mobile:
        d.line((1385, foot_y+14, 1398, foot_y+1), fill=GOLD, width=2)
        d.line((1388, foot_y+1, 1398, foot_y+1, 1398, foot_y+11), fill=GOLD, width=2)
    name = 'project-' + project['id'] + ('-mobile' if mobile else '')
    if save:
        stamp(im, name)
    return im

if __name__ == '__main__':
    hero()
    for index, project in enumerate(CONTENT['projects'], 1):
        project_panel(project, index)
        project_panel(project, index, mobile=True)
