# Basic exam of FLUX.2 klein: what it can draw, count, place, write and keep the same. Every picture has questions with a known answer, asked of the small AI; people are also compared with their pattern (keep.py).
# Pictures and overviews (one for each group) in hotovo/flux_basic, points in result.json and flux_basic.txt. What exists is not drawn again.
import os, sys, json, time
import flux as X
import numpy as np
from PIL import Image, ImageDraw
T, v, R = X.T, X.v, X.R; HERE = os.path.dirname(os.path.abspath(__file__)); D = os.path.join(v.OUT, 'flux_basic'); os.makedirs(D, exist_ok=True); P = lambda n: os.path.join(D, n + '.png'); T.D = D
def say(*x): s = time.strftime('%H:%M:%S ') + ' '.join(map(str, x)); print(s, flush=True); open(os.path.join(HERE, 'flux_basic.txt'), 'a', encoding='utf-8').write(s + '\n')
T.say = X.LOG = say
C, B = 'choose_chief_2', 'choose_boy_1'; MAN, BOY = 'Same man as in the reference picture, same face, same beard, same helmet and red cloak. He ', 'Same young man as in the reference picture, same face, same hair, same dark blue shirt. He '
BOTH = 'The bearded man from the first picture and the young man from the second picture, same faces, same clothes. They '
Q = [('things', 'spoon', 'A wooden spoon lies on a stone table.', ['Is there a wooden spoon?']), ('things', 'mill', 'A green vertical milling machine in a workshop, its steel cutter works on a block of iron.', ['Is there a milling machine?']), ('things', 'mower', 'A red lawn mower on cut grass in a garden.', ['Is there a lawn mower?', 'Is the lawn mower red?']), ('things', 'rooster', 'A rooster stands on a wooden fence at sunrise.', ['Is there a rooster?']), ('things', 'shutter', 'A white house with a grey roller shutter half closed over a big window.', ['Is there a roller shutter on the window?']), ('things', 'orca', 'An orca jumps out of a cold blue sea.', ['Is there an orca?']),
     ('colours', 'cars', 'A red car on the left and a blue car on the right on an empty street.', ['Is the car on the left red?', 'Is the car on the right blue?']), ('colours', 'cups', 'A yellow cup, a black book and a green vase on a white table.', ['Is the cup yellow?', 'Is the book black?', 'Is the vase green?']), ('colours', 'coat', 'A woman in a white coat with an orange umbrella walks in the rain.', ['Is the coat white?', 'Is the umbrella orange?']),
     ('counting', 'apples', 'Exactly three red apples on a wooden table.', ['Are there exactly three apples?']), ('counting', 'boats', 'Two small sailing boats on a calm lake.', ['Are there exactly two boats?']), ('counting', 'candles', 'Five burning candles in a row in a dark room.', ['Are there exactly five candles?']),
     ('places', 'catbox', 'A black cat sits under a wooden chair.', ['Is the cat under the chair?']), ('places', 'ball', 'A blue ball lies on top of a cardboard box.', ['Is the ball on top of the box?']), ('places', 'dog', 'A brown dog stands behind a white fence.', ['Is the dog behind the fence?']),
     ('people', 'oldman', 'Close portrait of an old fisherman with a weathered face and a yellow cap.', ['Does the face look natural?', 'Is he wearing a yellow cap?']), ('people', 'hands', 'Close view of two hands holding a wooden spoon.', ['Is a hand holding the spoon?', 'Do the hands look natural?']), ('people', 'group', 'Four Vikings sit around a fire at night and eat, all faces sharp.', ['Are there four people?', 'Do the faces look natural?']), ('people', 'run', 'A woman runs along a beach, whole body in the picture.', ['Is a woman running?', 'Does her body look natural?']),
     ('light', 'night', 'A village street at night in falling snow, warm light in the windows.', ['Is it night?', 'Is it snowing?']), ('light', 'storm', 'A lighthouse in a storm, high waves, lightning in black clouds.', ['Is there lightning?', 'Is there a lighthouse?']), ('light', 'fog', 'A stone bridge in thick morning fog.', ['Is there fog?', 'Is there a bridge?']),
     ('text', 'sign', 'A wooden sign on a post with the text "OPEN OARS".', ['Does the sign say OPEN OARS?']), ('text', 'shop', 'A small shop front with a sign that says "BAKERY".', ['Does the sign say BAKERY?']),
     ('ship', 'side', X.SHIP, ['Is there a Viking ship?', 'Does the ship have one whole sail in the middle?', 'Is there a dragon head on the ship?']), ('ship', 'near', 'The front half of a wooden Viking longship with a carved dragon head, seen close from the side, round shields on the hull.', ['Is there a dragon head on the ship?', 'Are there round shields?']), ('ship', 'above', 'A wooden Viking longship seen from above, oars on both sides, dark sea.', ['Is the ship seen from above?', 'Are there oars?'])]
