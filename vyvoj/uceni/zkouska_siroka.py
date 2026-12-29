# The wide exam: 300 wishes made from 164 things in ten fields, with movement, weather, light (dusk, night, against the light, fog), distance, number and colour, so that a change of the model is judged on more than the 40 things it was taught.
# Nothing may ever be learnt from it: known() says which things the other scripts must leave out. The same list every time (fixed seed); a field and the hard side of every wish are kept, so the result says WHERE the model is weak.
import random
FIELDS = dict(
    animals='fox|wolf|bear|deer|horse|cow|sheep|goat|pig|donkey|cat|dog|rabbit|squirrel|hedgehog|lion|zebra|giraffe|camel|monkey|kangaroo|owl|eagle|duck|rooster|penguin|flamingo|frog|turtle|crocodile'.split('|'),
    sea='dolphin|whale|shark|octopus|crab|seal|starfish|sailboat|fishing boat|submarine|cargo ship|canoe'.split('|'),
    vehicles='bus|truck|motorcycle|bicycle|tram|ambulance|police car|excavator|bulldozer|crane|combine harvester|helicopter|airplane|rocket|snowplow|caravan|scooter|train'.split('|'),
    people='old man|old woman|farmer|cook|firefighter|carpenter|painter|violinist|doctor|fisherman|dancer|skier|cyclist|gardener|astronaut|blacksmith|boxer|postman'.split('|'),
    kitchen='teapot|coffee cup|frying pan|loaf of bread|birthday cake|pizza|bowl of soup|glass of milk|pineapple|basket of apples|watermelon|pumpkin|cheese|egg|candle|kettle'.split('|'),
    home='armchair|bookshelf|grandfather clock|lamp|piano|guitar|sewing machine|vacuum cleaner|bathtub|mirror|teddy bear|suitcase|umbrella|broom|television|fireplace|bed|rocking chair'.split('|'),
    workshop='lathe|anvil|chainsaw|drill|hammer|ladder|wheelbarrow|toolbox|welding machine|workbench|saw|printing press|tractor engine|paint bucket'.split('|'),
    buildings='lighthouse|windmill|castle|church|barn|greenhouse|skyscraper|water tower|bridge|igloo|tent|gas station|railway station|market stall|wooden cottage|fountain'.split('|'),
    nature='waterfall|volcano|oak tree|palm tree|sunflower|mushroom|cactus|iceberg|cave|rainbow|haystack|apple tree|river|tulip'.split('|'),
    windows='roller shutter|window blind|awning|garage door|wooden shutters|sliding gate|curtain|revolving door'.split('|'))
