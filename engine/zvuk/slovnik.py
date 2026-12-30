# Adds the true look of things to a short idea (slovnik.txt written by hand, slovnik_wiki.txt from Wikipedia with a link to every article). The video model was taught on long concrete descriptions: "a fox" gives a brown shape, "orange-red fur, black legs" gives a fox.
import os, re, json
FILE = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'slovnik.txt'); _m = {}
COL = 'white|black|grey|gray|brown|red|blue|green|yellow|orange|pink|purple|violet|golden|gold|silver|beige|cream|turquoise|ginger|spotted|striped|colou?rful'
TIME = r'\b(night|evening|morning|noon|dawn|dusk|sunset|sunrise|sunny|sun|sunlight|moon\w*|dark\w*|light\w*|lamps?|cloud\w*|overcast|neon|candle\w*|fire\w*|campfire|storm\w*|space|underwater)\b'
CAMERA = r'\b(camera|zoom\w*|close-?ups?|aerial|drone|pan(?:s|ning)?|tracking shot|view from)\b'
LEARNT = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'learnt.json')
def load():
    if 'd' not in _m:
        d = []; part = ''
        for l in open(FILE, encoding='utf-8'):
            l = l.strip()
            if not l or l[0] == '#': continue
            if l[0] == '[': part = l[1:-1]; continue
            k, look = l.lstrip('! ').split(' = ', 1); F = k.split('|')
            for n, f in enumerate(F): d.append((f, F[0], part, look))
        try: L = json.load(open(LEARNT, encoding='utf-8'))                         # what the night learning found better than this dictionary: {name: {text}}, '' = no description helps the most
        except (OSError, ValueError): L = {}
        d = [x for x in d if x[0] not in L or x[2] == 'places'] + [(k, k, 'learnt', x['text']) for k, x in L.items()]; own = {x[0] for x in d}
        for l in open(FILE.replace('.txt', '_wiki.txt'), encoding='utf-8'):
            x = l.rstrip('\n').split('\t')
            if len(x) == 3 and x[0] not in own: d.append((x[0], x[0], 'wiki', x[2]))
        _m['d'] = sorted(d, key=lambda x: -len(x[0]))                              # "teddy bear" is found before "bear"
    return _m['d']
