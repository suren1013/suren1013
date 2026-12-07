"""Verify actual animation frames, reading-area stability, timing and wrap continuity."""
from pathlib import Path
import hashlib
from PIL import Image, ImageChops, ImageSequence, ImageStat

ASSETS = Path(__file__).resolve().parents[1] / 'assets'
image = Image.open(ASSETS / 'profile-hero.gif')
frames = [frame.convert('RGB') for frame in ImageSequence.Iterator(image)]
image.seek(0)
durations = [frame.info.get('duration', 0) for frame in ImageSequence.Iterator(image)]
assert image.info.get('loop') == 0, 'Hero must loop'
assert sum(durations) == 12000, 'Hero must have a 12-second cycle'
assert all(duration > 0 and duration % 50 == 0 for duration in durations), 'Expected a 50ms cadence'
# Art lives to the right of x=660. All text and footer are stationary.
for box in [(0, 0, 660, 495), (0, 445, 1200, 495)]:
    hashes = {hashlib.sha256(frame.crop(box).tobytes()).hexdigest() for frame in frames}
    assert len(hashes) == 1, 'Hero reading region changes between frames'
assert len({hashlib.sha256(f.tobytes()).hexdigest() for f in frames}) > 8, 'Hero contains no meaningful motion'
deltas = [sum(ImageStat.Stat(ImageChops.difference(a, b)).mean) for a, b in zip(frames, frames[1:] + frames[:1])]
assert deltas[-1] <= max(deltas[:-1]) + .01, 'Loop boundary jumps'
assert max(deltas) < 1.5, 'Unexpected flash or abrupt frame transition'
print(f'Hero: fixed typography, {len(frames)} encoded frames, 12-second loop, seamless boundary.')
original = Image.open(ASSETS / 'hedron-study.gif')
assert original.info.get('loop') == 0
assert sum(frame.info.get('duration', 0) for frame in ImageSequence.Iterator(original)) == 12000
print('Preserved 3D loop: 12 seconds, infinite repeat; original bytes checked by verify_profile.mjs.')

for name in ('casting','clv','election'):
    animation = Image.open(ASSETS / f'project-{name}.gif')
    frames = [frame.convert('RGB') for frame in ImageSequence.Iterator(animation)]
    animation.seek(0)
    durations = [frame.info.get('duration',0) for frame in ImageSequence.Iterator(animation)]
    assert animation.info.get('loop') == 0
    assert sum(durations) == 12000, name+': expected twelve-second walkthrough'
    assert all(d>0 and d%50==0 for d in durations)
    for box in [(0,0,395,562),(0,0,1200,42),(0,505,1200,562)]:
        hashes = {hashlib.sha256(f.crop(box).tobytes()).hexdigest() for f in frames}
        assert len(hashes)==1, name+': title, caption or frame moves'
    assert len([d for d in durations if d>=3000]) == 3, name+': each step needs reading time'
    changes = [sum(ImageStat.Stat(ImageChops.difference(a,b)).mean) for a,b in zip(frames,frames[1:]+frames[:1])]
    assert changes[-1] <= max(changes[:-1])+.01, name+': abrupt wrap'
    assert (ASSETS/f'project-{name}.gif').stat().st_size < 3*1024*1024, name+': excessive image payload'
    print(f'{name}: three held UI states, fixed typography, smooth transitions, 12s loop.')
