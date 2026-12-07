"""Compose genuine observed application steps into animated premium cards."""
import json
from pathlib import Path
from PIL import Image
from render_premium import ASSETS, CONTENT, LANCZOS, project_panel, base, text, tracked, font, PAPER, GOLD, MUTED, LINE
from PIL import ImageDraw

def render_walkthroughs():
    manifest = json.loads((ASSETS/'walkthroughs/manifest.json').read_text(encoding='utf-8'))
    for index, (project, capture) in enumerate(zip(CONTENT['projects'], manifest['projects']), 1):
        assert project['id'] == capture['id']
        states = [project_panel(project, index, source_path=ASSETS/'walkthroughs'/step['image'], save=False).resize((1200, 562), LANCZOS)
                  for step in capture['steps']]
        # A single palette built from every state keeps the fixed typography stable.
        sample = Image.new('RGB',(1200,562*len(states)))
        for i, state in enumerate(states):
            sample.paste(state,(0,i*562))
        palette = sample.quantize(colors=256)
        frames, durations = [], []
        for i, current in enumerate(states):
            following = states[(i+1)%len(states)]
            frames.append(current.quantize(palette=palette,dither=Image.Dither.NONE))
            durations.append(manifest['hold_ms'])
            for j in range(1,manifest['transition_frames']+1):
                blend = Image.blend(current,following,j/manifest['transition_frames'])
                frames.append(blend.quantize(palette=palette,dither=Image.Dither.NONE))
                durations.append(manifest['frame_ms'])
        frames[0].save(ASSETS/f"project-{project['id']}.gif",save_all=True,append_images=frames[1:],
                       duration=durations,loop=0,optimize=True,disposal=1)
        project_panel(project,index)
        project_panel(project,index,mobile=True)
        print('Walkthrough:',project['id'],sum(durations),'ms',flush=True)

def wrap(draw, value, x, y, width, size=23, color=PAPER):
    words, line = value.split(), ''
    for word in words:
        trial = (line+' '+word).strip()
        if line and draw.textlength(trial,font=font(size)) > width:
            text(draw,(x,y),line,size,color)
            y += size+10
            line = word
        else:
            line = trial
    if line:
        text(draw,(x,y),line,size,color)
        y += size+10
    return y

def render_building(mobile=False):
    b = CONTENT['building']
    im = base((720,640) if mobile else (1600,410))
    d = ImageDraw.Draw(im)
    margin = 36 if mobile else 64
    tracked(d,(margin,34 if mobile else 42),'CURRENTLY BUILDING',17,GOLD,2.5)
    # Stationary small status marker; progress is written, never an invented percentage.
    d.ellipse((margin,85,margin+7,92),fill=GOLD)
    text(d,(margin+19,80),b['status'],19,MUTED)
    text(d,(margin-3,127 if mobile else 133),b['name'],49 if mobile else 63,PAPER,'serif')
    wrap(d,b['summary'],margin,207 if mobile else 229,640 if mobile else 660,23 if mobile else 24,MUTED)
    if mobile:
        d.line((margin,315,684,315),LINE,1)
        y=345
        width=648
    else:
        d.line((795,82,795,335),LINE,1)
        y=104
        width=640
        margin=849
    tracked(d,(margin,y),'LATEST MILESTONE',14,GOLD,2)
    y=wrap(d,b['milestone'],margin,y+31,width,21 if mobile else 24)+20
    tracked(d,(margin,y),'NEXT',14,GOLD,2)
    wrap(d,b['next'],margin,y+30,width,20 if mobile else 23,MUTED)
    d=ImageDraw.Draw(im)
    text(d,(36 if mobile else 64,604 if mobile else 369),'UPDATED '+b['updated_on']+' / '+b['stack'],12 if mobile else 14,MUTED,'medium')
    im.save(ASSETS/('currently-building-mobile.png' if mobile else 'currently-building.png'),optimize=True)
    print('Rendered current-work card',im.size,flush=True)

if __name__=='__main__':
    render_walkthroughs()
    render_building()
    render_building(mobile=True)