PARTS = 'head|heads|neck|tail|horns?|teeth|eyes?|wings?|skin|figurehead|prow|statue|figure|figurine|carving|mask|toy|picture|painting|logo|sign|pattern|costume|helmet|shield|hat'
MADE = r'wood(?:en)?|brass|bronze|copper|gold(?:en)?|silver|iron|steel|metal|mechanical|stone|marble|clay|glass|paper|plastic|plush|toy|carved|painted|origami|robot(?:ic)?'
WEAR = r'shirts?|t-shirts?|sweater|coat|cloak|cape|jacket|vest|dress|robe|tunic|armou?r|apron|uniform|suit|overalls|trousers|pants|jeans|hood|scarf'
VERBS = set('walk run stand sit fly swim jump climb look play eat drink sleep lie rest move turn drive ride race fall rise float sail land roll spin swing slide hang cross pass chase hunt graze bark roar cook burn shine glow wave dance sing cut pull push hold carry open close stop start wait watch hide dig work fight kick catch bite lick sniff leap hop crawl hover circle dive splash row steer drop lift pour pack blow light lead follow travel park wash paint read write talk smile laugh cry shout point nod shake stretch yawn wake peek perch nest feed drift scratch attack guard visit enter leave return bend grow bloom land'.split())   # "the fox walks": the second word is what it does, not a thing
KIND = set('city farm family baby young little pet street country passenger cargo police school house garden forest mountain sea river desert wild home winter summer night morning evening stone brick wood metal glass steel iron giant king water snow ice'.split())   # words before a thing that do not make another thing of it
ELSE = dict(chimney=r'\b(?:locomotive|train|steam ?engine|steamer|steamboat|steamship|ship|boat|tractor)s?\b', camera=r'\b(?:the|static|slow|still)\s+camera\b|\bcamera\s+(?:moves?|pans?|zooms?|follows?|flies|glides?|stays?|stands still|turns?|angle|circles|tilts?|goes|looks)\b|\b(?:into|at|to|towards?)\s+(?:the\s+)?camera\b', chest=r'\b(?:his|her|its|their|my|your|man|woman|bare|hairy|broad)\b[^.,]*\bchest|chest\b[^.,]*\b(?:pain|hair|heart)', palm=r'\b(?:hand|hands|his|her|its|their|my|your|open)\b[^.,]*\bpalm|palm of', saw=r'\b(?:he|she|it|they|we|i|you|who|that|and|never|once)\s+(?:never\s+)?saw\b|\bsaw\s+(?:an?|the|his|her|it|him|them|how|that|something)\b',
    well=r'(?<!\ba )(?<!\bthe )(?<!\bold )(?<!\bdeep )(?<!stone )(?<!water )(?<!village )\bwell\b', crane=r'\b(?:water|legs|bird|feathers|wings|nest|neck|flies|reeds)\b', bat=r'\b(?:baseball|cricket|player|swings?|hits?|ball)\b', ring=r'\b(?:box(?:ing|ers?)|wrestl\w+|circus|fight\w*|key|smoke|bells?|phone)\b', rock=r'\b(?:music|band|concert|star|song|guitar|roll)\b',
    letter=r"\bletters?\s+(?:[a-z]\b|')|\b(?:neon|big|huge|metal|golden|painted|glowing)\s+letter", seal=r'\b(?:letter|envelope|wax|official|document|stamp)\b', mouse=r'\b(?:computer|laptop|keyboard|pad|gaming|wireless|click\w*)\b', present=r'\b(?:is|are|was|were|be|at|the)\s+present\s+(?:at|in|day|time|moment|when)|\bpresents?\s+(?:an?|the|his|her)\b|\bpresent day', slide=r'\bslides?\s+(?:down|from|off|over|across|into|along|open|on|to|under)\b',
    hammer=r'\bhammers\s+(?!and\b|in\b|on\b|hang|lie|stand|with\b|fall|fly|are\b|move)', nail=r'\b(?:finger\w*|toe\w*|polish\w*|paint\w*|manicure|her|his|cat|dog)\b',
    chisel=r'\bchisels?\s+(?:an?|the|his|her|their|its|into|onto|up|down|out|together|over|above|through|on|leaves|eggs|dirt|hay)\b', rake=r'\brakes?\s+(?:an?|the|his|her|their|its|into|onto|up|down|out|together|over|above|through|on|leaves|eggs|dirt|hay)\b', whisk=r'\bwhisks?\s+(?:an?|the|his|her|their|its|into|onto|up|down|out|together|over|above|through|on|leaves|eggs|dirt|hay)\b', screw=r'\bscrews?\s+(?:an?|the|his|her|their|its|into|onto|up|down|out|together|over|above|through|on|leaves|eggs|dirt|hay)\b', clamp=r'\bclamps?\s+(?:an?|the|his|her|their|its|into|onto|up|down|out|together|over|above|through|on|leaves|eggs|dirt|hay)\b', loom=r'\blooms?\s+(?:an?|the|his|her|their|its|into|onto|up|down|out|together|over|above|through|on|leaves|eggs|dirt|hay)\b', forge=r'\bforges?\s+(?:an?|the|his|her|their|its|into|onto|up|down|out|together|over|above|through|on|leaves|eggs|dirt|hay)\b', winch=r'\bwinchs?\s+(?:an?|the|his|her|their|its|into|onto|up|down|out|together|over|above|through|on|leaves|eggs|dirt|hay)\b', sickle=r'\bsickles?\s+(?:an?|the|his|her|their|its|into|onto|up|down|out|together|over|above|through|on|leaves|eggs|dirt|hay)\b', scythe=r'\bscythes?\s+(?:an?|the|his|her|their|its|into|onto|up|down|out|together|over|above|through|on|leaves|eggs|dirt|hay)\b', whip=r'\bwhips?\s+(?:an?|the|his|her|their|its|into|onto|up|down|out|together|over|above|through|on|leaves|eggs|dirt|hay)\b', ladle=r'\bladles?\s+(?:an?|the|his|her|their|its|into|onto|up|down|out|together|over|above|through|on|leaves|eggs|dirt|hay)\b',
    swing=r'\bswings?\s+(?:an?|the|his|her|on|from|in|back|open|over)\b', drill=r'\bdrills?\s+(?:an?|the|into|through)\b', glass=r'\b(?:of|from|made of|through|broken|behind)\s+glass\b', pool=r'\b(?:table|cue|balls?|billiard|snooker)\b', plane=r'\b(?:wood|carpenter|workbench|shavings)\b', kite=r'\b(?:bird|nest|feathers|prey)\b', turkey=r'\b(?:roast\w*|oven|plate|sliced|country|istanbul)\b', chicken=r'\b(?:roast\w*|fried|grilled|plate|curry|soup|oven)\b', fish=r'\b(?:fried|grilled|plate|chips|smoked|pan)\b', lamb=r'\b(?:roast\w*|grilled|plate|chop)\b', duck=r'\b(?:roast\w*|rubber|plastic|bath|plate)\b', pig=r'\b(?:guinea|piggy|bank)\b', sun=r'\b(?:hat|glasses|lounger|cream)\b', light=r'$^', giant=r'\bgiant\s+[a-z]', bow=r'$^', table=r'\btable of\b', cup=r'\bcup (?:final|winner)\b', planet=r'$^', drum=r'\b(?:oil|washing)\b', fork=r'\b(?:road|path|bicycle|bike)\b', pan=r'\bcamera\b', horse=r'\b(?:rocking|toy|wooden|chess)\b', tower=r'\b(?:watch|water|cell|control|eiffel|cooling)\b', knight=r'\bchess\b', queen=r'\b(?:chess|bee|ant)\b', king=r'\b(?:chess|cobra|penguin)\b', watch=r'\b(?:they|we|i|you|people|men|women|children|boys|girls|and|to|who|both|all|crowds?|\w+s)\s+watch\b|\bwatch\s+(?:an?|the|his|her|it|him|them|how|over|from|as)\b', glasses=r'\bglasses of\b|\b(?:wine|beer|champagne|drinking|empty|clink\w*)\s+glasses\b', shower=r'\b(?:rain|meteor|snow)\s+shower|\bshower of\b', jet=r'\bjets? of\b|\bwater jet', coat=r'\bcoats? of\b|\b(?:its|glossy|shaggy|thick|winter) coat\b', pen=r'\b(?:pig|sheep|cattle|goat|chicken|animal)s?\b', key=r'\b(?:piano|keyboard|press\w*)\b|\bkey to\b', mole=r'\b(?:cheek|face|skin|chin)\b', dress=r'\b(?:they|to|and|i|we)\s+dress\b', shield=r'\b(?:heat|wind)\s*shield', mask=r'\b(?:gas|oxygen|diving|surgical|face)\s+mask', flag=r'\bflag down\b', bowl=r'\bto bowl\b', belt=r'\b(?:conveyor|seat|asteroid)\s+belt', honey=r'\bhoney\s+(?:bee|badger)', anchor=r'\bnews\b', globe=r'\b(?:around|across) the globe\b', chocolate=r'\bchocolate\s+[a-z]', pie=r'\bpie chart\b', compass=r'\bcompass rose\b')   # the same word, another thing
