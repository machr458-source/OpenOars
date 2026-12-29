# The ten wishes of porovnani.py made the way the clip Raise the Oars was made: right English for the picture, FLUX draws a sharp first picture, LTX is told only what moves (never what is already seen), calm movement, camera always named, two tries, faces repaired.
# The sentences are written by hand: this shows what LTX can do when it is asked well. Results in hotovo/porovnani: C_XX_1.mp4, C_XX_2.mp4, jako_klip.jpg (B | C first try | C second try, start and end of each); log jako_klip.txt. What exists is not made again.
import os, sys, time, shutil
sys.argv = sys.argv[:1]; import night as G, numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont
from zvuk import postavy
v, N = G.v, G.N; HERE = os.path.dirname(os.path.abspath(__file__)); D = os.path.join(v.OUT, 'porovnani'); os.makedirs(D, exist_ok=True); P = lambda n: os.path.join(D, n); STILL = ' The camera stays still.'
WISH = [('An old farm woman in a headscarf throws grain to a flock of hens in a farmyard, wooden barn behind her.', 'The woman slowly lowers her hand and lets the grain fall. The hens on the left and right walk, peck at the ground and lift their heads. Her apron moves gently in the breeze.'),
        ('A brown bear stands on all fours in a meadow at sunset, its whole body in view, seen from the side.', 'The bear slowly turns its head and takes one calm step forward. Its fur and the tall grass on both sides move in the light wind.'),
        ('Two dogs play with one red ball on a sandy beach, the sea behind them.', 'The dog on the left slowly pushes the ball with its nose, the dog on the right wags its tail and leans towards it. Small waves roll in behind them.'),
        ('A firefighter in a helmet and a reflective coat carries a ladder on his shoulder along a wet street at night in the rain, seen at medium distance.', 'The firefighter walks forward with slow steady steps and holds the ladder firmly on his shoulder. Rain falls everywhere, the reflections on the wet street tremble.'),
        ('A black steam locomotive with a passenger train arrives at a small railway station covered with snow.', 'The locomotive slowly rolls forward along the track, its wheels turn. White steam rises from the chimney and drifts to one side, light snow falls.'),
        ('A teapot, two cups and a cake stand on a wooden table by a window.', 'Thin steam slowly rises from the cups. The light from the window softly changes. Everything on the table stays in its place.'),
        ('A metal lathe in a workshop cuts a rotating steel shaft, shiny metal chips around the cutting tool, close view.', 'The steel shaft spins quickly in the machine, the cutting tool slowly moves along it and thin metal chips curl away and fall down.'),
        ('A blue tractor pulls a plough across a brown field, a village church stands far in the background.', 'The tractor slowly drives forward and the plough behind it turns the soil. Light dust rises behind the wheels, the clouds drift slowly.'),
        ('The outside wall of a house with one window, a white roller shutter covers the upper half of the glass, the lower half of the glass is free.', 'The white roller shutter slowly slides straight down in front of the glass. The wall and the window frame stay in their place.'),
        ('A white lighthouse on a rocky cliff in a storm, high waves break against the rocks, dark clouds.', 'High waves slowly roll in from the left, break against the rocks and white spray rises. The dark clouds drift across the sky. The lighthouse stands firm.')]
def say(*x): s = time.strftime('%H:%M:%S ') + ' '.join(map(str, x)); print(s, flush=True); open(os.path.join(HERE, 'jako_klip.txt'), 'a', encoding='utf-8').write(s + '\n')
def at(p, k): c = cv2.VideoCapture(p); n = int(c.get(7)); c.set(1, int((n - 1) * k)); return Image.fromarray(np.ascontiguousarray(c.read()[1][:, :, ::-1]))
def main():
    if os.name == 'nt': import ctypes; ctypes.windll.kernel32.SetThreadExecutionState(0x80000001)
    v.halt_all(); say('LIKE THE CLIP'); J = [dict(popis=e + postavy.LOOK, seed=500 + i, w=1344, h=768, out=P('fluxc_%02d.png' % i)) for i, (e, _) in enumerate(WISH)]; J = [j for j in J if not os.path.exists(j['out'])]
    if J: t = time.time(); postavy.draw(J); say('FLUX', len(J), 'pictures %.1f min' % ((time.time() - t) / 60))
    for r in (1, 2):                                                               # all first tries come first, so that there is a whole row to look at early
        for i, (_, go) in enumerate(WISH):
            o = P('C_%02d_%d.mp4' % (i, r))
            if os.path.exists(o): continue
            try: p, m, bad = N.run([N.S_(go + STILL, sec=5, img=P('fluxc_%02d.png' % i))], quality=G.HD, ai=False, detail=False, faces=True)
            except Exception as x: p, m, bad = '', 0, repr(x)
            if bad: say(i, r, 'FAILED', ' '.join(str(bad).split())[-300:]); continue
            shutil.copy(p, o); say(i, r, 'ready %.1f min' % m); sheet()
    v.halt_all(); say('LIKE THE CLIP DONE')
def sheet():
    W, H = 400, 229; f = ImageFont.load_default(20); S = Image.new('RGB', (6 * W, 36 + len(WISH) * (H + 6)), 'white'); d = ImageDraw.Draw(S); [d.text((2 * c * W + 8, 8), t, fill='black', font=f) for c, t in enumerate(('B  FLUX + LTX, dnesni zadani', 'C  zadani jako v klipu, pokus 1', 'C  pokus 2'))]
    for i in range(len(WISH)):
        for c, n in enumerate(('B_%02d.mp4' % i, 'C_%02d_1.mp4' % i, 'C_%02d_2.mp4' % i)):
            if os.path.exists(P(n)): [S.paste(at(P(n), k).resize((W, H)), ((2 * c + j) * W, 36 + i * (H + 6))) for j, k in enumerate((.1, .95))]
    S.save(P('jako_klip.jpg'), quality=90)
if __name__ == '__main__': main()
