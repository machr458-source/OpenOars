# Night learning: while the card has nothing to do, the program draws small photos of random ideas and the check (misto.py) says whether the wanted things are there. The fine settings of the model (18 numbers, doplnky.py) move
# towards the better ones. A part of the ideas is never learnt from: only when they come out better too, the new setting is used. Everything stays in this computer. It improves listening to the description, not motion or unknown things.
import os, json, random, itertools
HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); FILE = os.path.join(HERE, 'noc.json'); EMB = os.path.join(HERE, 'noc.safetensors')
TOP, TEAM, EXAM = .12, 6, 16                                                       # the furthest a number may go; ideas in one step; ideas kept for the exam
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
def used(m): s = state(m); return s['best'] if s.get('pravidla') == RULES and s['zisk'] > 0 and len(s['best']) == 18 and all(abs(x) <= TOP for x in s['best']) else [0.] * 18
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
PAIRS, PART, RULES = 96, 8, 2                                                      # pictures in the whole exam, in one step of it; number of the exam rules: what passed the older, weaker exam is not used (it let chance through in up to 3 of 4 cases)
def verdict(d, q):                                                                 # d = differences of marks, new - old, on the same ideas and seeds; q = how much sharpness and contrast changed -> None go on, else (passed?, why)
    n = len(d); m = sum(d) / n; se = (sum((x - m) ** 2 for x in d) / max(1, n - 1) / n) ** .5
    if n >= 16 and m <= 0: return False, 'neni lepsi'
    if n < PAIRS: return None
    if not (m > .01 and m > 2.5 * se): return False, 'zlepseni neni jiste'
    a, b = [sum(x[k] for x in q) / len(q) for k in (0, 1)] if q else (1., 1.)
    return (True, '') if .9 < a < 1.25 and .94 < b < 1.15 else (False, 'obraz se zkazil')   # the check only sees that a thing is there; a failed add-on had better marks and melted pictures, its sharpness was .86
def turn(m, marks, say=print):                                                     # one step; marks(settings, ideas, other seeds, each picture by itself or not) -> mark of every setting on the same ideas with the same seeds
    s = state(m); I = ideas(); r = random.Random(1000 + s['n'])
    if s['n'] and s['n'] % 40 == 0 and s.get('exam') != s['n']:                    # the exam against what is used now, in small steps so that a new video never waits long; every time with other pictures
        old = used(m); k = s.get('zk') or {}; k = k if k.get('n') == s['n'] else dict(n=s['n'], d=[], q=[]); c = len(k['d'])
        a, b = marks([s['z'], old], [I[(c + i) % EXAM] for i in range(PART)], 10 ** 6 + 1000 * s['n'] + 100 * c, True); look = getattr(marks, 'look', None); k['d'] += [x - y for x, y in zip(a, b)]
        if look: k['q'].append([x / max(1e-9, y) for x, y in zip(*look)])
        s['zk'] = k; v = verdict(k['d'], k['q'])
        if v: say('  nocni uceni, zkouska %s po %d obrazcich:' % ('PROSLA' if v[0] else 'neprosla', len(k['d'])), v[1]); s['exam'] = s['n']; s.pop('zk'); s.update(best=list(s['z']), zisk=round((s['zisk'] if s.get('pravidla') == RULES else 0.) + sum(k['d']) / len(k['d']), 4), pravidla=RULES) if v[0] else s.update(z=[(x + y) / 2 for x, y in zip(s['z'], old)])   # half way back to the last good one
        save(m, s); return s
    d = [r.choice((-1, 1)) for _ in range(18)]; L = r.sample(I[EXAM:], TEAM); a, b = marks([[x + .03 * y for x, y in zip(s['z'], d)], [x - .03 * y for x, y in zip(s['z'], d)]], L)
    s['z'] = move(s['z'], d, a, b); s['n'] += 1; save(m, s); say('  nocni uceni, krok %d: %.3f / %.3f' % (s['n'], a, b)); return s