def lib(w):                                                                        # is it a name of a thing? this dictionary, the big library, or who does something (a rider, an opener)
    from zvuk.opravy import library
    if 'nouns' not in _m: _m['nouns'] = {x[0] for x in load() if x[2] != 'wiki'} | set('seat seats web garden sergeant burglar chestnut lily pie soup tree officer guard band park yard shop market store factory club show race team fan lover nest trail track print case fight lime hose cover holder stand'.split())
    return w in _m['nouns'] or w in library() or bool(re.fullmatch(r'[a-z]{3,}(?:er|or|ist|man|men)', w)) and w not in ('over', 'under', 'after', 'never', 'ever', 'near', 'together', 'for', 'nor', 'higher', 'lower', 'faster', 'slower', 'closer', 'later', 'other', 'another', 'whether', 'rather', 'either', 'neither', 'further', 'inner', 'outer', 'forever')
def part_of(text, a, b):                                                           # does the word only say which kind, or whose part, or is it another meaning of the word? Then its usual look would describe something else. In doubt nothing is described: the model does better with a bare idea than with a wrong look
    w = re.sub(r'(?<=[a-z]{2})s$', '', text[a:b]); e = ELSE.get(text[a:b]) or ELSE.get(w)
    if e and re.search(e, text): return True
    n = re.match(r"(?:'s)?\s+([a-z-]+)", text[b:]); q = n and n[1]
    if q and q not in ENDS and q not in STOPS and not q.endswith('ing'):           # dragon head, Viking longship, apple pie, bear trap, car seats
        one = q[:-1] if q.endswith('s') and not q.endswith('ss') else q
        if q in ('size', 'shape', 'shaped') or re.fullmatch(PARTS, q) or q not in VERBS and one not in VERBS and one not in STUFF and (lib(q) or lib(one)): return True
    k = re.search(r'([a-z-]+)\s+$', text[:a]); k = k and k[1]
    return bool(k and k not in KIND and k not in STOPS and k not in STUFF and k not in VERBS and not re.fullmatch(COL, k) and lib('%s %s' % (k, w)) or k in ('doll', 'dog', 'bird', 'gingerbread', 'sand', 'chocolate', 'model', 'toy', 'paper', 'rubber', 'cardboard', 'lego', 'snow', 'ice', 'computer', 'sugar', 'wax', 'ceramic', 'inflatable', 'balloon', 'hot') and not (k in ('snow', 'ice') and w in ('field',)))   # a doll house, a sand castle, a chocolate rabbit
def thing_of(text, b):                                                             # "a kitchen knife", "a beach ball": the place only says which knife it is; a forest path or a city street is still that place
    n = re.match(r'\s+([a-z-]+)', text[b:]); q = n and re.sub(r'(?<=[a-z]{2})s$', '', n[1])
    return bool(q and n[1] not in ENDS and n[1] not in STOPS and n[1] not in VERBS and q not in VERBS and not re.fullmatch('path|road|street|house|church|square|scene|landscape|view|wall|floor|window|table|market|town|village|trail|track|edge|shore|coast|beach|lake|river|valley|hill|meadow|field|clearing|corner|interior|area|bridge|harbour|harbor|port|building|life|lane|alley|yard|cabin|hut|farm|garden|sky|cave|island', q) and lib(q))
def fights(text, a, look):                                                         # the usual look against what the text says itself: a wooden spoon was "a shiny steel bowl", a man in a blue shirt got a striped one, too
    m = re.search(r'\b(%s)\s+(?:[a-z-]+\s+)?$' % MADE, text[:a]); return bool(m and m[1].removesuffix('en') not in look or re.search(r'\b(?:%s)\b' % WEAR, look) and re.search(r'\b(?:%s)\b' % WEAR, text))
