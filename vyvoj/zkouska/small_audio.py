# To listen and to measure (the text model of the video): music and sounds from the models as they are and from their copies in 8 bits (about half the size), the same words and the same start. The originals stay.
#   python small_audio.py        results in hotovo/smaller_audio: 1_... = original, 2_... = 8 bits; what happened in small_audio.txt
import os, sys, subprocess, time, glob, shutil, wave
HERE = os.path.dirname(os.path.abspath(__file__)); ENG = os.path.join(os.path.dirname(os.path.dirname(HERE)), 'engine'); sys.path.insert(0, ENG); import vlastni as v, numpy as np
D = os.path.join(v.OUT, 'smaller_audio'); os.makedirs(D, exist_ok=True); GB = lambda p: sum(os.path.getsize(f) for f in p) / 1e9
def say(*x): s = time.strftime('%H:%M:%S ') + ' '.join(map(str, x)); print(s, flush=True); open(os.path.join(HERE, 'small_audio.txt'), 'a', encoding='utf-8').write(s + '\n')
def run(name, out, q8, file, *a):
    if os.path.exists(out): return
    t = time.time(); k = subprocess.Popen([sys.executable, os.path.join(ENG, 'zvuk', file), out, *a], stdout=subprocess.PIPE, stderr=subprocess.STDOUT, env=dict(os.environ, **({'OO_Q8': '1'} if q8 else {}))); last = b''
    while x := k.stdout.read1(4096): last = (last + x)[-4000:]; sys.stdout.write(x.decode('utf-8', 'replace')); sys.stdout.flush()
    k.wait(); say(name, '8 bits' if q8 else 'original', 'OK' if not k.returncode else 'FAILED: ' + ' '.join(last.decode('utf-8', 'replace').split())[-600:], '| %.1f min' % ((time.time() - t) / 60))
def heard(p):                                                                      # how loud every tone is, for a rough comparison by the machine
    with wave.open(p) as w: a = np.frombuffer(w.readframes(w.getnframes()), '<i2').reshape(-1, w.getnchannels()).mean(1) / 32768.
    n = 2048; S = np.abs(np.fft.rfft(a[:len(a) // n * n].reshape(-1, n) * np.hanning(n))); return np.log1p(100 * np.stack([x.mean(1) for x in np.array_split(S, 64, 1)], 1)).ravel()
S = [('music_harp', 'hudba.py', '15', 'Calm instrumental music, harp and flute, slow and gentle.'), ('music_vikings', 'hudba.py', '15', 'Epic viking folk music, big war drums, low male humming choir, bone horn, slow heavy rhythm.'),
     ('sound_waves', 'moss.py', '8', 'Sea waves breaking on a rocky shore, seagulls in the distance.'), ('sound_digger', 'moss.py', '8', 'A diesel excavator digging, engine rumble, stones falling from the bucket.'), ('sound_music', 'moss.py', '12', 'Calm harp and flute music, slow and gentle.')]
if os.name == 'nt': import ctypes; ctypes.windll.kernel32.SetThreadExecutionState(0x80000001)
v.halt_all(); say('SMALLER AUDIO, free on the disk %.0f GB' % (shutil.disk_usage(ENG).free / 1e9))
for n, f, s, p in S:
    A, B = (os.path.join(D, '%d_%s.wav' % (i, n)) for i in (1, 2)); run(n, A, 0, f, s, '1', p); run(n, B, 1, f, s, '1', p)
    if os.path.exists(A) and os.path.exists(B): x, y = heard(A), heard(B); say('  the same by %.0f %%' % (100 * np.corrcoef(x, y)[0, 1]))
T = ['A rooster stands on a wooden fence at sunrise.', 'A red train crosses a stone bridge in heavy rain, the camera moves slowly along the river.', 'Two lynx play in deep snow between spruce trees.']; R = []
for q in ('', '1'): os.environ['OO_Q8'] = q; t = time.time(); R.append([(e[:, m[0].bool()].float()) for e, m in v.encode(T, lambda s: None)]); say('text model', '8 bits' if q else 'original', '| %.1f min' % ((time.time() - t) / 60))
os.environ['OO_Q8'] = ''; import torch; c = torch.cat([torch.cosine_similarity(a, b, dim=-1).ravel() for a, b in zip(*R)]); say('  text model: the same by %.2f %%, the worst word %.2f %%' % (100 * c.mean(), 100 * c.min()))
Q = [q for q in glob.glob(os.path.join(os.environ['HF_HOME'], 'hub', 'models--*', 'snapshots', '*', '**', '*.q8'), recursive=True)]; say('Originals %.1f GB, copies in 8 bits %.1f GB' % (GB([q[:-3] for q in Q]), GB(Q))); say('DONE')
