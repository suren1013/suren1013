"""Validate GitHub's public contribution calendar and render a local landscape."""
import argparse
import io
import json
import os
import re
import tempfile
from datetime import date, datetime, timedelta, timezone
from html.parser import HTMLParser
from pathlib import Path
from urllib.request import Request, urlopen

from PIL import Image, ImageDraw, ImageFont

IST = timezone(timedelta(hours=5, minutes=30))
INK, PAPER, MUTED, GOLD = '#111416', '#f0ece3', '#a6aaa9', '#c4ad83'
OUTPUTS = ('activity-data.json', 'activity-landscape.png', 'activity-summary.md', 'activity-landscape-mobile.png')

def font(size, bold=False):
    candidates = ([Path('C:/Windows/Fonts/arialbd.ttf' if bold else 'C:/Windows/Fonts/arial.ttf')]
                  + [Path('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf' if bold else '/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf')])
    for path in candidates:
        if path.exists():
            return ImageFont.truetype(str(path), size)
    raise RuntimeError('Install Arial or fonts-dejavu-core; readable labels are required.')

class CalendarParser(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.cells = []
        self.tips = {}
        self.tip_id = None
        self.tip_parts = []

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if tag == 'td' and 'data-date' in a:
            self.cells.append(a)
        if tag == 'tool-tip':
            self.tip_id, self.tip_parts = a.get('for'), []

    def handle_data(self, data):
        if self.tip_id:
            self.tip_parts.append(data)

    def handle_endtag(self, tag):
        if tag == 'tool-tip' and self.tip_id:
            if self.tip_id in self.tips:
                raise ValueError('Duplicate contribution tooltip')
            self.tips[self.tip_id] = ''.join(self.tip_parts).strip()
            self.tip_id = None

def parse_calendar(html, today):
    parser = CalendarParser()
    parser.feed(html)
    if not 300 <= len(parser.cells) <= 400:
        raise ValueError('Incomplete or unexpected public calendar')
    days, seen = [], set()
    for cell in parser.cells:
        day = date.fromisoformat(cell['data-date'])
        if day in seen:
            raise ValueError('Duplicate calendar date')
        seen.add(day)
        level = int(cell.get('data-level', '-1'))
        if level not in range(5):
            raise ValueError('Unexpected contribution intensity')
        tip = parser.tips.get(cell.get('id'))
        match = re.match(r'^(No|[\d,]+) contributions? on\b', tip or '')
        if not match:
            raise ValueError('Missing or malformed contribution count tooltip')
        count = 0 if match[1] == 'No' else int(match[1].replace(',', ''))
        if not 0 <= count <= 100000 or (level == 0) != (count == 0):
            raise ValueError('Count and intensity disagree')
        if day <= today:
            days.append({'date': day.isoformat(), 'count': count, 'level': level})
    days.sort(key=lambda x: x['date'])
    if not 300 <= len(days) <= 400:
        raise ValueError('Insufficient dated contribution data')
    for before, after in zip(days, days[1:]):
        if date.fromisoformat(after['date']) - date.fromisoformat(before['date']) != timedelta(days=1):
            raise ValueError('Calendar dates are not contiguous')
    if (today - date.fromisoformat(days[-1]['date'])).days > 14:
        raise ValueError('Public calendar is stale; retain previous artwork')
    return days

def fetch_calendar(username):
    if not re.fullmatch(r'[A-Za-z0-9][A-Za-z0-9-]{0,38}', username):
        raise ValueError('Invalid GitHub username')
    req = Request(f'https://github.com/users/{username}/contributions', headers={
        'User-Agent': 'SurenProfileActivity/2.0', 'Accept': 'text/html', 'Accept-Language': 'en-US'})
    with urlopen(req, timeout=30) as response:
        body = response.read(4_000_001)
    if len(body) > 4_000_000:
        raise ValueError('Unexpected calendar response size')
    return body.decode('utf8')


def calendar_art(data, mobile=False):
    """An isometric calendar; every column maps to one validated public day."""
    width, height = (720, 584) if mobile else (1600, 620)
    image = Image.new('RGB', (width, height), INK)
    draw = ImageDraw.Draw(image)
    margin = 36 if mobile else 64
    def text(x, y, value, size=18, color=PAPER, bold=False):
        draw.text((x, y), value, font=font(size, bold), fill=color, anchor='lt')
    text(margin, 32 if mobile else 42, 'PUBLIC ACTIVITY', 17, GOLD, True)
    text(margin, 78, 'A practice, in progress.', 38 if mobile else 49)
    top = 238 if mobile else 205
    if mobile:
        stats = [(margin, 145, str(data['total']), 'contributions'),
                 (352, 145, str(data['active_days']), 'active days')]
    else:
        stats = [(1085, 49, str(data['total']), 'contributions'),
                 (1350, 49, str(data['active_days']), 'active days')]
    for x, y, value, label in stats:
        text(x, y, value, 43 if mobile else 52, PAPER)
        text(x, y + (49 if mobile else 63), label, 18, MUTED)
    start = date.fromisoformat(data['range_start'])
    start -= timedelta(days=(start.weekday()+1) % 7)
    weeks = (date.fromisoformat(data['range_end'])-start).days // 7 + 1
    # Keep the existing 3D calendar concept, with quieter tones and accurate data.
    factor = (width - margin*2) / (weeks*25 + 92)
    vertical = .8 if mobile else 1.35
    colors = ('#30383a', '#66705e', '#969779', '#b6ad89', '#e2cda6')
    faces = [
        ('#202729', '#171e20', colors[0]),
        ('#414c40', '#303a32', colors[1]),
        ('#656b50', '#494e3e', colors[2]),
        ('#817a59', '#5d5944', colors[3]),
        ('#a18c65', '#736448', colors[4]),
    ]
    columns = []
    seen_months, months = set(), []
    for item in data['days']:
        day = date.fromisoformat(item['date'])
        week, weekday = divmod((day-start).days, 7)
        x = margin + (week*25 + weekday*14)*factor
        y = top + (137 + weekday*8-week*.65)*vertical
        height = (4+item['level']*22)*vertical
        columns.append((y, x, height, item['level']))
        key = (day.year, day.month)
        if key not in seen_months:
            seen_months.add(key)
            months.append((week, day.strftime('%b')))
    for y, x, height, level in sorted(columns):
        left, right, face = faces[level]
        dx, dy = 13*factor, 6*vertical
        a, b, c, d = (x,y-height),(x+dx,y-height-dy),(x+2*dx,y-height),(x+dx,y-height+dy)
        draw.polygon([a,d,(x+dx,y+dy),(x,y)], fill=left)
        draw.polygon([d,c,(x+2*dx,y),(x+dx,y+dy)], fill=right)
        draw.polygon([a,b,c,d], fill=face)
    last_label = -100
    for week, label in months:
        if week-last_label >= (7 if mobile else 3):
            text(margin+(week*25+42)*factor, top+(207-week*.65)*vertical, label, 14 if mobile else 17, MUTED)
            last_label = week
    footer = 449 if mobile else 538
    draw.line((margin, footer-20, width-margin, footer-20), fill='#34393b', width=1)
    text(margin, footer, f"{data['range_start']}  —  {data['range_end']}", 19 if mobile else 20, PAPER)
    text(margin, footer+38, f"Refreshed {data['refreshed_on']} IST · Public calendar", 17, MUTED)
    legend_y = footer+83 if mobile else footer+5
    legend_x = margin if mobile else 1168
    text(legend_x, legend_y, 'Less', 15, MUTED)
    for level, color in enumerate(colors):
        x = legend_x+50+level*25
        draw.rounded_rectangle((x, legend_y, x+17, legend_y+17), radius=2, fill=color)
    text(legend_x+185, legend_y, 'More', 15, MUTED)
    out = io.BytesIO()
    image.save(out, format='PNG', optimize=True)
    return out.getvalue()


def render_landscape(data):
    return calendar_art(data)

def update(username, output_dir, *, fetcher=fetch_calendar, today=None):
    today = today or datetime.now(IST).date()
    days = parse_calendar(fetcher(username),today)
    data={'username':username,'source':f'https://github.com/users/{username}/contributions',
          'refreshed_on':today.isoformat(),'timezone':'Asia/Calcutta','range_start':days[0]['date'],
          'range_end':days[-1]['date'],'total':sum(x['count'] for x in days),
          'active_days':sum(x['count']>0 for x in days),'days':days}
    png=render_landscape(data)  # All fetch/parse/render work precedes any replacement.
    summary=(f"Public contribution calendar for **{username}**: **{data['total']} contributions**, "
             f"**{data['active_days']} active days**, {data['range_start']} through {data['range_end']}. "
             f"Refreshed {data['refreshed_on']} IST. Column heights and colours represent GitHub's intensity levels; "
             "this is activity context, not a measure of engineering quality.\n")
    mobile=render_mobile_landscape(data,png)
    payloads=(json.dumps(data,indent=2).encode()+b'\n',png,summary.encode(),mobile)
    output_dir=Path(output_dir)
    output_dir.mkdir(parents=True,exist_ok=True)
    staged=[]
    try:
        for name,payload in zip(OUTPUTS,payloads):
            with tempfile.NamedTemporaryFile(dir=output_dir,delete=False) as file:
                file.write(payload)
                staged.append((Path(file.name),output_dir/name))
        for temporary,target in staged:
            os.replace(temporary,target)
    finally:
        for temporary,_ in staged:
            temporary.unlink(missing_ok=True)
    return data

def render_mobile_landscape(data, png):
    return calendar_art(data, mobile=True)

if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('--username',default='suren1013')
    parser.add_argument('--output-dir',default='assets')
    args=parser.parse_args()
    data=update(args.username,args.output_dir)
    print(f"Validated {len(data['days'])} days / {data['total']} contributions / {data['active_days']} active days")