def enrich(en, photo=False, most=3):                                               # photo: the scene starts from a picture, which already shows how things look
    if len(en.split()) > 60: return en                                             # long enough already
    if not photo and story(en): return story(en)
    text = en.lower(); taken = []; used = set(); T, A, P = [], [], []
    for form, name, part, look in load():
        if form not in text: continue
        m = re.search(r'(?:\b(%s)\s+(?:and\s+(?:%s)\s+)?)?\b(%s)(e?s)?\b' % (COL, COL, re.escape(form)), text)
        if not m or (photo and part != 'always') or (name, part) in used or any(m.start(2) < b and a < m.end(2) for a, b in taken): continue
        taken.append((m.start(2), m.end(2))); used.add((name, part))
        if part == 'places' and not photo and thing_of(text, m.end(2)): continue
        if part not in ('always', 'places', 'light') and (part_of(text, m.start(2), m.end(2)) or fights(text, m.start(2), look)): continue
        if part in ('wiki', 'learnt'): m[1] or look and T.append((m.start(2), look)); continue            # a colour from the idea decides
        if part == 'places' and name in ('sea', 'lake', 'river', 'beach') and re.search(r'\b(storm\w*|rough|wild|frozen|high waves|big waves|huge waves)\b', text): continue   # the usual calm water would fight with the idea
        if part == 'places' and not re.fullmatch(r'\s*(?:(?:an?|the)\s+)?(?:(?!(?:in|on|by|at|under|near|over|through|with|and|of|behind|across|into|from)\b)\w+\s+){0,2}', text[:m.start(2)]): continue   # a place is described only when the idea is about it: beside a thing its description won and the thing was not drawn (408 ideas: seen in 51 %, with nothing added in 66 %)
        if look[0] == '*': (A if part == 'always' else P).append((m.start(2), look[1:])); continue
        w = m[2] + (m[3] or ''); many = bool(m[3]) or form != name and re.search(r'(ves|ies|mice|men|geese|es)$', form)
        look = re.sub(r'\{(.*?)\}', lambda q: re.split(r'\s+(?=%s)' % re.escape(form), m[0])[0].strip() if m[1] else q[1], look); T.append((m.start(2), ('The %s have ' if form in ('glasses', 'eyeglasses', 'sunglasses', 'scissors', 'pliers', 'headphones', 'fries', 'french fries', 'shoes', 'boots', 'gloves', 'skis') else 'Each of the %s has ' if many else 'The %s has ') % w + look + '.'))
    o = [x for _, x in sorted(T)[:most]] + [x for _, x in sorted(A)[:2]] + [x for _, x in sorted(P)[:2]]
    if not photo:
        if not re.search(TIME, text): o.append('Natural daylight falls from the side and makes soft shadows.')
        if not re.search(CAMERA, text): o.append('The camera stays still and shows the whole action from a short distance, nothing is cut off.')
    o = ' '.join([en.strip().rstrip('.') + '.'] + o) if o else en
    if winter(en):
        for a, b in COLD: o = re.sub(a, b, o)
    return o
def main(en):                                                                      # the main thing of the text, which should be in the picture whole -> '' = it is a place, or the text says how near the camera is
    if re.search(CAMERA, en.lower()) or blind(en)[1]: return ''
    t = next(iter(things(en, 1)), ''); return '' if not t or re.search(r'\b(smoke|steam|fog|mist|fire|flames?|rain|snow|clouds?|sky|lightning|stars|waves?|water)$', t) or any(re.fullmatch(r'(?:(?:%s)\s+)?%s(?:e?s)?' % (COL, re.escape(form)), t) for form, _, part, _ in load() if part == 'places') else t
def frame(en):                                                                     # the scene of the small AI says nothing about how near the camera is, and a bear without a head was drawn
    t = main(en); return 'The camera stays still at a distance and the whole %s is in the picture, with free space on all sides, nothing is cut off.' % t if t else ''
SAME = dict(rooster='chicken', **dict.fromkeys('man men woman women people crew viking vikings sailor sailors warrior warriors captain chief boy girl farmer soldier knight king'.split(), 'person'))
def same(w): return SAME.get(w) or ('person' if SAME.get(w.split()[-1]) == 'person' else w)   # "five men" -> person                                                     # names the check does not know -> the near name it knows; then the small AI looks for the right one
ENDS = set('stand stands look looks pull pulls hold holds grip grips lie lies sit sits watch watches wait waits gather lean leans turn turns rest rests hang hangs move moves rise rises beside toward towards against together close hard tight worn like just only still'.split())   # a name of a thing ends here
STUFF = set('whole vast dawn dusk storm wool leather metal iron steel wood cloth fabric linen fur silk cotton rough jagged early late pale dark cold wet dry edge pair line row group kind sort shoulder shoulders heavy old new small large big long short'.split())   # what a thing is made of or how it is, not a thing
def clean(w):                                                                      # words after an article -> only the name of the thing; [] = nothing that can be looked for ("grey wool stand", "oar handle tightly" cost an hour of useless sketches)
    for i, x in enumerate(w):
        if x in ENDS or x.endswith('ly') and x not in ('fly', 'family', 'lily', 'jelly', 'butterfly', 'dragonfly') or '-to-' in x or x == 'close-up': w = w[:i]; break
    if w[:1] == ['whole']: w = w[1:]
    return [] if not w or w[-1] in STUFF else w