K = [('chief', 'snow', [C], MAN + 'walks through deep snow in a forest, whole body in the picture.', 'man with a red beard'), ('chief', 'market', [C], MAN + 'stands in a busy market and holds a big fish.', 'man with a red beard'), ('chief', 'close', [C], MAN + 'laughs, very close view of the face.', 'man with a red beard'), ('chief', 'side', [C], MAN + 'looks at the sea, seen from the side.', 'man with a red beard'), ('chief', 'fire', [C], MAN + 'sits beside a campfire at night.', 'man with a red beard'),
     ('boy', 'snow', [B], BOY + 'walks through deep snow in a forest, whole body in the picture.', 'young man'), ('boy', 'map', [B], BOY + 'holds an old paper map with both hands.', 'young man'), ('boy', 'close', [B], BOY + 'is afraid, very close view of the face.', 'young man'), ('boy', 'side', [B], BOY + 'rows a boat, seen from the side.', 'young man'), ('boy', 'spoon', [B], BOY + 'holds a wooden spoon in his right hand and smiles.', 'young man'),
     ('both', 'row', [C, B], BOTH + 'row a wooden boat next to each other.', ''), ('both', 'argue', [C, B], BOTH + 'stand face to face and argue.', ''), ('both', 'bread', [C, B], BOTH + 'break a loaf of bread beside a fire at night.', ''), ('both', 'hill', [C, B], BOTH + 'walk up a green hill, seen from far away.', '')]
def sheet(g, L):                                                                   # one overview of a group, so a person can judge it at a glance
    w, h = 640, 366; n = 2; I = Image.new('RGB', (n * w, -(-len(L) // n) * (h + 34)), (24, 24, 28)); d = ImageDraw.Draw(I)
    for i, (p, t) in enumerate(L): x, y = i % n * w, i // n * (h + 34); I.paste(Image.open(p).convert('RGB').resize((w, h)), (x, y + 34)); d.text((x + 8, y + 10), '%d  %s' % (i + 1, t), fill='white')
    I.save(os.path.join(D, 'sheet_%s.jpg' % g), quality=88)
def main():
    if os.name == 'nt': import ctypes; ctypes.windll.kernel32.SetThreadExecutionState(0x80000001)
    import shutil; v.halt_all(); say('FLUX BASIC, free %.0f GB' % (shutil.disk_usage(D).free / 1e9))
    if shutil.disk_usage(D).free < 14e9 and not os.path.isdir(os.path.join(os.environ['HF_HOME'], 'hub', 'models--unsloth--FLUX.2-klein-4B-GGUF')): return say('not enough space on the disk')
    t = time.time()
    if not T.draw([dict(popis=p + R, seed=50 + i, out=P('%s_%s' % (g, n))) for i, (g, n, p, _) in enumerate(Q)]): return say('FLUX does not work')
    say('%d pictures from words, %.1f min with the download' % (len(Q), (time.time() - t) / 60)); t = time.time()
    T.draw([dict(popis=p + R, predlohy=[X.N(x) for x in m], seed=90 + i, out=P('%s_%s' % (g, n))) for i, (g, n, m, p, _) in enumerate(K)]); say('%d pictures from patterns, %.1f min' % (len(K), (time.time() - t) / 60))
    from zvuk import mala, keep; O = {}; A = [(g, n, q) for g, n, _, L in Q for q in L if os.path.exists(P('%s_%s' % (g, n)))]; r = lambda p: np.asarray(Image.open(p).convert('RGB'))
    for (g, n, q), y in zip(A, mala.see([(r(P('%s_%s' % (g, n))), q) for g, n, q in A])): O.setdefault(g, []).append((n, q, bool(y))); y or say('  NO:', g, n, '-', q)
    for g, n, m, _, w in K:
        for c, w in ([(m[0], w)] if w else [(C, 'man with a red beard'), (B, 'young man in a blue shirt')]):
            if os.path.exists(P('%s_%s' % (g, n))): ok, s, t_ = keep.same(r(X.N(c)), r(P('%s_%s' % (g, n))), w); O.setdefault(g, []).append((n, w, ok)); say('  same:', g, n, w, ok, '%.2f of %.2f' % (s, t_))
    for g in O: say('%-10s %d of %d' % (g, sum(x[2] is True for x in O[g]), len(O[g])))
    json.dump(O, open(os.path.join(D, 'result.json'), 'w'), indent=1); G = {}
    for g, n in [x[:2] for x in Q] + [x[:2] for x in K]: os.path.exists(P('%s_%s' % (g, n))) and G.setdefault(g, []).append((P('%s_%s' % (g, n)), n))
    [sheet(g, L) for g, L in G.items()]; say('FLUX BASIC DONE')
if __name__ == '__main__': main()
