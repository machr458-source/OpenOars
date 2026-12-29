# The ten wishes of porovnani.py made the way the clip Raise the Oars was made: right English for the picture, FLUX draws a sharp first picture, LTX gets the pattern that worked there: static camera, who and where, one slow action, what moves around, no motion blur. Faces repaired.
# The sentences are written by hand: this shows what LTX can do when it is asked well. Row D is the same, but every sentence is written by the program itself from the Czech wish: translator, the small AI corrects it and writes the motion (mala.py, 'oprav' and 'pohyb'). Results in hotovo/porovnani: C_XX_1.mp4, D_XX_1.mp4, jako_klip.jpg (B | C | D, start and end of each), mala_vety.json; log jako_klip.txt. What exists is not made again.
import os, sys, time, shutil, json
sys.argv = sys.argv[:1]; import night as G, numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont
from zvuk import postavy, mala; import porovnani
v, N = G.v, G.N; HERE = os.path.dirname(os.path.abspath(__file__)); D = os.path.join(v.OUT, 'porovnani'); os.makedirs(D, exist_ok=True); P = lambda n: os.path.join(D, n); END = ' Slow calm natural movement, no motion blur, sharp fine detail.'; FACE = ' Sharp detailed realistic face with clear eyes.'
WISH = [('An old farm woman in a headscarf throws grain to a flock of hens in a farmyard, wooden barn behind her.', 'The woman slowly lowers her hand and lets the grain fall. The hens on the left and right walk, peck at the ground and lift their heads. Her apron moves gently in the breeze.'),
        ('A brown bear stands on all fours in a meadow at sunset, its whole body in view, seen from the side.', 'The bear slowly turns its head and takes one calm step forward. Its fur and the tall grass on both sides move in the light wind.'),
        ('Two dogs play with one red ball on a sandy beach, the sea behind them.', 'The dog on the left slowly pushes the ball with its nose, the dog on the right wags its tail and leans towards it. Small waves roll in behind them.'),
        ('A firefighter in a helmet and a reflective coat carries a ladder on his shoulder along a wet street at night in the rain, seen at medium distance.', 'The firefighter walks forward with slow steady steps and holds the ladder firmly on his shoulder. Rain falls everywhere, the reflections on the wet street tremble.'),
        ('A black steam locomotive with a passenger train arrives at a small railway station covered with snow.', 'The locomotive slowly rolls forward along the track, its wheels turn. White steam rises from the chimney and drifts to one side, light snow falls.'),
        ('A teapot, two cups and a cake stand on a wooden table by a window.', 'Thin steam slowly rises from the cups. The light from the window softly changes. Everything on the table stays in its place.'),
        ('A metal lathe in a workshop cuts a rotating steel shaft, shiny metal chips around the cutting tool, close view.', 'The steel shaft spins steadily in the machine, the cutting tool slowly moves along it and thin metal chips curl away and fall down.'),
        ('A blue tractor pulls a plough across a brown field, a village church stands far in the background.', 'The tractor slowly drives forward and the plough behind it turns the soil. Light dust rises behind the wheels, the clouds drift slowly.'),
        ('The outside wall of a house with one window, a white roller shutter covers the upper half of the glass, the lower half of the glass is free.', 'The white roller shutter slowly slides straight down in front of the glass. The wall and the window frame stay in their place.'),
        ('A white lighthouse on a rocky cliff in a storm, high waves break against the rocks, dark clouds.', 'High waves slowly roll in from the left, break against the rocks and white spray rises. The dark clouds drift across the sky. The lighthouse stands firm.')]
def ask(i): e, go = WISH[i]; return 'Static camera, locked shot. ' + e + ' ' + go + END + FACE * (i in (0, 3))   # one line = one scene
def say(*x): s = time.strftime('%H:%M:%S ') + ' '.join(map(str, x)); print(s, flush=True); open(os.path.join(HERE, 'jako_klip.txt'), 'a', encoding='utf-8').write(s + '\n')
def at(p, k): c = cv2.VideoCapture(p); n = int(c.get(7)); c.set(1, int((n - 1) * k)); return Image.fromarray(np.ascontiguousarray(c.read()[1][:, :, ::-1]))
def own():                                                                         # [[English sentence, whole prompt]] by the small AI
    f = P('mala_vety.json')
    if not os.path.exists(f):
        E = [v.english(w) for w in porovnani.WISH]; A = [a or e for a, e in zip(v.dream([[w, e, 'oprav'] for w, e in zip(porovnani.WISH, E)], print), E)]; M = v.dream([[a, '', 'pohyb'] for a in A], print); assert len(M) == len(A) == len(E) and all(M), 'the small AI did not answer'; json.dump([[a, mala.shot(a, m, i in (0, 3))] for i, (a, m) in enumerate(zip(A, M))], open(f, 'w', encoding='utf-8'), indent=1)
    return json.load(open(f, encoding='utf-8'))
