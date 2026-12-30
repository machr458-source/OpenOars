# Two faults seen in the pairs of vety.py: 1. the sentence about a sharp face made a giant face out of a small boy, 2. things that should open were already open in the first picture, so the video closed them.
#   python zacatek.py       hotovo/zacatek/NN_face.mp4 = without the sentence about the face, NN.png + NN_begin.mp4 = the picture shows the beginning; log zacatek.txt; compare with hotovo/vety/NN_K.mp4
import os, sys, time, shutil
sys.argv = sys.argv[:1]; import night as G, vety
from zvuk import mala, postavy
v, N = G.v, G.N; HERE = os.path.dirname(os.path.abspath(__file__)); D = os.path.join(v.OUT, 'zacatek'); os.makedirs(D, exist_ok=True); P = lambda n: os.path.join(D, n)
FACE = {37: 1, 0: 2, 31: 1, 23: 1, 28: 2}; BEGIN = {26: 1, 24: 1, 20: 1, 25: 2, 19: 1}      # shot: which of its two sentences
def say(*x): s = time.strftime('%H:%M:%S ') + ' '.join(map(str, x)); print(s, flush=True); open(os.path.join(HERE, 'zacatek.txt'), 'a', encoding='utf-8').write(s + '\n')
def video(o, t, img):
    if os.path.exists(o) or not os.path.exists(img): return
    try: p, m, bad = N.run([N.S_(t, sec=5, img=img)], quality=G.HD, ai=False, detail=False, faces=True)
    except Exception as e: p, m, bad = '', 0, repr(e)
    if bad: return say(os.path.basename(o), 'FAILED', ' '.join(str(bad).split())[-300:])
    shutil.copy(p, o); say(os.path.basename(o), 'ready %.1f min |' % m, t[:200])
if __name__ == '__main__':
    v.halt_all(); L = vety.sentences(); J = [dict(popis=postavy.begin(L[i][0]) + postavy.LOOK, seed=700 + i, w=1344, h=768, out=P('%02d.png' % i)) for i in BEGIN if not os.path.exists(P('%02d.png' % i))]
    J and postavy.draw(J); [say(j['popis'][:120]) for j in J]
    for i, k in BEGIN.items(): video(P('%02d_begin.mp4' % i), mala.shot(L[i][0], mala.moves(L[i][0], L[i][k]), False), P('%02d.png' % i))
    for i, k in FACE.items(): video(P('%02d_face.mp4' % i), mala.shot(L[i][0], mala.moves(L[i][0], L[i][k]), False), vety.P('%02d.png' % i))
    v.halt_all(); say('DONE')
