# Three and a half minutes with the same two men and the same ship: FLUX.2 klein draws the first picture of every shot from the chosen patterns, the video model only moves it, the song is laid under it.
# Every shot is checked (is it the same man?), drawn once more when he is not. What exists is not made again, after every 10 shots the film so far is put together. Results in hotovo/film3, log film3.txt.
import os, sys, json, math, subprocess, time
import flux as X
import night as G, numpy as np, cv2
from PIL import Image
from zvuk import keep, misto
v, T, S = G.v, X.T, G.S; HERE = os.path.dirname(os.path.abspath(__file__)); D = os.path.join(v.OUT, 'film3'); os.makedirs(D, exist_ok=True); P = lambda n: os.path.join(D, n); F3 = json.load(open(os.path.join(HERE, 'film3.json'), encoding='utf-8')); SH = F3['shots']; WHO = F3['who']; LOOK = ' Photorealistic film still, natural light, sharp faces, everything in focus.'
def say(*x): s = time.strftime('%H:%M:%S ') + ' '.join(map(str, x)); print(s, flush=True); open(os.path.join(HERE, 'film3.txt'), 'a', encoding='utf-8').write(s + '\n')
T.say = say
def pattern(k):
    n = WHO[k][0]
    return P('ship.png') if n == 'ship' else os.path.join(v.OUT, 'night', n + '.png')
def ship():                                                                        # the best of the three drawn ships becomes the ship of the film
    if os.path.exists(P('ship.png')): return
    B = [X.P('ship_%d' % i) for i in (1, 2, 3)]; B = [b for b in B if os.path.exists(b)]; w = ['ship', 'sail', 'dragon head', 'shield']; q = [min(float(np.asarray(m).max()) for m in misto.look([Image.open(b).convert('RGB')], w)[0]) for b in B]; i = int(np.argmax(q)); say('ship of the film', os.path.basename(B[i]), [round(x, 2) for x in q]); import shutil; shutil.copy(B[i], P('ship.png'))
def words(k, t):
    if not k: return t + '.' + LOOK
    n = ['first', 'second', 'third']; o = ' and '.join(WHO[c][1] for c in k)
    return 'Use the reference pictures: %s. Same faces, same clothes, same colours. %s %s.' % (', '.join('%s is in the %s picture' % (WHO[c][1], n[i]) for i, c in enumerate(k)), o[0].upper() + o[1:], t) + LOOK
def bad(i):                                                                        # who is not himself in the picture of the shot -> list
    o = []; a = np.asarray(Image.open(P('pic_%02d.png' % i)).convert('RGB'))
    for c in SH[i][1]:
        if c == 'S': continue
        ok, s, t = keep.same(np.asarray(Image.open(pattern(c)).convert('RGB')), a, WHO[c][2]); say('  picture', i, WHO[c][2], {True: 'is the same', False: 'IS ANOTHER ONE', None: 'was not found'}[ok], '%.2f of %.2f' % (s, t)); ok is False and o.append(c)
    return o
def draw():
    J = lambda I, s, e: [dict(popis=words(SH[i][1], SH[i][2]), predlohy=[pattern(c) for c in SH[i][1]], seed=s + i, w=1344, h=768, out=P('pic_%02d%s.png' % (i, e))) for i in I]
    if not T.draw(J(range(len(SH)), 100, '')): return False
    if os.path.exists(P('checked')): return True
    again = [i for i in range(len(SH)) if bad(i)]; say('draw again', again)
    if again and T.draw(J(again, 300, '_b')):
        for i in again: a, b = P('pic_%02d.png' % i), P('pic_%02d_b.png' % i); n = len(bad(i)); os.replace(a, a[:-4] + '_a.png'); os.replace(b, a); len(bad(i)) > n and (os.replace(a, b), os.replace(a[:-4] + '_a.png', a))
    open(P('checked'), 'w').close(); return True
