# In the last second the camera slid away and focused on the trees, the face of the fisherman got blurred. Which way holds it? Uses the pictures and sentences of vety.py.
#   ostre = one more sentence: everything stays in focus      konec = the first picture is given as the last one too (it held the camera in the clip)
#   python drzi.py       hotovo/drzi/NN_ostre.mp4, NN_konec.mp4, log drzi.txt; compare with hotovo/vety/NN_2.mp4
import os, sys, json, time, shutil
sys.argv = sys.argv[:1]; import night as G, vety
from zvuk import mala, postavy
v, N = G.v, G.N; HERE = os.path.dirname(os.path.abspath(__file__)); D = os.path.join(v.OUT, 'drzi'); os.makedirs(D, exist_ok=True); SHARP = ' The whole picture stays in sharp focus from the beginning to the end.'
WANT = ('An old fisherman', 'A knight in armour', 'An old woman knits', 'A street musician')
def say(*x): s = time.strftime('%H:%M:%S ') + ' '.join(map(str, x)); print(s, flush=True); open(os.path.join(HERE, 'drzi.txt'), 'a', encoding='utf-8').write(s + '\n')
if __name__ == '__main__':
    v.halt_all(); L = vety.sentences()
    for i, x in enumerate(L):
        if not x[0].startswith(WANT): continue
        img = vety.P('%02d.png' % i); t = mala.shot(x[0], mala.moves(x[0], x[2]), postavy.human(x[0]))
        for k in ('ostre', 'konec'):
            o = os.path.join(D, '%02d_%s.mp4' % (i, k))
            if os.path.exists(o) or not os.path.exists(img): continue
            try: p, m, bad = N.run([N.S_(t + SHARP * (k == 'ostre'), sec=5, img=img, end=img if k == 'konec' else None)], quality=G.HD, ai=False, detail=False, faces=True)
            except Exception as e: p, m, bad = '', 0, repr(e)
            if bad: say(i, k, 'FAILED', ' '.join(str(bad).split())[-300:]); continue
            shutil.copy(p, o); say(i, k, 'ready %.1f min |' % m, x[0])
    v.halt_all(); say('DONE')
