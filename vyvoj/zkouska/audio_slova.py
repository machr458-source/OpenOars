# To listen: do music and sounds get better when the small AI writes what is to be HEARD, instead of the description of the picture? And could the model for sounds make the music too, so that the music model (6 GB) is not needed?
# Results in hotovo/audio_slova: hudba_X.mp3 = A today's words | B words of the small AI | C the same words, the model for sounds;  zvuk_X.mp3 = A today's words | B words of the small AI; log audio_slova.txt with the words, bass and beats
import os, sys, time, json, subprocess, wave
sys.argv = sys.argv[:1]; import night as G, numpy as np, imageio_ffmpeg; from zvuk import mala
v = G.v; HERE = os.path.dirname(os.path.abspath(__file__)); D = os.path.join(v.OUT, 'audio_slova'); os.makedirs(D, exist_ok=True); P = lambda n: os.path.join(D, n); SEC = '12'
def say(*x): s = time.strftime('%H:%M:%S ') + ' '.join(map(str, x)); print(s, flush=True); open(os.path.join(HERE, 'audio_slova.txt'), 'a', encoding='utf-8').write(s + '\n')
SHOT = dict(lighthouse='The lighthouse stands on a rock in a storm, high waves.', granny='The old granny feeds chickens in the yard.', car='The red sports car drives through the night city.', fox='The fox runs through the snowy forest.', tractor='The blue tractor ploughs the field.', train='A steam locomotive arrives at a snowy station.')
WISH = 'Epic viking folk music, big war drums, bone horn, slow heavy rhythm'
def make(file, out, words):
    if os.path.exists(P(out)): return
    t = time.time(); k = subprocess.run([sys.executable, os.path.join(v.HERE, 'zvuk', file), P(out), SEC, '7', words], capture_output=True, text=True, encoding='utf-8', errors='replace'); say(out, 'OK %.1f min' % ((time.time() - t) / 60) if not k.returncode else 'FAILED ' + (k.stdout + k.stderr)[-500:].replace('\n', ' '), '|', words)
def facts(p):                                                                      # part of the sound below 200 Hz in %, beats = how sharply the loudness jumps
    with wave.open(p) as w: r = w.getframerate(); a = np.frombuffer(w.readframes(w.getnframes()), '<i2').reshape(-1, w.getnchannels()).mean(1) / 32768.
    n = 2048; S = np.abs(np.fft.rfft(a[:len(a) // n * n].reshape(-1, n) * np.hanning(n))) ** 2; f = np.fft.rfftfreq(n, 1 / r); return 'bass %d %%, beats %.2f' % (100 * S[:, f < 200].sum() / S.sum(), np.maximum(0, np.diff(np.log1p(S.sum(1)))).mean())
def join(name, L):
    L = [P(x) for x in L if os.path.exists(P(x))]; q = ';'.join('[%d:a]aresample=48000,aformat=channel_layouts=stereo,loudnorm=I=-18:TP=-2,aresample=48000,apad=pad_dur=1[a%d]' % (i, i) for i in range(len(L))) + ';' + ''.join('[a%d]' % i for i in range(len(L))) + 'concat=n=%d:v=0:a=1[o]' % len(L)
    L and subprocess.run([imageio_ffmpeg.get_ffmpeg_exe(), '-v', 'error', '-y', *sum((['-i', x] for x in L), []), '-filter_complex', q, '-map', '[o]', '-b:a', '160k', P(name)])
def main():
    if os.name == 'nt': import ctypes; ctypes.windll.kernel32.SetThreadExecutionState(0x80000001)
    v.halt_all(); say('WORDS FOR THE EARS'); M = ['vikings', 'lighthouse', 'granny', 'car']; Z = ['fox', 'tractor', 'lighthouse', 'train']
    if not os.path.exists(P('slova.json')):
        L = v.dream([['Wish: ' + WISH if n == 'vikings' else 'Shot: ' + SHOT[n], '', 'hudba'] for n in M] + [[SHOT[n], '', 'ruchy'] for n in Z], print); assert len(L) == 8 and all(L), 'the small AI did not answer'; json.dump([[mala.tune(x) for x in L[:4]], L[4:]], open(P('slova.json'), 'w', encoding='utf-8'), indent=1)
    H, R = json.load(open(P('slova.json'), encoding='utf-8'))
    for n, new in zip(M, H):
        make('hudba.py', 'h_%s_A.wav' % n, v.music(WISH, WISH, True, WISH) if n == 'vikings' else v.music(SHOT[n], SHOT[n], True)); make('hudba.py', 'h_%s_B.wav' % n, new); make('moss.py', 'h_%s_C.wav' % n, new.split('|')[0]); L = ['h_%s_%s.wav' % (n, k) for k in 'ABC']; join('hudba_%s.mp3' % n, L); [say('  ', x, facts(P(x))) for x in L if os.path.exists(P(x))]
    for n, new in zip(Z, R):
        make('moss.py', 'z_%s_A.wav' % n, SHOT[n]); make('moss.py', 'z_%s_B.wav' % n, new); L = ['z_%s_%s.wav' % (n, k) for k in 'AB']; join('zvuk_%s.mp3' % n, L)
    say('WORDS FOR THE EARS DONE')
if __name__ == '__main__': main()
