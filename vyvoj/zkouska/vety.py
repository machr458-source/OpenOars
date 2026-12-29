# Which movement sentence of the small AI is better? Every shot gets one picture by FLUX and two videos, each with another sentence (1 = its first idea, 2 = another try). The user looks at the pairs and says 1, 2 or 0 (neither); the winners become examples for the small AI (engine/vzory_moje.json, read by mala.like()).
#   python vety.py                 makes what is missing: hotovo/vety/NN.png, NN_1.mp4, NN_2.mp4, vety.json; log vety.txt
#   python vety.py won=1202...     one digit for every shot, writes the winners
import os, sys, json, time, shutil
A_ = dict(x.split('=', 1) for x in sys.argv[1:] if '=' in x); sys.argv = sys.argv[:1]; import night as G
from zvuk import mala, postavy
v, N = G.v, G.N; HERE = os.path.dirname(os.path.abspath(__file__)); D = os.path.join(v.OUT, 'vety'); os.makedirs(D, exist_ok=True); P = lambda n: os.path.join(D, n); MINE = os.path.join(v.HERE, 'vzory_moje.json')
SHOTS = ['An old fisherman mends a net on a pier.',
         'A brown horse runs along the beach at sunrise.',
         'A small robot waters flowers on a balcony.',
         'A yellow excavator loads soil onto a truck.',
         'A white swan swims on a misty lake.',
         'A sailing boat on a calm sea at sunset.',
         'A black cat sits on the roof under the moon.',
         'An old windmill stands on a hill in the wind.',
         'A baker takes bread out of the oven.',
         'A little girl blows out candles on a cake.',
         'A red fox drinks from a stream.',
         'A hot air balloon flies over the mountains.',
         'A knight in armour stands in front of a castle.',
         'A squirrel eats a nut on a branch.',
         'A coffee machine pours coffee into a cup.',
         'A garden with a pond, it rains.',
         'A blacksmith hammers glowing iron.',
         'An owl sits on a branch at night.',
         'A train goes over a stone bridge.',
         'A grey textile screen slowly goes down on a glass facade.',
         'A terrace with a pergola, the lamellas slowly open.',
         'A dragon flies over a burning village.',
         'A mountain river between rocks in autumn.',
         'Two children build a sandcastle on the beach.',
         'A striped awning slowly slides out over a cafe terrace.',
         'White outdoor roller shutters slowly go up on a family house in the morning.',
         'A garage door opens and a red car stands inside.',
         'A postman rides a bicycle through a village.',
         'An old woman knits in an armchair by a window.',
         'A drummer plays on a small stage.',
         'A street musician plays the violin in the rain.',
         'A gardener rakes leaves in an autumn park.',
         'A chef tosses vegetables in a pan over a flame.',
         'A carpenter planes a wooden board, thin shavings on the floor.',
         'A diver swims above a coral reef with small fish.',
         'An astronaut walks on a red planet.',
         'A snowman stands in a garden, it snows.',
         'A boy flies a kite on a green hill.',
         'A dog swims in a lake with a stick in its mouth.',
         'A white cat chases a ball of wool on a carpet.',
         'An elephant drinks water at a river.',
         'A butterfly sits on a purple flower.',
         'A parrot flies through a rainforest.',
         'A herd of sheep walks on a country road.',
         'A red tractor pulls a trailer full of hay.',
         'A yellow tram arrives at a stop in an old town.',
         'A fire truck drives through a city at night with blue lights.',
         'A crane lifts a steel beam on a building site.',
         'A combine harvester cuts wheat at sunset.',
         'A pot of soup cooks on an old stove.',
         'A lantern burns on a wooden table in a dark room.',
         'A stream flows through a mossy forest.',
         'A storm with lightning above a field.',
         'A robot arm welds a car body in a factory.']
def say(*x): s = time.strftime('%H:%M:%S ') + ' '.join(map(str, x)); print(s, flush=True); open(os.path.join(HERE, 'vety.txt'), 'a', encoding='utf-8').write(s + '\n')
def sentences():                                                                   # [[shot, movement 1, movement 2]]
    f = P('vety.json')
    if not os.path.exists(f):
        M = v.dream([[s, '', k] for s in SHOTS for k in ('pohyb', 'pohyb2')], print); assert len(M) == 2 * len(SHOTS), 'the small AI did not answer'
        L = [[s] + [mala.calm(s, m) or mala.STILL for m in M[2 * i:2 * i + 2]] for i, s in enumerate(SHOTS)]; [x.__setitem__(2, mala.STILL) for x in L if x[1] == x[2]]; json.dump(L, open(f, 'w', encoding='utf-8'), indent=1)
    return json.load(open(f, encoding='utf-8'))
def won(w):
    L = sentences(); assert len(w) == len(L) and set(w) <= set('012'), 'one digit 0, 1 or 2 for every shot'
    try: O = json.load(open(MINE, encoding='utf-8'))
    except (OSError, ValueError): O = []
    N_ = [[x[0], x[int(k)]] for x, k in zip(L, w) if k != '0']; O = [o for o in O if o[0] not in {n[0] for n in N_}] + N_; json.dump(O, open(MINE, 'w', encoding='utf-8'), indent=1); say('WINNERS', w, len(N_), 'new examples, together', len(O))
def main():
    if os.name == 'nt': import ctypes; ctypes.windll.kernel32.SetThreadExecutionState(0x80000001)
    v.halt_all(); say('PAIRS OF SENTENCES'); L = sentences(); J = [dict(popis=x[0].rstrip('. ') + '.' + postavy.LOOK, seed=700 + i, w=1344, h=768, out=P('%02d.png' % i)) for i, x in enumerate(L) if not os.path.exists(P('%02d.png' % i))]
    J and postavy.draw(J); say(len(J), 'pictures')
    for i, x in enumerate(L):
        for k in (1, 2):
            o = P('%02d_%d.mp4' % (i, k))
            if os.path.exists(o) or k == 2 and x[1] == x[2]: continue              # nothing to choose from
            try: p, m, bad = N.run([N.S_(mala.shot(x[0], x[k], postavy.human(x[0])), sec=5, img=P('%02d.png' % i))], quality=G.HD, ai=False, detail=False, faces=True)
            except Exception as e: p, m, bad = '', 0, repr(e)
            if bad: say(i, k, 'FAILED', ' '.join(str(bad).split())[-300:]); continue
            shutil.copy(p, o); say(i, k, 'ready %.1f min |' % m, x[k])
    v.halt_all(); say('PAIRS DONE')
if __name__ == '__main__': won(A_['won']) if 'won' in A_ else main()
