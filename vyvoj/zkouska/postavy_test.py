# Can FLUX.2 klein keep one invented character in different places, and does it draw the things the video model cannot? Pictures to look at in hotovo/postavy, what happened in vysledek_postavy.txt; what exists is not made again.
import os, sys, json, subprocess, time, shutil
HERE = os.path.dirname(os.path.abspath(__file__)); ENG = os.path.join(os.path.dirname(os.path.dirname(HERE)), 'engine'); sys.path.insert(0, ENG); import vlastni as v
D = os.path.join(v.OUT, 'postavy'); os.makedirs(D, exist_ok=True); P = lambda n: os.path.join(D, n + '.png')
def say(*x): s = time.strftime('%H:%M:%S ') + ' '.join(map(str, x)); print(s, flush=True); open(os.path.join(HERE, os.environ.get('OO_LOG') or 'vysledek_postavy.txt'), 'a', encoding='utf-8').write(s + '\n')
def draw(J):
    J = [j for j in J if not os.path.exists(j['out'])]
    if not J: return True
    f = os.path.join(D, 'vstup.json'); json.dump(J, open(f, 'w', encoding='utf-8')); t = time.time(); k = subprocess.Popen([sys.executable, os.path.join(ENG, 'zvuk', 'kresba.py'), f], stdout=subprocess.PIPE, stderr=subprocess.STDOUT); last = b''
    while x := k.stdout.read1(4096): last = (last + x)[-4000:]; sys.stdout.write(x.decode('utf-8', 'replace')); sys.stdout.flush()
    k.wait(); os.remove(f); say('%d obrazku' % len(J), 'v poradku' if not k.returncode else 'NEJDE: ' + ' '.join(last.decode('utf-8', 'replace').split())[-700:], '| %.1f min' % ((time.time() - t) / 60)); return not k.returncode
REAL = ' Photorealistic film still, natural light, sharp detail.'
WHO = [('namornik', 'An old fisherman with a round weathered face, a short white beard, a small scar over the left eyebrow, a mustard yellow knitted cap and a dark green oilskin coat.', 'the old fisherman'),
       ('jezevec', 'A badger standing on two legs, with a torn right ear, a red checked scarf and a small brown leather satchel over the shoulder.', 'the badger')]
WHERE = [('boure', 'steers a small wooden boat in a storm at night, high waves, rain, a lantern swings beside'), ('trh', 'walks through a busy morning market with vegetable stalls, seen from the side'), ('chalupa', 'sits by a fireplace inside a wooden cottage and holds a steaming cup, close view'), ('zima', 'stands far away on a snowy hill at sunset, wide view, small in the picture')]
THINGS = [('frezka', 'A green vertical milling machine in a workshop, its spinning steel cutter machines a clamped block of iron, metal chips fly off.'), ('sekacka', 'A red lawn mower stands on freshly cut grass in a garden.'), ('kosatka', 'An orca jumps out of a cold blue sea, water drops fly around.'), ('radio', 'An old wooden radio with round knobs and a cloth front stands on a table.')]
def main():
    v.halt_all(); free = shutil.disk_usage(ENG).free / 1e9; say('ZKOUSKA POSTAV, volno na disku %.0f GB' % free)
    if free < 11 and not os.path.isdir(os.path.join(os.environ['HF_HOME'], 'hub', 'models--unsloth--FLUX.2-klein-4B-GGUF')): return say('NEJDE: na disku je malo mista, je potreba 11 GB')
    J = [dict(popis=d + ' Full body, seen from the front, plain light grey background.' + REAL, seed=11, w=768, h=1152, out=P(n + '_0_predloha')) for n, d, _ in WHO] + [dict(popis=d + REAL, seed=5, out=P('vec_' + n)) for n, d in THINGS]
    if draw(J): draw([dict(popis='The same character as in the reference picture, same face, same clothes: %s %s.' % (s, w) + REAL, predlohy=[P(n + '_0_predloha')], seed=21 + i, out=P('%s_%d_%s' % (n, i + 1, m))) for n, _, s in WHO for i, (m, w) in enumerate(WHERE)])
    say('HOTOVO')
if __name__ == '__main__': main()