def things(en, most=4):                                                            # the things the picture should show, for the check of the finished picture: "a red tractor on a field" -> ["red tractor", "field"]
    text = en.lower(); o = []
    for form, name, part, look in load():
        if part in ('always', 'light') or look[:1] == '*' and part != 'places': continue
        if form not in text: continue
        for m in re.finditer(r'(?:\b(%s)\s+)?\b%s(e?s)?\b' % (COL, re.escape(form)), text):
            if part != 'places' and part_of(text, m.start(), m.end()): continue
            if m[2] and form in VERBS and (w := re.search(r'([a-z]+) $', text[:m.start()])) and w[1] not in STOPS and w[1] not in ('two', 'three', 'four', 'many', 'some', 'several'): continue   # "the pendulum swings" is what it does, not swings on a playground
            if not any(m.start() < b and a < m.end() for a, b, _ in o): o.append((m.start(), m.end(), re.sub(r'\s+', ' ', m[0])))
    for m in re.finditer(BLIND, text): any(m.start() < b and a < m.end() for a, b, _ in o) or o.append((m.start(), m.end(), 'roller shutter' if 'shutter' in m[0] else 'awning' if 'awning' in m[0] else 'window blind'))   # the check knows these names best
    for m in re.finditer(r"\b(an?|the|two|three|four|some|his|her|its|with|and)\s+(?=((?:[a-z-]+\s?)+))", text):   # and whatever stands after an article
        w = []
        for x in m[2].split():
            if x in STOPS or (w or m[1] == 'and') and (x.endswith(('s', 'ed', 'ing')) and not x.endswith('ss')): break
            w.append(x)
        while w and w[0] in ('next', 'last', 'other', 'another', 'same', 'first', 'second'): w = w[1:]   # "the next room": only the room can be seen
        w = clean(w)[-3:]; i = m.start(2) + m[2].find(' '.join(w)); j = i + len(' '.join(w))
        if w and w[-1] not in VAGUE and len(w[-1]) > 2 and not any(i < b and a < j for a, b, _ in o): o.append((i, j, ' '.join(w)))
    m = re.match(r'((?:[a-z-]+\s){0,2}[a-z-]+)(?=\s*[.,]|\s+(?:in|on|at|by|under|near)\b)', text)   # "Old lamp." or "Lamp on a table.": the thing at the beginning without an article
    if m and len(m[1]) > 2 and not (W := set(m[1].split())) & STOPS and m[1].split()[-1] not in VAGUE and clean(m[1].split()) == m[1].split() and not any(m.start() < b and a < m.end() for a, b, _ in o): o.append((0, m.end(), m[1]))
    o = [x for x in dict.fromkeys(x for _, _, x in sorted(o)) if x.split()[-1] not in STUFF]; o = [x for x in o if not any(y != x and (y.endswith(x) or x == 'ship' and 'ship' in y) for y in o)]; p = [x for x in o if same(x) == 'person']; o = [x for x in o if x not in p[1:]];   # the same thing is looked for only once
    b = blind(en); return [b[0]] if b[1] and b[0] in o and story(en) else o[:most]   # a moving blind fills the picture, the house around need not be seen
def remind(en, only=None, most=2):                                                 # what things of the text are, from the library, for those this dictionary does not describe: used when the model did not draw them by itself. only = names to describe
    from zvuk.opravy import library; B = library(); mine = {f for f, *_ in load()}; o = []
    for t in things(en):
        w = re.sub(r'^(?:%s)\s+' % COL, '', t).split(); n = next((x for k in range(len(w)) for x in (' '.join(w[k:]), re.sub(r's$', '', ' '.join(w[k:]))) if x in B), None)
        if n and n not in mine and (only is None or t in only) and B[n][4]: o.append(B[n][4]); continue      # how it looks is better than what it is
        if n and n not in mine and (only is None or t in only): d = re.split(r'[;(:]', re.sub(r'^\([^)]*\)\s*', '', B[n][2]))[0].strip().rstrip('.'); d = re.sub(r'^(?:an?|the) %s (?:is|was) ' % re.escape(n), '', d, flags=re.I); o.append('The %s is %s%s.' % (t, '' if re.match(r'(?:an?|the|any|one) ', d, re.I) else 'an ' if d[:1].lower() in 'aeiou' else 'a ', d[:1].lower() + d[1:160]))
    return ' '.join(o[:most])
def looks(en):                                                                      # how the rare things look, for the first picture by FLUX; it knows a tractor or a cottage by itself and their looks only spoil the scene (a woman in a cottage was drawn in front of it), but a handcar or a halberd is right only with it (20 pairs of pictures)
    from zvuk import preklad; R = {x for *_, E in preklad.terms() for x in E}; return ' '.join(s for s in re.split(r'(?<=\.)\s+', enrich(en))[1:] for m in [re.match(r'(?:The|Each of the) (.+?) ha(?:s|ve)\b', s)] if m and (m[1] in R or m[1].removesuffix('s') in R or m[1].removesuffix('es') in R))
def look(en):                                                                       # one sentence about how the main thing looks: from this dictionary, else from the library
    m = [s for s in re.split(r'(?<=\.)\s+', enrich(en))[1:] if re.match(r'(?:The|Each of the) .*\b(?:has|have)\b', s)][:1]; return m[0] if m else remind(en, most=1)[:260]
def steady(en): return bool(main(en)) and not re.search(r'\b(approach\w*|closer|nearer|toward\w*|away|zoom\w*|grow\w*|leav\w*|arriv\w*|com(?:es|ing)|into|out of|fl(?:y|ies|ying)|pass(?:es|ing)?|camera (?:moves|follows|glides|flies)|turns?|jump\w*|open\w*)\b', en.lower())   # nothing comes nearer or goes away, so the size of things should stay
def known(t):                                                                      # does the program know how a thing looks? 'look' = yes, 'thing' = it only knows what it is, '' = it does not know the word (or the translation is wrong)
    from zvuk.opravy import library; B = library(); w = re.sub(r'^(?:%s)\s+' % COL, '', t).split()
    if any(re.search(r'\b%s(?:e?s)?$' % re.escape(form), ' '.join(w)) for form, *_ in load()): return 'look'
    n = next((x for k in range(len(w)) for x in (' '.join(w[k:]), re.sub(r's$', '', ' '.join(w[k:]))) if x in B), None); return 'look' if n and B[n][4] else 'thing' if n else ''
