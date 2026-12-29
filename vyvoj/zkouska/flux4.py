# FLUX in the 4 bit form (what the program uses) against the 8 bit one: the same ten sentences and the same seeds as jako_klip.py, whose pictures fluxc_XX.png are the 8 bit side. Downloads 5.1 GB the first time.
# Results in hotovo/porovnani: flux4_XX.png, flux4.jpg (8 bit | 4 bit); log flux4.txt with time and memory of the card
import os, sys, time, subprocess, json, tempfile
sys.argv = sys.argv[:1]; os.environ['OO_FLUX'] = 'Q4_K_M'; import jako_klip as K; Q8 = dict(os.environ, OO_FLUX='Q8_0', PYTHONUTF8='1')
from PIL import Image, ImageDraw, ImageFont
v, P = K.v, K.P; HERE = os.path.dirname(os.path.abspath(__file__))
def say(*x): s = time.strftime('%H:%M:%S ') + ' '.join(map(str, x)); print(s, flush=True); open(os.path.join(HERE, 'flux4.txt'), 'a', encoding='utf-8').write(s + '\n')
def draw(J, env):                                                                  # like postavy.draw, but the whole log is kept: it holds time and memory
    f = os.path.join(tempfile.mkdtemp(), 'in.json'); json.dump(J, open(f, 'w', encoding='utf-8')); k = subprocess.run([sys.executable, os.path.join(v.HERE, 'zvuk', 'kresba.py'), f], env=env, capture_output=True, text=True, encoding='utf-8', errors='replace'); L = [x for x in k.stdout.split('\n') if 'kresba' in x]; [say(' ', x.strip()) for x in L]
    if k.returncode: say('FAILED', k.stderr[-600:]); raise SystemExit(1)
def main():
    from zvuk import kresba; v.halt_all(); say('FLUX 4 BIT'); v.fetch_models(kresba.NEED, lambda s: None, {}); say('files ready'); E = [e for e, _ in K.WISH]
    for n, env in (('fluxc', Q8), ('flux4', dict(Q8, OO_FLUX='Q4_K_M'))):
        J = [dict(popis=e + K.postavy.LOOK, seed=500 + i, w=1344, h=768, out=P('%s_%02d.png' % (n, i))) for i, e in enumerate(E)]; J = [j for j in J if not os.path.exists(j['out'])]
        if J: say(n, len(J)); draw(J, env)
    W, H = 672, 384; f = ImageFont.load_default(24); S = Image.new('RGB', (2 * W, 40 + len(E) * (H + 6)), 'white'); d = ImageDraw.Draw(S); [d.text((c * W + 8, 7), t, fill='black', font=f) for c, t in enumerate(('FLUX 8 bitu (8,6 GB)', 'FLUX 4 bity (5,1 GB)'))]
    for i in range(len(E)): [S.paste(Image.open(P('%s_%02d.png' % (n, i))).convert('RGB').resize((W, H)), (c * W, 40 + i * (H + 6))) for c, n in enumerate(('fluxc', 'flux4'))]
    S.save(P('flux4.jpg'), quality=92); say('FLUX 4 BIT DONE')
if __name__ == '__main__': main()
