# On a real card: a character that speaks, a move from one photo to another, a thing that keeps its size, and audio models in 8 bits. What is done is not made again; the results are in hotovo under names "TEST ...", what happened in new_parts.txt
#   python new_parts.py
import os, sys, json, time, runpy
HERE = os.path.dirname(os.path.abspath(__file__)); ENG = os.path.join(os.path.dirname(os.path.dirname(HERE)), 'engine'); sys.path[:0] = [ENG, HERE]; import vlastni as v, naostro as N; F = os.path.join(HERE, 'new_parts.json'); D = json.load(open(F, encoding='utf-8')) if os.path.exists(F) else {}
def say(*x): s = time.strftime('%H:%M:%S ') + ' '.join(map(str, x)); print(s, flush=True); open(os.path.join(HERE, 'new_parts.txt'), 'a', encoding='utf-8').write(s + '\n')
def one(name, S, **k):
    if name in D and os.path.exists(D[name]): return D[name]
    p, m, bad = N.run(S, **k)
    if bad: say(name, 'FAILED', bad[-300:]); return None
    D[name] = p; json.dump(D, open(F, 'w', encoding='utf-8'), ensure_ascii=False); v.names(**{os.path.basename(p)[:-4]: 'TEST ' + name}); say(name, 'OK | %.1f min |' % m, os.path.basename(p)); return p
def main():
    if os.name == 'nt': import ctypes; ctypes.windll.kernel32.SetThreadExecutionState(0x80000001)
    say('AUDIO'); runpy.run_path(os.path.join(HERE, 'small_audio.py'), run_name='__main__')
    v.fetch_models(v.needed(v.card()) + v.EYES, lambda x: print('   ', x, flush=True), {})
    one('talking bear', [N.S_('A cute cartoon brown bear with a small smiling mouth looks straight into the camera, its whole face from the front, close-up, forest behind it.', sec=7)], speech='Medvěd: Ahoj! Já jsem medvěd Matěj. Dneska vám povím, kde rostou nejlepší maliny.', lips=True)
    a = one('photo kitchen', [N.S_('An empty old kitchen with a wooden table, a window and an open back door.')], photo=True); b = one('photo garden', [N.S_('A garden with an apple tree and a white bench on green grass.')], photo=True)
    if a and b: one('through the real door', [N.S_('Vyjdeme z kuchyně do zahrady.', img=a[:-4] + '.png', end=b[:-4] + '.png')])
    one('fish of one size', [N.S_('An orange fish swims slowly from left to right in a clear aquarium, green plants behind it.', sec=5)])
    say('DONE')
if __name__ == '__main__': main()
