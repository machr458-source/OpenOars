# The 8 bit copies of the audio models (music ACE-Step, sounds MOSS) take the place of the originals. Every copy is checked first; the originals can be downloaded again from Hugging Face. The text model of the video is not touched.
#   python swap_audio.py [another engine folder to try as well]
import os, sys, glob, time, subprocess
HERE = os.path.dirname(os.path.abspath(__file__)); ENG = os.path.join(os.path.dirname(os.path.dirname(HERE)), 'engine'); sys.path[:0] = [ENG, os.path.join(ENG, 'zvuk')]; import orez
def say(*x): s = time.strftime('%H:%M:%S ') + ' '.join(map(str, x)); print(s, flush=True); open(os.path.join(HERE, 'swap_audio.txt'), 'a', encoding='utf-8').write(s + '\n')
def good(a, b):                                                                    # is b the whole of a in 8 bits? every table is read and compared
    import torch
    if not orez.packed(b): return False
    with orez.Open(a, 0) as x, orez.Open(b, 0) as y:
        if set(x.keys()) != set(y.keys()): return False
        for k in x.keys():
            p, q = x.get_tensor(k), y.get_tensor(k)
            if p.shape != q.shape or float((p.float() - q.float()).norm()) > .03 * float(p.float().norm()) + 1e-3: say('differs', k); return False
    return True
def main():
    if '-t' not in sys.argv: import vlastni as v; v.halt_all()
    H = os.path.join(os.environ['HF_HOME'], 'hub'); F = [f for m in ('models--ACE-Step--acestep-v15-xl-turbo-diffusers', 'models--OpenMOSS-Team--MOSS-SoundEffect-v2.0') for f in sorted(glob.glob(os.path.join(H, m, 'snapshots', '*', '**', '*.q8'), recursive=True))]; won = 0
    for q in F:
        a = q[:-3]
        if not os.path.exists(a) or orez.packed(a): continue
        if not good(a, q): say('KEPT, the copy is not all right:', os.path.basename(a)); continue
        n = os.path.getsize(a) - os.path.getsize(q)
        try: os.replace(q, os.path.realpath(a)); won += n; say('smaller', os.path.relpath(a, H)[-70:], '-%.1f GB' % (n / 1e9))
        except OSError as x: say('KEPT, in use:', os.path.basename(a), repr(x)[:120])
    say('Smaller by %.1f GB' % (won / 1e9))
    if '-t' in sys.argv: return
    env = {k: v_ for k, v_ in os.environ.items() if k != 'OO_Q8'}
    for e in [ENG] + sys.argv[1:]:
        for f, t in (('hudba.py', 'Calm instrumental music, harp and flute.'), ('moss.py', 'Sea waves breaking on a rocky shore.')):
            o = os.path.join(HERE, 'try.wav'); k = subprocess.run([sys.executable, os.path.join(e, 'zvuk', f), o, '10' if f == 'hudba.py' else '5', '1', t], env=env, stdout=subprocess.PIPE, stderr=subprocess.STDOUT); ok = not k.returncode and os.path.exists(o); say(e, f, 'OK' if ok else 'FAILED ' + k.stdout.decode('utf-8', 'replace')[-500:]); os.path.exists(o) and os.remove(o)
    say('DONE')
if __name__ == '__main__': main()