def facts(en):                                                                     # what the library knows about the things of the text: where they are found and what they are; for the small AI that writes the scene. A sentence about one real place is left out: every ship was "being built on Geoje Island, South Korea"
    from zvuk.opravy import library; B = library(); o = []
    for t in things(en, 2):
        w = re.sub(r'^(?:%s)\s+' % COL, '', t).split(); n = next((x for k in range(len(w)) for x in (' '.join(w[k:]), re.sub(r's$', '', ' '.join(w[k:]))) if x in B), None); b = B.get(n)
        if b: o += [y for y in ('' if len(b[5].split()) > 16 or re.search(r'\d|(?<=[a-z,] )[A-Z][a-z]|\b(?:can|may|could) be\b', b[5]) else b[5], re.split(r'[;(:]', re.sub(r'^\([^)]*\)\s*', '', b[2]))[0].strip()) if y]
    return ' '.join(o)[:400]
NAMED = dict(golden='yellow', gold='yellow', ginger='orange', cream='white', beige='brown', gray='grey', silver='grey', dark='black', reddish='red', brownish='brown', yellowish='yellow', whitish='white', blackish='black'); ANY = r'\b(cats?|kittens?|dogs?|pupp(?:y|ies)|horses?|cows?|rabbits?|bunn(?:y|ies)|chickens?|hens?|goats?|pigs?|ducks?|parrots?|birds?|fish|butterfl(?:y|ies)|mouse|mice|hamsters?|teddy bears?|toys?)$'   # these come in every colour
def colours(t, en=''):                                                             # colours the thing should have: what was asked for, else its own fur or feathers -> []: any, or it cannot be told
    from zvuk.misto import COLOURS; pure = lambda x: list(dict.fromkeys(NAMED.get(w, w) for w in re.findall(r'[a-z]+', x.lower()) if NAMED.get(w, w) in COLOURS))
    if re.search(r'\b(night|moon\w*|dark\w*|sunset|dusk|neon|fog|black and white|sepia|silhouette)\b', en, re.I): return []
    if re.match(r'(?:%s)\s' % COL, t): return pure(t.split()[0])
    if re.search(ANY, t): return []
    e = enrich('The ' + t + ' stands.'); m = re.search(r'has ([^.]*)\.', e) if 'The %s has' % t in e else None; return next((pure(x) for x in (re.split(r',| and ', m[1]) if m else re.split(r'[.,]| and ', remind('The ' + t))) if re.search(r'\b(fur|feathers|plumage|wool|coat)\b', x) and pure(x)), [])
GOES = r'\b(?:driv|rid|walk|sail|crawl|march|travel|float|jump|speed|climb|gallop|roll|glid|slid|cross|chas|rac|mov|ris|com|ru(?=n)|swi(?=m)|pass|go|run|swim|fly|fl)(?:e|es|s|ing|ning|ming|nning|mming|ies|n|m)?\b'
BLIND = r'\b((?:roller |window |fabric |cloth |canvas |lacquer |venetian |rolling )*(?:blinds?|shutters?|awnings?))\b'
DOWN, UP_ = r'\b(?:down\w*|clos\w*|lower\w*|cover\w*|shut|shuts|shutting|extend\w*|unroll\w*|unfold\w*|falls?|falling|descend\w*)\b', r'\b(?:up|upwards|open\w*|rais\w*|lift\w*|retract\w*|uncover\w*|rises?|rising)\b'
def blind(en):                                                                     # -> (name for the check, 'down' or 'up' or '') of a blind, shutter or awning in the text
    b = re.search(BLIND, en, re.I)
    if not b: return '', ''
    n = b[1].lower(); d, u = re.search(DOWN, en, re.I), re.search(UP_, en, re.I)
    return 'roller shutter' if 'shutter' in n or 'outdoor roller' in en.lower() else 'awning' if 'awning' in n else 'window blind', 'up' if u and not d else 'down' if d else ''
