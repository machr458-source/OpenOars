# The same ten wishes made twice: A = the small AI writes the scene and LTX draws and moves it (the program as it is), B = FLUX draws the first picture and LTX only moves it. Three seconds each, one picture from the middle.
# Results in hotovo/porovnani: srovnani.jpg (A | the picture of FLUX | B), A_XX.mp4, B_XX.mp4, casy.json; log porovnani.txt. What exists is not made again.
import os, sys, json, time
sys.argv = sys.argv[:1]; import night as G, numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont
from zvuk import misto, postavy, slovnik
v, N = G.v, G.N; HERE = os.path.dirname(os.path.abspath(__file__)); D = os.path.join(v.OUT, 'porovnani'); os.makedirs(D, exist_ok=True); P = lambda n: os.path.join(D, n)
WISH = ['Stará babička krmí slepice na dvoře.', 'Hnědý medvěd stojí na louce při západu slunce.', 'Dva psi si hrají s červeným míčem na pláži.', 'Hasič nese žebřík v noci v dešti.', 'Parní lokomotiva přijíždí do zasněženého nádraží.', 'Na dřevěném stole stojí konvička, dva šálky a koláč.', 'Soustruh v dílně obrábí kov a létají třísky.', 'Modrý traktor oře pole, v dálce stojí kostel.', 'Bílá venkovní roleta zakrývá polovinu okna domu.', 'Maják na skále v bouři, vysoké vlny.']
def say(*x): s = time.strftime('%H:%M:%S ') + ' '.join(map(str, x)); print(s, flush=True); open(os.path.join(HERE, 'porovnani.txt'), 'a', encoding='utf-8').write(s + '\n')
def mid(p): c = cv2.VideoCapture(p); c.set(1, int(c.get(7)) // 2); return c.read()[1][:, :, ::-1]
def main():
    if os.name == 'nt': import ctypes; ctypes.windll.kernel32.SetThreadExecutionState(0x80000001)
    T = json.load(open(P('casy.json'))) if os.path.exists(P('casy.json')) else {}; en = [v.english(w) for w in WISH]; v.halt_all(); say('COMPARISON'); [say('  %d %s | %s' % (i, w, e)) for i, (w, e) in enumerate(zip(WISH, en))]
    J = [dict(popis=e.rstrip('. ') + '.' + postavy.LOOK, seed=500 + i, w=1344, h=768, out=P('flux_%02d.png' % i)) for i, e in enumerate(en)]; J = [j for j in J if not os.path.exists(j['out'])]
    if J: t = time.time(); postavy.draw(J); T['flux'] = round((time.time() - t) / 60, 2); say('FLUX', len(J), 'pictures', T['flux'], 'min')
    for i, w in enumerate(WISH):                                                   # one of each in turn, so that there is always something to compare
        for k in 'AB':
            o = P('%s_%02d.mp4' % (k, i))
            if os.path.exists(o): continue
            s = N.S_(w, sec=3, **(dict(img=P('flux_%02d.png' % i)) if k == 'B' else {}))
            try: p, m, bad = N.run([s], quality=G.HD, ai=k == 'A')
            except Exception as x: p, m, bad = '', 0, repr(x)
            if bad: say(k, i, 'FAILED', ' '.join(str(bad).split())[-300:]); continue
            __import__('shutil').copy(p, o); T['%s%d' % (k, i)] = round(m, 2); json.dump(T, open(P('casy.json'), 'w')); say(k, i, 'ready %.1f min' % m)
        sheet(en)
    a, b = [[T[k + str(i)] for i in range(len(WISH)) if k + str(i) in T] for k in 'AB']; say('TIME of one video: A %.1f min, B %.1f min + %.1f min for all pictures of FLUX' % (np.mean(a or [0]), np.mean(b or [0]), T.get('flux', 0))); say('COMPARISON DONE')
def sheet(en):
    W, H = 560, 315; f = ImageFont.load_default(22); S = Image.new('RGB', (3 * W, 40 + len(WISH) * (H + 34)), 'white'); d = ImageDraw.Draw(S); [d.text((c * W + 8, 8), t, fill='black', font=f) for c, t in enumerate(('A  mala AI + LTX', 'FLUX (samotny obrazek)', 'B  FLUX + LTX'))]
    for i, w in enumerate(WISH):
        y = 40 + i * (H + 34); L = [P('A_%02d.mp4' % i), P('flux_%02d.png' % i), P('B_%02d.mp4' % i)]; words = [slovnik.same(x) for x in slovnik.things(en[i])]
        for c, p in enumerate(L):
            if not os.path.exists(p): continue
            g = Image.open(p).convert('RGB') if p.endswith('png') else Image.fromarray(np.ascontiguousarray(mid(p))); S.paste(g.resize((W, H)), (c * W, y)); q = [float(m.max()) for m in misto.look([g], words)[0]] if words else []; c != 1 and d.text((c * W + 8, y + H + 5), 'kontrola: %d z %d' % (sum(x >= misto.SEEN for x in q), len(q)), fill='gray', font=f)
        d.text((W + 8, y + H + 5), '%d. %s' % (i + 1, en[i][:46]), fill='black', font=f)
    S.save(P('srovnani.jpg'), quality=90)
if __name__ == '__main__': main()