def calmer():                                                                      # row E: the wishes of row D once more, the movements the small AI made up are thrown away (mala.calm) and the dictionary has the last word; the same pictures where the sentence is the same
    f = P('mala_vety_e.json')
    if not os.path.exists(f):
        A = [v.sure(w, a) for w, (a, _) in zip(porovnani.WISH, own())]; M = v.dream([[a, '', 'pohyb'] for a in A], print); assert len(M) == len(A) and all(M), 'the small AI did not answer'; json.dump([[a, mala.shot(a, mala.calm(a, m) or mala.STILL, i in (0, 3)), m] for i, (a, m) in enumerate(zip(A, M))], open(f, 'w', encoding='utf-8'), indent=1)
    R = [x[:2] for x in json.load(open(f, encoding='utf-8'))]
    for i, ((a, _), (b, _)) in enumerate(zip(R, own())):
        if a == b and os.path.exists(P('fluxd_%02d.png' % i)) and not os.path.exists(P('fluxe_%02d.png' % i)): shutil.copy(P('fluxd_%02d.png' % i), P('fluxe_%02d.png' % i))
    return R
def main():
    if os.name == 'nt': import ctypes; ctypes.windll.kernel32.SetThreadExecutionState(0x80000001)
    v.halt_all(); say('LIKE THE CLIP'); L = {'C': [[e, ask(i)] for i, (e, _) in enumerate(WISH)]}
    try: L['D'] = own(); [say('  D', i, t) for i, (_, t) in enumerate(L['D'])]
    except Exception as x: say('D cannot be made', repr(x)[:300])
    try: L['E'] = calmer(); [say('  E', i, t) for i, (_, t) in enumerate(L['E'])]
    except Exception as x: say('E cannot be made', repr(x)[:300])
    J = [dict(popis=e.rstrip('. ') + '.' + postavy.LOOK, seed=500 + i, w=1344, h=768, out=P('flux%s_%02d.png' % (k.lower(), i))) for k in L for i, (e, _) in enumerate(L[k])]; J = [j for j in J if not os.path.exists(j['out'])]
    if J: t = time.time(); postavy.draw(J); say('FLUX', len(J), 'pictures %.1f min' % ((time.time() - t) / 60))
    for k, r in (('C', 1), ('D', 1), ('E', 1)):                                    # whole rows, so that there is something to compare early
        for i, (_, t) in enumerate(L.get(k, ())):
            o = P('%s_%02d_%d.mp4' % (k, i, r))
            if os.path.exists(o): continue
            try: p, m, bad = N.run([N.S_(t, sec=5, img=P('flux%s_%02d.png' % (k.lower(), i)))], quality=G.HD, ai=False, detail=False, faces=True)
            except Exception as x: p, m, bad = '', 0, repr(x)
            if bad: say(k, i, r, 'FAILED', ' '.join(str(bad).split())[-300:]); continue
            shutil.copy(p, o); say(k, i, r, 'ready %.1f min' % m); sheet()
    v.halt_all(); say('LIKE THE CLIP DONE')
def sheet():
    W, H = 400, 229; f = ImageFont.load_default(20); S = Image.new('RGB', (8 * W, 36 + len(WISH) * (H + 6)), 'white'); d = ImageDraw.Draw(S); [d.text((2 * c * W + 8, 8), t, fill='black', font=f) for c, t in enumerate(('B  FLUX + LTX, dnesni zadani', 'C  jako v klipu, vety ode me', 'D  jako v klipu, vety od male AI', 'E  mala AI bez vymyslenych pohybu'))]
    for i in range(len(WISH)):
        for c, n in enumerate(('B_%02d.mp4' % i, 'C_%02d_1.mp4' % i, 'D_%02d_1.mp4' % i, 'E_%02d_1.mp4' % i)):
            if os.path.exists(P(n)): [S.paste(at(P(n), k).resize((W, H)), ((2 * c + j) * W, 36 + i * (H + 6))) for j, k in enumerate((.1, .95))]
    S.save(P('jako_klip.jpg'), quality=90)
if __name__ == '__main__': main()