def story(en):                                                                     # a moving blind told as a change from ... to ...; "slowly coming down" alone gives a blind that is already down and stands
    g = re.search(r'\bgarage (?:door|gate)s?\b', en, re.I); u, d = re.search(UP_, en, re.I), re.search(DOWN, en, re.I)
    if g and (u or d):
        return 'A modern family house with a paved driveway. At first the garage is completely ' + ('closed by a light grey sectional garage door. Then the door slides straight up, its straight lower edge moves steadily from the ground to the top, until the garage is completely open and a car is visible inside.' if u and not d else
                'open and a car is visible inside. Then a light grey sectional garage door slides straight down, its straight lower edge moves steadily from the top to the ground, until the garage is completely closed.') + ' The camera stays still.'
    n, way = blind(en); part = next((x for x in re.split(r'(?<=[.!?])\s+|,\s*|\s+(?:and|while|where|with|on which)\s+(?=[^,.]*(?:%s))' % BLIND[2:-2].replace('(', '(?:', 1).replace('(?:(?:', '(?:(?:'), en) if re.search(BLIND, x, re.I)), '') if way else ''
    if not way or n == 'awning': return ''
    c = re.search(r'\b(%s|dark|light)\b' % COL, part, re.I); c = c[1].lower() if c else 'dark grey'
    w = 'flat %s fabric screen' % c if n == 'window blind' and re.search(r'cloth|fabric|canvas|lacquer|screen', part, re.I) else ('grey' if c == 'dark grey' else c) + (' roller shutter made of narrow straight horizontal slats' if n == 'roller shutter' else ' blind made of narrow straight horizontal slats' if re.search(r'venetian|slat|blinds', part, re.I) else ' roller blind made of one flat piece of fabric')
    rest = en.replace(part, '').strip(' ,.'); rest = re.sub(r'\s*(?:,|\band|\bwith|\bwhile)\s*$', '', re.sub(r'\s+,', ',', rest)); at = re.search(r'\b(?:on|of|at|over) (?:an?|the) ((?:[\w-]+ )*(?:house|building|cottage|shop|villa|cabin|school|hotel|garage|flat|office|terrace)\w*)', part, re.I); rest = ('A %s. ' % at[1] if at else '') + (rest[:1].upper() + rest[1:] + '. ' if len(rest) > 8 else '' if at else 'A modern house. '); s = w.split()[-1] if n == 'window blind' and 'screen' in w else 'shutter' if n == 'roller shutter' else 'blind'
    return rest + ('At first the large window is completely uncovered and the glass reflects the garden. Then a %s slides down from the box above the window between two slim side rails, always flat and close to the glass, its straight lower edge moves steadily from the top to the bottom, until the whole window is covered.' % w if way == 'down' else
                   'At first the large window is completely covered by a %s. Then the %s slides up into the box above the window between two slim side rails, always flat and close to the glass, its straight lower edge moves steadily from the bottom to the top, until the whole window is uncovered and the glass reflects the garden.' % (w, s)) + ' The camera stays still.'
MOOD = ((r'\b(?:night|midnight)\b', 'Night, black sky, deep darkness, moonlight, warm yellow glow.'), (r'\b(?:underwater|under (?:the )?(?:water|sea)|(?:bottom|floor|bed) of the (?:sea|ocean)|(?:sea|ocean) ?(?:floor|bed|bottom))\b', 'Underwater scene, deep blue-green water everywhere, rays of light from above, sand, bubbles.'),
    (r'^(?!.*\b(?:in|on|at|by|near|outside) (?:an? |the )?(?!action|use|work|detail|motion)(?:\w+ )?(?:workshop|factory|hall|garage|field|meadow|forest|woods?|street|yard|garden|beach|snow|desert|museum|moon|mars)\b).*\b(?:milling machine|lathe|drill press|cnc|machine tool)s?\b', 'Indoor metal workshop, concrete floor, other machines in the background.'))   # without a place the model put a milling machine on grass
def winter(en): return bool(re.search(r'\b(?:winter|snow(?! globe|ball| white)\w*|frost\w*|frozen (?:lake|river|pond|ground))\b', en, re.I)) and not re.search(INSIDE, en, re.I)
COLD = ((r'wide branches and dense (?:\w+ )*leaves', 'bare branches covered with snow'), (r'green bushes and moss', 'bare bushes and spruces covered with snow'), (r'between green banks', 'between snowy banks'), (r'\*?Tall green grass with small yellow and white flowers moves in a light wind', 'Smooth snow with a few dry stalks of grass covers the meadow'), (r'green reeds grow', 'dry reeds stand'))   # what the dictionary says about summer, in winter
WALKS = r'\b(?:walks?|goes|going|walking|runs?|running|jumps?|jumping|trots?|comes|coming|wanders?|steps?|stalks?|sneaks?)\b'; RIDES = r'\b(cars?|trucks?|lorry|lorries|tractors?|bus(?:es)?|sled(?:ge)?s?|sleighs?|bikes?|bicycles?|motorcycles?|vans?|jeeps?)$'
def mood(en): return ' '.join(x for x in (next((x for r, x in MOOD if re.search(r, en, re.I)), ''), ('Winter, %s, cold light.' % ('deep snow on the ground, bare trees and dark spruces with snow on the branches' if re.search(TREES, en, re.I) else 'snow on the ground')) if winter(en) and not re.search(r'\bdeep snow on the ground\b', en, re.I) and not re.search(MOOD[1][0], en, re.I) else '') if x)      # one word "night" is too little, the model paints a day; this stands at the beginning of the description
DOES = ((r'(?=.*\b(?:excavator|digger)s?\b).*\b(?:dig\w*|excavat(?:es|ing))\b', 'The metal arm bends down, the toothed bucket digs deep into the ground, scoops up a full load and lifts it while clumps fall off.'), (r'(?=.*\bmilling machines?\b).*\b(?:milling a|mills|machin(?:es|ing)|cut\w*)\b', 'The fast spinning steel cutter slowly moves along the clamped metal block and small shiny chips fly off.'),
    (r'(?=.*\b(?:villages?|towns?)\b).*\b(?:above|aerial|drone|bird|over|circl\w*)\b', 'Every house is different: small cottages, long barns and tall houses, roofs of various shapes and colours, crooked lanes, gardens, one church tower.'))
