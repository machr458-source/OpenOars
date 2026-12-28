# One ship and the same people in more shots without another model: the first picture is drawn once, every other shot starts from a picture of the previous one (the last frame, or a part of it enlarged = a closer view).
#   python same.py draw      three drafts of the first picture, 4K, hotovo/same/draft_*.png
#   python same.py shots N   the shots from draft N;  what to do is in same.json next to this file
import os, sys, json, time, subprocess, shutil
HERE = os.path.dirname(os.path.abspath(__file__)); ENG = os.path.join(os.path.dirname(os.path.dirname(HERE)), 'engine'); sys.path[:0] = [ENG, HERE]; import vlastni as v, naostro as N, numpy as np; from PIL import Image; from zvuk import znacka
D = os.path.join(v.OUT, 'same'); os.makedirs(D, exist_ok=True)
def say(*x): s = time.strftime('%H:%M:%S ') + ' '.join(map(str, x)); print(s, flush=True); open(os.path.join(HERE, 'same.txt'), 'a', encoding='utf-8').write(s + '\n')
def part(im, box, to):                                                             # a part of our own picture, enlarged to the size for the next shot; other people's pictures are refused, so the mark can be put back
    if not znacka.drawn_picture(im): raise SystemExit('not a picture of this program')
    W, H = im.size; x, y, w = box; w_, h_ = int(w * W), int(w * W * 9 / 16); x0, y0 = int(np.clip(x * W - w_ / 2, 0, W - w_)), int(np.clip(y * H - h_ / 2, 0, H - h_)); c = im.crop((x0, y0, x0 + w_, y0 + h_))
    if c.width < 1500:
        from zvuk import zvetsi; import torch; m = zvetsi.load(os.path.join(os.environ['HF_HOME'], 'zvetseni')); d = 'cpu'; m = m.float()
        with torch.no_grad(): c = Image.fromarray((m(torch.from_numpy(np.asarray(c).copy()).permute(2, 0, 1)[None].float().to(d) / 255)[0].clamp(0, 1).permute(1, 2, 0).cpu().numpy() * 255).round().astype(np.uint8))
        del m
    c = np.asarray(c.resize((2688, 1536), Image.LANCZOS)).copy()
    for _ in range(4):                                                             # drawn pictures with strong edges hide the mark, there it has to be put in more times until it is found
        c = znacka.picture(c)
        if znacka.drawn_picture(Image.fromarray(c)): break
    Image.fromarray(c).save(to); return to
def last(p, to): import imageio_ffmpeg; subprocess.run([imageio_ffmpeg.get_ffmpeg_exe(), '-v', 'error', '-y', '-sseof', '-0.15', '-i', p, '-update', '1', '-frames:v', '1', to], check=True); return Image.open(to).convert('RGB')
def main():
    P = json.load(open(os.path.join(HERE, 'same.json'), encoding='utf-8')); Q = next(q for q in v.QUAL if q.startswith('Ultra')); H = next(q for q in v.QUAL if q.startswith('HD'))
    if os.name == 'nt': import ctypes; ctypes.windll.kernel32.SetThreadExecutionState(0x80000001)
    v.halt_all(); v.fetch_models(v.needed(v.card()) + v.EYES, lambda x: print('   ', x, flush=True), {})
    if sys.argv[1] == 'draw':
        for i, t in enumerate(P['first'], 1):
            o = os.path.join(D, 'draft_%d.png' % i)
            if not os.path.exists(o): p, m, bad = N.run([N.S_(t)], photo=True, quality=Q, ai=False); bad or shutil.copy(p[:-4] + '.png', o); say('draft', i, bad[-200:] or 'OK %.1f min' % m)
        say('DONE'); return
    if sys.argv[1] == 'film':                                                      # the model was taught on videos, so a frame of a short video is better than one picture drawn alone: the sharpest frame is taken
        import cv2
        for n, t in P['film'].items():
            o = os.path.join(D, 'film_%s.png' % n)
            if os.path.exists(o): continue
            p, m, bad = N.run([N.S_(t, sec=3)], quality=H, ai=False)
            if bad: say(n, bad[-300:]); continue
            c = cv2.VideoCapture(p); F_ = []
            while (r := c.read())[0]: F_.append(r[1])
            f = max(F_[len(F_) // 5:], key=lambda f: cv2.Laplacian(cv2.cvtColor(f, cv2.COLOR_BGR2GRAY), cv2.CV_64F).var()); Image.fromarray(f[:, :, ::-1]).save(o); say(n, 'OK %.1f min' % m)
        say('DONE'); return
    A = Image.open(os.path.join(D, 'draft_%s.png' % sys.argv[2])).convert('RGB'); F = {}; made = []
    for i, s in enumerate(P['shots'], 1):
        src = A if s['from'] == 0 else F[s['from']]; a = part(src, s.get('box', [.5, .5, 1]), os.path.join(D, 'start_%d.png' % i)); o = os.path.join(D, 'shot_%d.mp4' % i)
        if not os.path.exists(o): p, m, bad = N.run([N.S_(s['text'], img=a, sec=s.get('sec', 5))], quality=H, ai=False); bad or shutil.copy(p, o); say('shot', i, bad[-300:] or 'OK %.1f min' % m)
        if not os.path.exists(o): break
        F[i] = last(o, os.path.join(D, 'last_%d.png' % i)); made.append(o)
    if len(made) > 1: from zvuk import join; import imageio_ffmpeg; o = os.path.join(D, 'together.mp4'); join.join(imageio_ffmpeg.get_ffmpeg_exe(), made, [float(s.get('sec', 5)) for s in P['shots'][:len(made)]], [False] * len(made), ['cut'] * (len(made) - 1), o, '', False, lambda c: None, 'AI-generated video (OpenOars)', 'same'); znacka.mark(o); say('together')
    say('DONE')
if __name__ == '__main__': main()