def held():                                                                        # the answer of the whole night: in how many shots of the film each man stays himself, from the picture to the end of the shot
    R = {}
    for i, s in enumerate(SH):
        o = P('shot_%02d.mp4' % i)
        if not os.path.exists(o): continue
        e = np.asarray(S.last(o, P('end.png')))
        for c in s[1]:
            if c != 'S': ok, q, t = keep.same(np.asarray(Image.open(pattern(c)).convert('RGB')), e, WHO[c][2]); R.setdefault(c, []).append((i, ok)); ok is False and say('  shot', i, WHO[c][2], 'IS ANOTHER ONE at the end %.2f of %.2f' % (q, t))
    for c, L in R.items(): say('HELD', WHO[c][2], '%d of %d shots, not found in %d' % (sum(k is True for _, k in L), len(L), sum(k is None for _, k in L)))
    F = [np.asarray(Image.open(P('pic_%02d.png' % i)).convert('RGB')) for i in range(len(SH)) if os.path.exists(P('pic_%02d.png' % i))]; say('REPEATS', len(keep.repeats(F)), 'of', len(F), '(the old clip: 46 of 60)')
def glue(name):                                                                    # shots that are ready, a still picture where one is missing; every one starts with its words in the song
    import imageio_ffmpeg; f = imageio_ffmpeg.get_ffmpeg_exe(); L = []; W, H, R = 1280, 720, 30; song = os.path.join(HERE, F3['song']); cmd = [f, '-v', 'error', '-y']; ch = ''
    for i, s in enumerate(SH):
        e = SH[i + 1][0] if i + 1 < len(SH) else F3['length']; n = round(e * R) - round(s[0] * R); a = P('shot_%02d.mp4' % i); ok = os.path.exists(a)
        if not ok: a = P('pic_%02d.png' % i)
        cmd += ([] if ok else ['-loop', '1', '-t', str(n / R + 1)]) + ['-i', a]; ch += '[%d:v]scale=%d:%d:force_original_aspect_ratio=increase,crop=%d:%d,fps=%d,setsar=1,tpad=stop_mode=clone:stop_duration=9,trim=end_frame=%d,setpts=PTS-STARTPTS[v%d];' % (i, W, H, W, H, R, n, i)
    ch += ''.join('[v%d]' % i for i in range(len(SH))) + 'concat=n=%d:v=1[v]' % len(SH); cmd += ['-i', song, '-filter_complex', ch, '-map', '[v]', '-map', '%d:a' % len(SH), '-c:v', 'libx264', '-crf', '18', '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-b:a', '192k', '-shortest', P(name)]
    r = subprocess.run(cmd, capture_output=True); say(name, 'OK' if not r.returncode else 'FAILED ' + r.stderr.decode('utf-8', 'replace')[-400:]); not r.returncode and S.znacka.mark(P(name))
def main():
    if os.name == 'nt': import ctypes; ctypes.windll.kernel32.SetThreadExecutionState(0x80000001)
    say('FILM', len(SH), 'shots'); X.main()
    if not os.path.exists(X.P('ship_1')): return say('FLUX does not work, no film')
    ship()
    if not draw(): return say('the pictures failed')
    G.S.v.halt_all(); glue('pictures.mp4'); t0 = time.time()
    for n, i in enumerate(range(len(SH))):
        s = SH[i]; e = SH[i + 1][0] if i + 1 < len(SH) else F3['length']; o = P('shot_%02d.mp4' % i); new = not os.path.exists(o)
        try: G.film(s[3] + ' The camera moves very slowly.', o, max(3, math.ceil(e - s[0] + .3)), 'film shot %d' % i, img=P('pic_%02d.png' % i))
        except Exception as x: say('shot', i, 'FAILED', repr(x)[:300]); continue
        new and say('shot', i, 'ready' if os.path.exists(o) else 'FAILED', '%.0f min' % ((time.time() - t0) / 60))
        if new and n % 10 == 9: glue('film_so_far.mp4')
    glue('film3.mp4'); held(); say('FILM DONE')
if __name__ == '__main__': main()