def does(en): return next((x for r, x in DOES if re.search(r, en, re.I | re.S)), '')   # the work of a machine told as a movement that can be seen; "digs" alone gave a machine that only stands
WATER = r'\b(?:lake|river|sea|ocean|pond|stream|beach|coast|shore|harbou?r)s?\b'; TREES = r'\b(?:forest|woods|jungle|garden|park|tree|grass|orchard)s?\b'
OUT = r'\b(?:meadow|field|hill|mountain|castle|village|town|cottage|farm|desert|valley|cliff|sky|lake|river|sea|ocean|beach|coast|shore)s?\b'; INSIDE = r'\b(?:inside|indoors?|room|kitchen|workshop|hall|garage|table|space|moon|mars)\b'
# leaves and grass only where some grow: named at sea they were drawn there, a ship stood in a meadow
GREEN = r'\b(?:grass\w*|meadows?|gardens?|fields?|parks?|lawns?|farm\w*|villages?|hills?|valleys?|pastures?|orchards?|bush\w*|flowers?|leaves|yards?|countryside|roads?|paths?)\b'
def air(en):                                                                       # in nature clouds, wind and water never stand; the text says it every time, because the sky was a still picture
    has = lambda x: re.search(x, en, re.I)
    if has(INSIDE) or has(MOOD[1][0]) or has(r'\bstorm\w*'): return ''
    o = ['Clouds drift slowly across the sky.'] * bool(has(OUT) and not has(MOOD[0][0]) and not has(r'\b(?:clear sky|cloudless|clouds?)\b')) + ['A light wind moves the branches and blows a little snow off them.' if winter(en) else 'A light wind moves the leaves and the grass.' if has(TREES) or has(GREEN) and not has(WATER) else 'A light wind blows.'] * bool((has(OUT) or has(TREES)) and not has(r'\bwind\w*')) + ['The water keeps moving in small waves.'] * bool(has(WATER) and not has(r'\b(?:frozen|ice|waves?)\b'))
    t = mover(en) if winter(en) and not has(r'\b(?:tracks?|traces?|footprints?|trail)\b') else ''
    if t and re.search(RIDES, t): o.append('It leaves two long tracks in the snow behind it.')
    elif t and has(WALKS) and not re.search(r'\b(boats?|ships?|trains?|locomotives?|planes?|birds?|clouds?|snow|water)$', t): o.append('It leaves a fresh line of footprints in the snow behind it.')
    return ' '.join(o)
def alive(en):                                                                     # the small AI may add a stream or snow: what it added has to move too -> the text with the missing sentences
    return ' '.join([en] + [s for s in re.split(r'(?<=\.)\s+', air(en)) if s and s not in en])
def comes(en, miss):                                                               # a scene from a photo: what the text wants and the photo does not show has to come into the picture, the model alone stays with the photo
    o = []
    for t in miss[:2]:
        if re.search(r'\b(?:door|doorway|gate)s?$', t): o.append('The camera moves steadily forward. A closed %s with a frame comes into view straight ahead, grows until it fills the picture and opens, and the camera passes through the open doorway into the place behind it.' % re.sub(r's$', '', t))
        else: o.append('Then %s %s slowly comes into view and stays clearly visible.' % ('an' if t[0] in 'aeiou' else 'a', t))
    return ' '.join(o)
ASKS = ((MOOD[1][0], 'under water', 'Is this whole scene under water, below the surface?'), (DOES[0][0], 'digging', 'Is the bucket of the excavator touching the ground or full of soil?'), (DOES[1][0], 'cutting', 'Is a cutting tool of a machine touching a piece of metal?'), (r'\bsmoke (?:rises|comes|goes|is coming)\b.*\bchimney', 'smoke from the chimney', 'Is smoke coming out of the chimney?'), (r'\b(?:winter|snowy|in (?:the )?snow)\b', 'snow on the ground', 'Is there snow on the ground?'))
def asks(en): return ['?%s|%s' % (n, q) for r, n, q in ASKS if re.search(r, en, re.I | re.S)]   # what happens and where: the check knows only things, an excavator standing on the sea had 100 %. The small AI answers
def dark(en): return bool(re.search(MOOD[0][0], en, re.I))                         # then the check wants a dark picture
def mover(en):                                                                     # the thing that should change its place: "a red tractor drives across a field" -> "red tractor"
    n, way = blind(en)
    if way: return n + '|' + way
    m = re.search(GOES, en, re.I); t = en[:m.start()] if m else ''; own = re.split(r'[,;.]|\b(?:while|and|where)\b', t)[-1]; L = things(own if own.strip() else t)   # "a cottage stands in snow, smoke rises": the smoke, not the cottage
    return next((x for x in L if not re.search(r'\b(camera|house|cottage|cabin|castle|village|building|tower|bridge|chimney|field|meadow|forest|sea|river|smoke|steam|fog)$', x)), '')
STOPS = set('you we they he she it i can could will would may see seen this these those there here not no a an the two three four some his her its that which who and or with without on in at of to from by over under near behind before after above below into onto across along through around between is are was were be has have had as while when where then slowly quickly gently very down up out off away fly run go'.split())
VAGUE = set('last next ending beginning end start transition moment you we they he she it i see seen can could look looks show shows shown same other another one ones result effect style day night morning evening camera wind background foreground way end side middle distance air scene picture video shot front back top bottom left right centre center light time moment weather view piece part thing axis photo video place'.split())
if __name__ == '__main__':
    import sys; print(enrich(' '.join(sys.argv[1:])))
