# FLUX.2 klein against the video model: the same tasks that came out badly tonight, then the same characters together with the chosen pictures as patterns, then many simple pictures where it is known what is on them
# (thing, colour, place), so the check can learn on drawn pictures, not only on photos. Pictures in hotovo/flux, list for the teaching in hotovo/flux/set/list.json, log flux.txt.
import os, sys, json, random
MIN = float(next((x[8:] for x in sys.argv if x.startswith('minutes=')), 40))
import postavy_test as T
v = T.v; D = os.path.join(v.OUT, 'flux'); T.D = D; os.makedirs(os.path.join(D, 'set'), exist_ok=True); P = lambda *n: os.path.join(D, *n) + '.png'; N = lambda n: os.path.join(v.OUT, 'night', n + '.png'); LOG = T.say
R = T.REAL
SHIP = 'One big wooden Viking longship at sea, seen from the side, the whole ship in the picture. A tall curved bow with a carved wooden dragon head, a curled stern, one mast in the middle with one whole wide square cream and dark red sail, a row of round painted shields on the side, long oars in the water. Dark clouds, golden evening light, snowy mountains far away.'
A = [('ship_%d' % i, SHIP, i) for i in (1, 2, 3)] + [('spoon', 'Portrait of a young sailor with brown hair and a dark blue wool shirt. He holds a wooden spoon in his right hand in front of his chest and looks a little scared. Wooden mast and sea behind him.', 4),
     ('fire', 'Night on a stony beach. A big Viking chief with a red beard, an iron helmet and a red cloak and a slim young man with brown hair and a dark blue shirt sit by a campfire and eat bread. A wooden Viking longship lies on the shore behind them. Both faces are sharp, lit by the fire.', 5),
     ('bird', 'A small brass mechanical bird with spread metal wings flies over the red roofs of an old town at sunset.', 6)]
B = [('together_fire', ['choose_chief_2', 'choose_boy_1'], 'The man from the first picture and the young man from the second picture, same faces, same clothes, sit together by a campfire on a stony beach at night and eat bread.', 7),
     ('together_boat', ['choose_chief_2', 'choose_boy_1'], 'The man from the first picture and the young man from the second picture, same faces, same clothes, row a wooden boat on a stormy sea, seen from the side.', 8),
     ('chief_talks', ['choose_chief_2'], 'Close view of the same man, same face, same clothes, he shouts and points forward, sea behind him.', 9)]
THING = 'car,bus,truck,boat,bicycle,motorcycle,train,airplane,chair,couch,bench,cup,bottle,vase,book,clock,umbrella,backpack,suitcase,handbag,kite,ball,shirt,hat,coat,helmet,door,lamp,bowl,spoon,guitar,tent,flag,mailbox,bucket,teapot,scooter,tractor,toy robot,bird'.split(',')
COLOUR = 'red,orange,yellow,green,blue,brown,white,black'.split(',')
PLACE = 'on a street,in a garden,on a beach,in a kitchen,on a wooden table,in a meadow,in a workshop,in the snow,in front of a stone wall,in a living room'.split(',')
def main():
    if os.name == 'nt': import ctypes; ctypes.windll.kernel32.SetThreadExecutionState(0x80000001)
    import shutil; v.halt_all(); free = shutil.disk_usage(D).free / 1e9; LOG('FLUX, volno na disku %.0f GB' % free)
    if free < 14 and not os.path.isdir(os.path.join(os.environ['HF_HOME'], 'hub', 'models--unsloth--FLUX.2-klein-4B-GGUF')): return LOG('NEJDE: malo mista na disku')
    if not T.draw([dict(popis=t + R, seed=s, out=P(n)) for n, t, s in A]): return
    T.draw([dict(popis=t + R, predlohy=[N(q) for q in p], seed=s, out=P(n)) for n, p, t, s in B if all(os.path.exists(N(q)) for q in p)])
    if not MIN: return LOG('FLUX HOTOVO')
    r = random.Random(12); L = []
    for i in range(400): a, b = r.sample(THING, 2); c, d = r.sample(COLOUR, 2); L.append(dict(file='%03d.png' % i, things=[[a, c], [b, d]], place=r.choice(PLACE)))
    json.dump(L, open(os.path.join(D, 'set', 'list.json'), 'w'), indent=0); os.environ['OO_MINUTES'] = str(MIN)
    T.draw([dict(popis='A %s %s and a %s %s %s.' % (x['things'][0][1], x['things'][0][0], x['things'][1][1], x['things'][1][0], x['place']) + R, seed=1000 + i, w=768, h=448, out=P('set', '%03d' % i)) for i, x in enumerate(L)]); LOG('FLUX HOTOVO, obrazku na uceni', len([f for f in os.listdir(os.path.join(D, 'set')) if f.endswith('.png')]))
if __name__ == '__main__': main()
