# Mends the bad shots of film3 without touching the good ones. "draw" = three new pictures for every shot in film3_fix.json; "move 7=b 8=a" = the chosen ones are moved, the camera stands and the shot ends where it began.
# The first version stays as shot_XX_old.mp4, the mended film is film3_2.mp4. The song and the times are the same.
import os, sys, json, math, shutil
ARGS = sys.argv[1:]; sys.argv = sys.argv[:1]                                     # night.py reads the arguments too and would not understand ours
import film3 as M, numpy as np
from PIL import Image
from zvuk import keep
P, SH, F3 = M.P, M.SH, M.F3; FIX = {int(k): x for k, x in json.load(open(os.path.join(M.HERE, 'film3_fix.json'), encoding='utf-8')).items()}; STILL = ' The camera stands still and does not move, nobody leaves the picture.'
O = lambda i, e: P('fix_%02d_%s.png' % (i, e))
def draw():
    J = [dict(popis=M.words(x[0], x[1]), predlohy=[M.pattern(c) for c in x[0]], seed=1000 + 37 * n + i, w=1344, h=768, out=O(i, e)) for i, x in FIX.items() for n, e in enumerate('abc')]
    if not M.T.draw(J): return M.say('FIX pictures failed')
    for i, x in FIX.items():
        for e in 'abc':
            a = np.asarray(Image.open(O(i, e)).convert('RGB')); M.say('  fix', i, e, ' '.join('%s %.2f' % (c, keep.same(np.asarray(Image.open(M.pattern(c)).convert('RGB')), a, M.WHO[c][2])[1]) for c in x[0] if c != 'S'))
    M.say('FIX PICTURES DONE')
def move(W):
    for w in W:
        i, e = int(w.split('=')[0]), w.split('=')[1]; x = FIX[i]; n = P('fix_%02d.mp4' % i); o = P('shot_%02d.mp4' % i); old = P('shot_%02d_old.mp4' % i); t = (SH[i + 1][0] if i + 1 < len(SH) else F3['length']) - SH[i][0]
        try: M.G.film(x[2] + STILL, n, max(3, math.ceil(t + .3)), 'fix shot %d' % i, img=O(i, e), end=O(i, e))
        except Exception as b: M.say('fix', i, 'FAILED', repr(b)[:300]); continue
        if not os.path.exists(n): M.say('fix', i, 'FAILED'); continue
        os.path.exists(old) or not os.path.exists(o) or os.replace(o, old); shutil.copy(n, o); shutil.copy(O(i, e), P('pic_%02d.png' % i)); M.say('fix', i, 'ready')
    M.glue('film3_2.mp4'); M.held(); M.say('FIX DONE')
if __name__ == '__main__':
    if os.name == 'nt': import ctypes; ctypes.windll.kernel32.SetThreadExecutionState(0x80000001)
    M.G.S.v.halt_all(); draw() if ARGS[:1] == ['draw'] else move(ARGS[1:])
