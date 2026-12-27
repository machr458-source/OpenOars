# A clip for a song: its lines with their times -> shots cut on the beat -> the small AI writes who is in it and what we see in every shot. The song and its text belong to the user, nothing leaves the computer.
#   python clip.py song.json plan.json       song = {title, about, length, beats: [s], lines: [[start, text], ...]} ('' = only music)
import os, sys, re, json; os.environ['USE_HUB_KERNELS'] = 'NO'
SHOT, LONGEST = 3.9, 5.4
WORLD = '''You prepare a music video. From the title, the text of the song and the wish of the author write ONE sentence of at most 40 words in plain English: first the time and the place exactly as the author wishes, then how the main character looks (age, hair, beard, clothes and their colours) and who is with him. Nothing broken, no action. Real things only, invented people, no names.'''
SCENE = '''You write shots for a realistic music video. You get the world of the video, the line that is being sung and WHAT TO SHOW.
Write what the camera sees: two short sentences in plain English, present tense, at most 40 words. The first sentence begins with the thing from WHAT TO SHOW and gives it ONE simple visible movement that fits the line. The second one says the place, the light and the weather.
Use the real things named in the line: when the line has a spoon, a map or a gull, we see the spoon, the map or the gull. Never explain a feeling, a joke or a figure of speech. Everything belongs to the time and place of the world. No text, no camera words, no singing.'''
W_ = 'World: A small farm in the mountains in the 1920s, a thin grey-haired farmer in a brown coat, his wife and three children.\n'
SHOW = [(W_ + 'Line: My lantern lost its argument with the wind\nWHAT TO SHOW: a close view of a thing from the line', 'An old iron lantern swings on a hook and its small flame goes out. Dark farmyard at night, strong wind blows dry leaves around it.'),
        (W_ + 'Line: We laughed about the winter\nWHAT TO SHOW: the people together', 'The farmer, his wife and three children sit around a wooden table and laugh. Small dark kitchen, warm light of one candle, snow behind the window.'),
        (W_ + 'Line: (only music)\nWHAT TO SHOW: the wide landscape', 'High mountains rise above a green valley and thin fog slowly moves over it. First golden light of the morning, a small farm far below.')]
THING, MAN, ALL, WIDE, HANDS = 'a close view of a thing from the line', 'the main character', 'the people together', 'the wide landscape', 'a close view of hands doing what the line says'
DULL = set('line time name names man men king day days dawn sign joke debt advice way direction counsel score breath heart one crew course back hand hands half crack grain cut talk storm bay moment song word words night morning life love world thing things call count right wrong mother father old cold hard sea shoulder strain gold ridge dark sir let hold raise down next this that came come stole pale mine wind rain two all not the and for was his her our you who had has one out off low dry far set now then how why can got get did say said like too yet ran run see saw war'.split())   # words of a song that are no thing for a close view
def named(line):                                                                   # things of the line that can be shown: "I packed one spoon, a whetstone" -> ["spoon", "whetstone"]; what comes after "like" is only a comparison
    from zvuk.opravy import library; from zvuk.slovnik import load; B = library(); D = {f for f, _, p, _ in load() if p in ('things', 'wiki')}; o = []
    for w in re.findall(r"[a-z']+", re.split(r'\blike\b', line.lower())[0]):
        n = next((x for x in (w, re.sub(r's$', '', w), re.sub(r'es$', '', w)) if (x in D or x in B and len(x) > 2) and x not in DULL and w not in DULL), None)
        if n and w not in o and not re.search(r'(?:ed|ing|ly)$', w): o.append(w)
    return o[:2]
def shots(lines, length, beats):                                                   # -> [[start, end, number of the line]]: every shot begins on a beat, long lines get more shots
    o = []; near = lambda t: next((b for b in sorted(beats or [], key=lambda b: abs(b - t))[:1] if abs(b - t) < .4), t)
    L = [x for x in lines]; L = ([[0., '']] if L[0][0] > 1.5 else []) + L
    for i, (a, _) in enumerate(L):
        b = L[i + 1][0] if i + 1 < len(L) else length; n = max(1, round((b - a) / SHOT)); n += (b - a) / n > LONGEST
        o += [[a + (b - a) * k / n, i] for k in range(n)]
    T = [0.] + [near(t) for t, _ in o[1:]] + [length]; return L, [[round(T[k], 3), round(T[k + 1], 3), o[k][1]] for k in range(len(o)) if T[k + 1] - T[k] > .8]
def write(J, say=print):
    import torch; from zvuk import mala; t, m, dev, _ = mala.load()
    def ask(system, show, user, most):
        M = [dict(role='system', content=system)] + [dict(role=r, content=c) for x in show for r, c in zip(('user', 'assistant'), x)] + [dict(role='user', content=user)]; x = t.apply_chat_template(M, add_generation_prompt=True, enable_thinking=False, return_tensors='pt', return_dict=True).to(dev)
        with torch.no_grad(): y = m.generate(**x, max_new_tokens=most, do_sample=False, repetition_penalty=1.05)
        y = t.decode(y[0][x['input_ids'].shape[1]:], skip_special_tokens=True).strip().replace('\n', ' '); return y[:y.rfind('.') + 1] or y
    L, S = shots(J['lines'], J['length'], J.get('beats')); song = ' / '.join(x for _, x in J['lines'] if x); W = J.get('world') or ask(WORLD, [('Title: The Last Lantern\nWish of the author: a mountain farm long ago\nText: My lantern lost its argument with the wind / I count the sheep again', 'A small farm high in the mountains in the 1920s, a thin farmer about sixty years old with short grey hair and a brown wool coat, his wife in a blue dress and their three children.')], 'Title: %s\n%sText: %s' % (J['title'], 'Wish of the author: %s\n' % J['about'] if J.get('about') else '', song), 110); say('WORLD', W); o = []
    for n, (a, b, i) in enumerate(S):
        seen = named(L[i][1]); k = sum(x['n'] == i for x in o)                   # k = which shot of the same line
        v = (WIDE, ALL, MAN, WIDE, ALL)[n % 5] if not L[i][1] else ('a close view of the ' + ' and the '.join(seen[:2]) if seen and not k else (ALL, MAN, HANDS, WIDE)[(n + k) % 4])
        copy = {y for _, z in SHOW for y in re.split(r'(?<=\.)\s+', z)}; x = ask(SCENE, SHOW, 'World: %s\nLine: %s\nWHAT TO SHOW: %s' % (W, L[i][1] or '(only music)', v), 90); x = ' '.join(y for y in re.split(r'(?<=\.)\s+', x) if y not in copy) or W; o.append(dict(start=a, end=b, line=L[i][1], n=i, view=v, scene=x)); say('%6.1f %4.1f s | %s | %s | %s' % (a, b - a, L[i][1][:40], v[:45], x))
    return dict(title=J['title'], world=W, length=J['length'], shots=o)
if __name__ == '__main__':
    sys.path[0] = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); J = json.load(open(sys.argv[1], encoding='utf-8')); json.dump(write(J, lambda *x: print(*x, flush=True)), open(sys.argv[2], 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
