# Second try of the watchmaker: the roofs are seen in the open window from the first shot, the bird flies out ahead of the camera, the last shot goes on from the end of the flight, one mouth only. The pictures are prepared in hotovo/night2 (not in the repository).
import os, sys, json, time, numpy as np; from PIL import Image
WAIT = 'after=1' in sys.argv                                                       # night empties the list
import night as G
from night import S, v, film, say, rgb
D = os.path.join(v.OUT, 'night2'); P = lambda n: os.path.join(D, n)
def main():
    if os.name == 'nt': import ctypes; ctypes.windll.kernel32.SetThreadExecutionState(0x80000001)
    log = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'night.txt')
    while WAIT and '--- learn took' not in open(log, encoding='utf-8').read() and time.time() - os.path.getmtime(log) < 3 * 3600: print('  waiting for the end of the night tests', end='\r', flush=True); time.sleep(60)
    W = json.load(open(P('way.json'))); W['fly']['png'] = P('bird.png'); say('--- second watchmaker'); v.halt_all(); L = []
    def shot(i, text, img, sec, **k):
        o = P('shot_%d.mp4' % i)
        # the frame comes from a video this script has just made, so the mark of the program is only made stronger again
        if film(text, o, sec, 'second watchmaker shot %d' % i, img=img, **k): L.append(o); return S.part(Image.fromarray(S.znacka.picture(np.asarray(S.last(o, P('last_%d.png' % i))).copy())), [.5, .5, 1], P('start_after_%d.png' % i))
    a = shot(1, 'The old man bends over the bench and carefully turns a small key in the brass bird, the pendulums of the clocks on the wall swing, dust floats in the light. The camera stands still.', P('shop.png'), 6)
    o = os.path.join(v.OUT, 'night', 'watchmaker_shot_2.mp4'); os.path.exists(o) and L.append(o)
    shot(3, 'Close view of the old watchmaker with round glasses. He looks at the bird, talks quietly and smiles. His hands stay down.', P('close.png'), 6, speech='Tak leť, maličká. Celý život jsem na to čekal.', lips=True)
    if a: shot(4, 'The brass bird flaps its wings, rises from the bench and flies up in front of the old man, he follows it with his eyes. The camera stands still.', a, 5)
    os.environ['OO_WAY'] = json.dumps(W)
    v.halt_all()                                                                    # the worker has to start again to know the way
    try: a = shot(5, 'The small brass bird flies through the open window out over the roofs of the old town, the camera flies behind it.', P('window.png'), 9, end=P('roofs.png'), ai=True)
    finally: del os.environ['OO_WAY']; v.halt_all()
    if a: shot(6, 'The small brass bird flies away over the red roofs of the old town at sunset, it flaps its wings and gets smaller, smoke rises from the chimneys, clouds move across the orange sky.', a, 6)
    G.glue(L, P('watchmaker_2.mp4'), 'second watchmaker')
if __name__ == '__main__': main()
