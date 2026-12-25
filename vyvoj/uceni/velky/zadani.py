import json,random,re,sys; sys.path.insert(0,'../../../engine'); from zvuk import slovnik as S, opravy as O
B=O.library(); O.library=lambda:B; own={f for f,*_ in S.load()}
MANY=set('grapes,sushi,pancakes,test tubes,scales,skis,sneakers,boots,high heels,glasses,gloves,bowling pins,dice,lightning,northern lights,bread,cheese,soup,garlic,broccoli,ivy,bamboo,lavender,bagpipes,window with roller shutters'.split(','))-{'window with roller shutters'}
art=lambda x: x if x in MANY else ('an ' if x[0].lower() in 'aeiou' else 'a ')+x
P=['in a forest','by a calm lake','on a green meadow','in the snow','on a sandy beach','in an old town street','in a workshop','on a wooden table','in a city at night','under high mountains','in a desert','in a garden','in the rain','in a large empty hall','on a grey concrete floor','at sunset']
r=random.Random(26); J=[]
L=[(l.split(':')[0],x.strip()) for l in open('veci.txt') if ':' in l for x in l.split(':',1)[1].split(',')]
for k,x in L:
    n=x if x in B else x[:-1] if x[:-1] in B else x.split()[-1] if ' ' in x and x.split()[-1] in B and False else None; b=B.get(n) if n else None
    d=re.split(r'[;(:]',re.sub(r'^\([^)]*\)\s*','',b[2]))[0].strip().rstrip('.') if b else ''; look=(b[4] if b and b[4] else 'The %s is %s%s.'%(x,'' if re.match(r'(?:an?|the|any|one) ',d,re.I) else 'an ' if d[:1].lower() in 'aeiou' else 'a ',d[:170]) if len(d)>8 else '')
    for q in (0,1):
        w=art(x)+(' '+r.choice(P) if q else ''); w=w[0].upper()+w[1:]+'.'; e=S.enrich(w); m=[s for s in re.split(r'(?<=\.)\s+',e)[1:] if re.match(r'(?:The|Each of the) .*\b(?:has|have)\b',s)][:1]
        J.append(dict(druh=k,vec=x,zadani=w,slovnik=e,knihovna=(w+' '+look).strip() if look else '',vzhled=(m or [look[:260]])[0],fakta=' '.join(y for y in ((b[5] if b else ''),d) if y)[:400]))
r.shuffle(J); json.dump(J,open('zadani.json','w'),ensure_ascii=False,indent=0); print(len(J),'s knihovnou',sum(bool(j['knihovna']) for j in J),'ve slovniku',sum(j['slovnik'].count('.')>3 for j in J))
for j in J[:5]: print(j)
