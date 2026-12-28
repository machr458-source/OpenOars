# One night of tests in a row: scenes of more shots with the same characters, pictures to choose from, speaking people, a way through a landscape and learning of descriptions. What to do is in night.json.
# Everything finished is skipped next time; when one thing fails, the next one goes on.   python night.py [only=name]     results in hotovo/night, what happened in night.txt
import os, sys, json, time, shutil, subprocess, traceback
HERE = os.path.dirname(os.path.abspath(__file__)); A_ = dict(x.split('=', 1) for x in sys.argv[1:]); sys.argv = ['same.py', '']; sys.path.insert(0, HERE); import same as S, naostro as N, vlastni as v, numpy as np, cv2; from PIL import Image; from zvuk import misto
D = os.path.join(v.OUT, 'night'); os.makedirs(D, exist_ok=True); P = json.load(open(os.path.join(HERE, 'night.json'), encoding='utf-8')); HD = next(q for q in v.QUAL if q.startswith('HD')); rgb = lambda p: Image.open(p).convert('RGB')
def say(*x): s = time.strftime('%H:%M:%S ') + ' '.join(map(str, x)); print(s, flush=True); open(os.path.join(HERE, 'night.txt'), 'a', encoding='utf-8').write(s + '\n')
def film(t, o, sec=3, tell='', **k):                                               # a video like from the window -> o
    if os.path.exists(o): return o
    p, m, bad = N.run([N.S_(t, sec=sec, **{a: k.pop(a) for a in ('img', 'end') if a in k})], quality=HD, ai=k.pop('ai', False), **k)
    if bad: say(tell, 'FAILED', ' '.join(bad.split())[-300:]); return None
    shutil.copy(p, o); say(tell, 'OK %.1f min' % m); return o
