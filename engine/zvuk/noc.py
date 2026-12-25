# Night learning: while the card has nothing to do, the program draws small photos of random ideas and the check (misto.py) says whether the wanted things are there. The fine settings of the model (18 numbers, doplnky.py) move
# towards the better ones. A part of the ideas is never learnt from: only when they come out better too, the new setting is used. Everything stays in this computer. It improves listening to the description, not motion or unknown things.
import os, json, random, itertools
HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); FILE = os.path.join(HERE, 'noc.json'); EMB = os.path.join(HERE, 'noc.safetensors')
TOP, GAIN, TEAM, EXAM = .12, .03, 6, 16                                            # the furthest a number may go; how much better the exam must be; ideas in one step; ideas kept for the exam
WHAT = 'red tractor|white sailing ship|brown horse|orange cat|black dog|yellow bus|blue car|wooden cabin|stone bridge|hot air balloon|green parrot|grey elephant|steam train|red bicycle|white lighthouse|old windmill|brown bear|red fox|wooden boat|yellow taxi|white swan|big oak tree|red umbrella|wooden table'.split('|')
WHERE = 'on a green field|by a calm lake|in a snowy forest|on a sandy beach|under a high mountain|in an old town street|on a wide meadow|by a river'.split('|'); ALSO = 'a wooden fence|a small house|a big rock|a street lamp|a flock of birds|a haystack|a wooden bench|a pile of logs'.split('|')
def ideas():                                                                       # -> [(sentence, things to look for)], always the same ones; the first EXAM of them are the exam
    r = random.Random(4); o = []
    for i, w in enumerate(WHAT * 2): a, b = r.choice(WHERE), r.choice(ALSO); o.append(('A %s stands %s, next to it there is %s.' % (w, a, b), [w, a.split(' ', 2)[2], b.split(' ', 1)[1]]))
    r.shuffle(o); return o
def state(m):
    try: s = json.load(open(FILE, encoding='utf-8')).get(m)
    except (OSError, ValueError): s = None
    return s or dict(z=[0.] * 18, best=[0.] * 18, zisk=0., n=0)
def save(m, s):
    try: d = json.load(open(FILE, encoding='utf-8'))
    except (OSError, ValueError): d = {}
    d[m] = s; open(FILE + '.x', 'w', encoding='utf-8').write(json.dumps(d)); os.replace(FILE + '.x', FILE)
def used(m): s = state(m); return s['best'] if s['zisk'] >= GAIN and len(s['best']) == 18 and all(abs(x) <= TOP for x in s['best']) else [0.] * 18
def move(z, d, a, b, step=.03, lr=.015):                                           # z = setting, d = +1/-1 for every number, a and b = marks with z+d and z-d
    g = max(-1., min(1., (a - b) / .1)); return [max(-TOP, min(TOP, x + lr * g * y)) for x, y in zip(z, d)]
ROUND, STEPS, PUSH = 1, 84, .06                                                    # the common test: its number (a new one after every change of the common setting), steps of 12 pictures = about 1000, how far the numbers go
def way(c, k): r = random.Random(c * 1000 + k); return [r.choice((-1, 1)) for _ in range(18)], r.sample(range(EXAM, len(WHAT) * 2), TEAM)   # computer c, step k -> direction of every number, ideas; the author gets the same from the two numbers
MARK = '0123456789ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz'             # one letter = the mark of one picture, 0 = nothing there, z = everything there
def common(m, marks, say=print):                                                   # one step of the common test, every computer draws other pictures; -> False when it is finished
    s = state(m); t = s.get('test') or {}
    if t.get('kolo') != ROUND: t = dict(kolo=ROUND, cislo=random.SystemRandom().randrange(1, 10 ** 6), v='')
    k = len(t['v']) // (2 * TEAM)
    if k >= STEPS: return False
    d, L = way(t['cislo'], k); I = ideas(); a, b = marks([[PUSH * y for y in d], [-PUSH * y for y in d]], [I[i] for i in L], 1000 + 100 * (t['cislo'] * 1000 + k), True)
    t['v'] += ''.join(MARK[round(61 * max(0., min(1., float(x))))] for x in a + b); s['test'] = t; save(m, s); say('  spolecny test, krok %d z %d: %.3f / %.3f' % (k + 1, STEPS, sum(a) / len(a), sum(b) / len(b))); return True
def turn(m, marks, say=print):                                                     # one step; marks(settings, ideas, other seeds or not) -> mark of every setting on the same ideas with the same seeds
    s = state(m); I = ideas(); r = random.Random(1000 + s['n'])
    if s['n'] and s['n'] % 20 == 0 and s.get('exam') != s['n']:                    # the exam: new setting against the plain model
        a, b = marks([s['z'], [0.] * 18], I[:EXAM]); say('  nocni uceni, zkouska: %.3f proti %.3f' % (a, b)); s['exam'] = s['n']
        if a - b > max(s['zisk'], GAIN):                                           # luck is ruled out by a second exam with other pictures
            c, e = marks([s['z'], [0.] * 18], I[:EXAM], 500); say('  nocni uceni, druha zkouska: %.3f proti %.3f' % (c, e)); w = min(a - b, c - e)
            if w > max(s['zisk'], GAIN): s.update(best=list(s['z']), zisk=round(w, 4))
        elif a - b < -GAIN: s['z'] = list(s['best'])                                # wrong way, back to the last good one
        save(m, s); return s
    d = [r.choice((-1, 1)) for _ in range(18)]; L = r.sample(I[EXAM:], TEAM); a, b = marks([[x + .03 * y for x, y in zip(s['z'], d)], [x - .03 * y for x, y in zip(s['z'], d)]], L)
    s['z'] = move(s['z'], d, a, b); s['n'] += 1; save(m, s); say('  nocni uceni, krok %d: %.3f / %.3f' % (s['n'], a, b)); return s