DOES = dict(animals='runs|stands still|sleeps|drinks water|looks into the camera|jumps over a log', sea='swims|moves slowly forward|rests near the shore|comes up from the water', vehicles='drives fast|stops|turns to the left|stands parked|goes uphill', people='walks|works|laughs|waves a hand|sits down|carries a box', kitchen='steams|stands on a table|is being cut|slowly turns', home='stands in a corner|is lit from the side|slowly moves|falls over', workshop='is running|lies on the ground|throws sparks|stands ready', buildings='stands on a hill|is reflected in water|is covered with snow|stands among trees', nature='moves in the wind|is seen from far away|fills the whole view|is covered with drops', windows='slowly goes down|slowly opens|moves in the wind|is half closed')
LIGHT = [('day', 'in bright daylight')] * 4 + [('dusk', 'at dusk'), ('night', 'at night under street lamps'), ('backlight', 'against the low sun, seen from the dark side'), ('fog', 'in thick fog'), ('candle', 'in a dark room lit by one candle')]
WEATHER = ['', '', '', 'in heavy rain', 'in falling snow', 'in strong wind']; SIZE = [('', ''), ('', ''), ('far', 'far away, small in the picture'), ('close', 'seen very close')]; COL = ['', '', 'red', 'blue', 'green', 'yellow', 'white', 'black']; NUM = [1, 1, 1, 2, 3]; WITH = 'a wooden chair|a red ball|a small dog|a bicycle|a bucket|a street lamp|a big stone|a bench'.split('|')
INSIDE = ('kitchen', 'home', 'workshop')
def known(): return {t for L in FIELDS.values() for t in L}                        # leave these out of everything that is learnt from
def wishes(n=300):                                                                 # -> [dict(text, things to find, field, hard = the sides that make it difficult)]
    r = random.Random(2027); o = []; order = [(f, t) for f in FIELDS for t in FIELDS[f]]; r.shuffle(order); used = set()
    while len(o) < n:
        f, t = order[len(o) % len(order)]; hard = []; inside = f in INSIDE; many = r.choice(NUM) if f in ('animals', 'vehicles', 'sea', 'people') and ' of ' not in t else 1; c = '' if f in ('people', 'nature') or many > 1 or ' of ' in t else r.choice(COL)
        if t in ('fox', 'bear', 'zebra', 'lion', 'giraffe', 'pizza', 'cheese', 'watermelon', 'pumpkin', 'pineapple', 'flamingo', 'igloo', 'fireplace') or f == 'animals' and c in ('red', 'blue', 'green', 'yellow'): c = ''
        l = r.choice([x for x in LIGHT if (x[0] != 'fog' if inside else x[0] != 'candle')]); w = '' if inside or l[0] == 'fog' else r.choice(WEATHER); s = r.choice(SIZE); d = r.choice([x for x in DOES[f].split('|') if x != 'is being cut' or t in ('loaf of bread', 'birthday cake', 'pizza', 'pineapple', 'watermelon', 'pumpkin', 'cheese')])
        if 'far away' in d or 'whole view' in d: s = ('', '')
        if inside and l[0] == 'night': l = ('night', 'at night, one weak lamp shines')
        if w and l[0] == 'day': l = ('day', '')
        more = r.choice(WITH) if r.random() < .3 and t not in ('dog', 'bicycle') else ''
        name = (c + ' ' + t).strip(); two = {2: 'Two', 3: 'Three'}.get(many); plural = {'fox': 'foxes', 'old man': 'old men', 'old woman': 'old women', 'sheep': 'sheep', 'deer': 'deer', 'wolf': 'wolves', 'fisherman': 'fishermen', 'postman': 'postmen', 'octopus': 'octopuses', 'bus': 'buses', 'donkey': 'donkeys', 'starfish': 'starfish', 'aircraft': 'aircraft', 'canoe': 'canoes'}.get(t, t + 's')
        verb = d if many == 1 else ' '.join([{'is': 'are', 'goes': 'go', 'carries': 'carry', 'flies': 'fly'}.get(d.split()[0], d.split()[0][:-1] if d.split()[0].endswith('s') else d.split()[0])] + d.split()[1:])
        head = '%s %s' % (two, plural) if two else '%s %s' % ('An' if name[0] in 'aeiou' else 'A', name); q = ' '.join(x for x in (head, verb, l[1], w) if x) + (', %s' % s[1] if s[1] else '') + ('. Next to it there is %s' % more if more else '') + '.'
        hard = [x for x in (l[0] if l[0] != 'day' else '', w.split()[-1] if w else '', s[0], 'number' if many > 1 else '', 'colour' if c else '', 'two things' if more else '') if x]
        if q in used: order.append((f, t)); continue
        used.add(q); o.append(dict(text=q, things=[name if many == 1 else t] + ([more.split(' ', 1)[1]] if more else []), field=f, hard=hard, number=many))
    return o
def table(W, A, B=None):                                                           # A, B = answers for every wish (z, chybi) -> lines: where it is weak, without and with a change
    o = []; pc = lambda R, I: 100 * sum(min(1, R[i]['chybi']) for i in I) / len(I)
    for name, key in [('all', lambda x: True)] + [(f, lambda x, f=f: x['field'] == f) for f in FIELDS] + [(h, lambda x, h=h: h in x['hard']) for h in ('dusk', 'night', 'backlight', 'fog', 'candle', 'rain', 'snow', 'wind', 'far', 'close', 'number', 'colour', 'two things')]:
        I = [i for i, x in enumerate(W) if key(x)]
        if I: o.append('%-11s %3d wishes   something missing in %3.0f %%' % (name, len(I), pc(A, I)) + ('  ->  %3.0f %%' % pc(B, I) if B else ''))
    return o
if __name__ == '__main__':
    W = wishes(); print(len(W), 'wishes,', len({x['things'][0].split()[-1] for x in W}), 'things')
    for x in W[:12]: print(' ', x['text'], x['things'], x['field'], x['hard'])