def still(p, o):                                                                   # the sharpest frame of a video
    c = cv2.VideoCapture(p); F = []
    while (r := c.read())[0]: F.append(r[1])
    f = max(F[len(F) // 5:], key=lambda f: cv2.Laplacian(cv2.cvtColor(f, cv2.COLOR_BGR2GRAY), cv2.CV_64F).var()); Image.fromarray(f[:, :, ::-1]).save(o); return o
def first(name, texts, want):                                                      # pictures to start from -> the one where the wanted things are seen the best
    L = []
    for i, t in enumerate(texts, 1):
        o = os.path.join(D, '%s_%d.png' % (name, i))
        if not os.path.exists(o): m = film(t, o[:-4] + '.mp4', tell='picture %s %d' % (name, i)); m and still(m, o)
        if os.path.exists(o): q = [float(np.asarray(x).max()) for x in misto.look([rgb(o)], want)[0]]; L.append((min(q) + sum(q) / len(q), o)); say('  sees', [round(x, 2) for x in q])
    return max(L)[1] if L else None
def tone(im, ref):                                                                 # the colours and the contrast of the first picture; without it every next shot gets harder
    a, b = (cv2.cvtColor(np.asarray(x), cv2.COLOR_RGB2LAB).astype(np.float32) for x in (im, ref.resize(im.size))); m, s, M, Z = a.mean((0, 1)), a.std((0, 1)) + 1e-3, b.mean((0, 1)), b.std((0, 1)); return Image.fromarray(cv2.cvtColor(((a - m) * np.clip(Z / s, .7, 1.15) + m + np.clip(M - m, -18, 18)).clip(0, 255).round().astype(np.uint8), cv2.COLOR_LAB2RGB))
def where(im, what, w):                                                            # the place of a thing or a person -> box for part(); w = how wide the view should be
    a = np.asarray(misto.look([im], [what])[0][0]); y, x = np.nonzero(a > .5 * a.max())
    if a.max() < .3: say('  not found:', what); return None
    if any(k in what for k in ('man', 'woman', 'viking', 'boy', 'girl')):         # a person: the face decides, the cloth is often seen better than the head
        from zvuk.oblicej import finder; f_ = np.asarray(im); H, W = f_.shape[:2]; d = finder(os.path.join(os.environ['HF_HOME'], 'oblicej')); best = None
        for q in (1280, 640, 320):
            g = cv2.resize(f_, (q, int(q * H / W))); d.setInputSize((g.shape[1], g.shape[0])); r = d.detect(cv2.cvtColor(g, cv2.COLOR_RGB2BGR))[1]
            for t in r if r is not None else []:
                X, Y, w1, h1 = [float(z) / (q if j % 2 == 0 else g.shape[0]) for j, z in enumerate(t[:4])]; c = a[:, int(np.clip((X - .3 * w1) * a.shape[1], 0, a.shape[1] - 1)):int(np.clip((X + 1.3 * w1) * a.shape[1], 1, a.shape[1])) + 1].sum()
                if best is None or c > best[0] * 1.05: best = (c, X + w1 / 2, Y + h1 * .62, w1)
        if best: return [best[1], best[2], float(np.clip(3.9 * best[3], .3, w))]
    h_, w_ = a.shape; T, B, L, R = np.percentile(y, 3) / h_, np.percentile(y, 97) / h_, np.percentile(x, 3) / w_, np.percentile(x, 97) / w_; return [(L + R) / 2, min((T + B) / 2, T + .3 * w), max(w, 1.15 * (R - L) if R - L < .6 else w)]
def story(q):
    n = q['name']; F = {}; made = []; M = {k: os.path.join(v.OUT, x['have']) if x.get('have') and os.path.exists(os.path.join(v.OUT, x['have'])) else first('%s_%s' % (n, k), x['texts'], x['want']) for k, x in q['pictures'].items()}; say(n, 'chosen', {k: x and os.path.basename(x) for k, x in M.items()}); main = next(iter(M))
    if not M[main]: return
    for i, s in enumerate(q['shots'], 1):
        o = os.path.join(D, '%s_shot_%d.mp4' % (n, i)); src, ref = (rgb(M[s['from']]), None) if s['from'] in M else (F.get(int(s['from'])), rgb(M[s.get('like', main)]))
        if src is None: say('shot', i, 'has nothing to start from'); continue
        if not os.path.exists(o):
            box = [.5, .5, 1]
            if s.get('see'): box = where(src, s['see'], s.get('w', .45)) or box
            Z = S.part(src, [.5, .5, 1], os.path.join(D, 'tmp.png'))
            if ref and not s.get('free'): src = tone(rgb(Z), ref); src.info = {}; c = np.asarray(src).copy(); c = S.znacka.picture(c); src = Image.fromarray(c)
            a = S.part(src if S.znacka.drawn_picture(src) else rgb(Z), box, os.path.join(D, '%s_start_%d.png' % (n, i))); k = {}
            if s.get('to'): k['end'] = S.part(rgb(M[s['to']]), [.5, .5, 1], os.path.join(D, '%s_end_%d.png' % (n, i)))
            if s.get('says'): k.update(speech=s['says'], lips=True)
            film(s['text'], o, s.get('sec', 5), '%s shot %d' % (n, i), img=a, ai=bool(s.get('to')), **k)
        if os.path.exists(o): F[i] = S.last(o, os.path.join(D, '%s_last_%d.png' % (n, i))); made.append(o)
    if len(made) > 1:
        from zvuk import join; import imageio_ffmpeg; o = os.path.join(D, '%s_together.mp4' % n); C = [cv2.VideoCapture(p) for p in made]; L = [c.get(7) / c.get(5) for c in C]; [c.release() for c in C]
        snd = [b'Audio:' in subprocess.run([imageio_ffmpeg.get_ffmpeg_exe(), '-i', p], capture_output=True).stderr for p in made]; join.join(imageio_ffmpeg.get_ffmpeg_exe(), made, L, snd, ['cut'] * (len(made) - 1), o, '', True, lambda c: None, 'AI-generated video (OpenOars)', n); S.znacka.mark(o); say(n, 'together', len(made), 'shots, %.0f s' % sum(L))
def main():
    if os.name == 'nt': import ctypes; ctypes.windll.kernel32.SetThreadExecutionState(0x80000001)
    v.halt_all(); say('NIGHT'); v.fetch_models(v.needed(v.card()) + v.EYES, lambda x: print('   ', x, flush=True), {})
    def go(name, f):
        if A_.get('only', name) != name: return
        t = time.time(); say('---', name)
        try: f()
        except BaseException as x:
            say(name, 'FAILED', repr(x)[:300], traceback.format_exc()[-500:].replace('\n', ' | '))
            if isinstance(x, KeyboardInterrupt): raise
        say('---', name, 'took %.0f min' % ((time.time() - t) / 60))
    for q in P['stories']: go(q['name'], lambda: story(q))
    def choose(): [first('choose_' + k, x['texts'], x['want']) for k, x in P['choose'].items()]
    go('choose', choose)
    def learn(): v.halt_all(); subprocess.run([sys.executable, os.path.join(os.path.dirname(HERE), 'uceni', 'popisy.py'), 'dir=' + P['learn']['dir'], 'hours=1.7', 'things=%d' % len(P['learn']['things']), 'first=' + ','.join(P['learn']['things'])], check=False)
    go('learn', learn); say('DONE')
if __name__ == '__main__': main()
