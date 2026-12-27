# How well does the small AI see what happens? Finished videos whose truth was seen by a person; run before the check may rely on it.
import os, sys, time
HERE = os.path.dirname(os.path.abspath(__file__)); ENG = os.path.join(os.path.dirname(os.path.dirname(HERE)), 'engine'); sys.path.insert(0, ENG); import vlastni as v, cv2; from zvuk import mala, slovnik as L
W, D, C, S = [q for _, _, q in L.ASKS]; N = 'Is it night in this picture?'; H = 'Is this inside a workshop?'
T = [('vlastni_1227_152649_1', [(W, 0), (D, 0)]), ('vlastni_1227_164629_1', [(W, 1), (D, 1)]), ('vlastni_1227_153704_1', [(N, 0), (W, 0)]), ('vlastni_1227_164035_1', [(N, 1), (W, 0)]), ('vlastni_1227_152134_1', [(H, 0)]), ('vlastni_1227_170445_1', [(H, 1), (W, 0)]),
     ('vlastni_1227_154318_1', [(S, 1), (W, 0)]), ('vlastni_1227_165602_1', [(S, 1), (N, 0)]), ('vlastni_1227_155523_1', [(W, 0), (S, 0), (H, 0)]), ('vlastni_1227_150407_1', [(N, 0), (H, 0)]), ('vlastni_1227_151717_1', [(D, 0), (W, 0)])]
def say(*x): s = time.strftime('%H:%M:%S ') + ' '.join(map(str, x)); print(s, flush=True); open(os.path.join(HERE, 'vysledek_dej.txt'), 'a', encoding='utf-8').write(s + '\n')
def frames(p):
    c = cv2.VideoCapture(p); n = int(c.get(7)); o = []
    for k in (n // 3, 2 * n // 3): c.set(1, k); a, b = c.read(); a and o.append(cv2.cvtColor(b, cv2.COLOR_BGR2RGB))
    return o
def main():
    J = [(n, q, y, f) for n, Q in T if os.path.exists(os.path.join(v.OUT, n + '.mp4')) for F in [frames(os.path.join(v.OUT, n + '.mp4'))] for q, y in Q for f in F]
    if not J: return
    A = mala.see([(f, q) for _, q, _, f in J]); good = 0; R = {}
    for (n, q, y, _), a in zip(J, A): R.setdefault((n, q, y), []).append(a)
    for (n, q, y), a in R.items(): ok = any(a) == bool(y); good += ok; say('v poradku' if ok else 'CHYBA    ', n, '|', q, '| rekla', a, '| pravda', 'ano' if y else 'ne')
    say('DEJ: %d z %d spravne' % (good, len(R)))
if __name__ == '__main__': main()
