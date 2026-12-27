# The whole clip for a song by the program itself: plan.json (shots written by the small AI) -> a video of every shot -> joined on the song. Can be stopped at any time, next time it continues.
#   python klip.py plan.json song.wav        shots in hotovo, the finished clip hotovo/klip_<title>.mp4, what happened in klip.txt
import os, sys, json, time, subprocess, re
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE); sys.argv, A = sys.argv[:1], sys.argv[1:]; import naostro as N; v = N.v
WAIT = A == ['--wait']; P = {} if WAIT else json.load(open(A[0], encoding='utf-8')); SONG = '' if WAIT else os.path.abspath(A[1]); F = os.path.join(HERE, 'klip_stav.json'); D = json.load(open(F, encoding='utf-8')) if os.path.exists(F) else {}
def say(*x): s = time.strftime('%H:%M:%S ') + ' '.join(map(str, x)); print(s, flush=True); open(os.path.join(HERE, 'klip.txt'), 'a', encoding='utf-8').write(s + '\n')
def free():                                                                        # GB of the card nobody uses; the shots wait until the other program is done
    try: return float(subprocess.run(['nvidia-smi', '--query-gpu=memory.free', '--format=csv,noheader,nounits'], capture_output=True, text=True, creationflags=0x08000000 if os.name == 'nt' else 0).stdout.split()[0]) / 1024
    except Exception: return 99.
def wait():                                                                        # the card has to stay free for two minutes, between two videos it is free only for a moment
    n = told = 0
    while n < 6:
        n = n + 1 if free() >= 10 else 0
        if not n and not told: say('Card is busy, waiting for the other program / Karta pocita neco jineho, cekam'); told = 1
        time.sleep(20)
def main():
    if os.name == 'nt': import ctypes; ctypes.windll.kernel32.SetThreadExecutionState(0x80000001)
    v.fetch_models(v.needed(v.card()) + v.EYES, lambda x: print('   ', x, flush=True), {}); S = P['shots']; say('CLIP', P['title'], len(S), 'shots')
    for i, s in enumerate(S):
        k = str(i)
        if k in D and D[k]['scene'] == s['scene'] and os.path.exists(D[k]['file']): continue
        p, m, bad = N.run([N.S_(s['scene'] + ' ' + P['world'], sec=max(2., round(s['end'] - s['start'] + .2, 1)))], ai=False)
        if bad: say('shot', i + 1, 'FAILED', bad[-200:]); continue
        D[k] = dict(file=p, scene=s['scene']); json.dump(D, open(F + '.x', 'w', encoding='utf-8'), ensure_ascii=False); os.replace(F + '.x', F); v.names(**{os.path.basename(p)[:-4]: '%02d %s' % (i + 1, s['line'] or P['title'])}); say('shot', i + 1, 'z', len(S), '| %.1f min |' % m, os.path.basename(p), '|', s['line'][:50])
    L = [(D[str(i)]['file'], s) for i, s in enumerate(S) if str(i) in D]; have = {id(s) for _, s in L}
    if len(L) < 2: return say('nothing to join')
    from zvuk import join, znacka; import imageio_ffmpeg; T = [s['start'] for _, s in L[1:]] + [P['length']]; T0 = [0.] + T[:-1]; secs = [round(b - a, 3) for a, b in zip(T0, T)]; out = os.path.join(v.OUT, 'klip_%s.mp4' % re.sub(r'[^A-Za-z0-9]+', '_', P['title']))   # a missing shot is filled by the one before it
    join.join(imageio_ffmpeg.get_ffmpeg_exe(), [f for f, _ in L], secs, [False] * len(L), ['cut'] * (len(L) - 1), out, SONG, False, lambda c: None, 'AI-generated video (OpenOars)', 'OpenOars ' + os.path.basename(out)[:-4]); znacka.mark(out); v.names(**{os.path.basename(out)[:-4]: P['title']}); say('DONE', out, 'shots', len(L), 'z', len(S))
if __name__ == '__main__': wait() if WAIT else main()
