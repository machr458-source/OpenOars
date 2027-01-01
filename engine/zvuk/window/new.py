# Part of the window: the page "New video": Simple, Custom and Pro.
from tkinter import messagebox
from zvuk import mala
import re
import threading
import tkinter as tk
def add(app, win):                                                                     # app = the program (vlastni.py), win = what the parts of the window share
    AUTO, BG, BTN, CHOICES, EN, FILTERS, GO, INK, QUAL, SEA, SOFT = app.AUTO, app.BG, app.BTN, app.CHOICES, app.EN, app.FILTERS, app.GO, app.INK, app.QUAL, app.SEA, app.SOFT
    VOICES, WHITE, back, learnt, missing, pace, play, scrolled = app.VOICES, app.WHITE, app.back, app.learnt, app.missing, app.pace, app.play, app.scrolled
    setting, speak, t_, tip, voices_ready = app.setting, app.speak, app.t_, app.tip, app.voices_ready
    APP, B, C, F, NEW, R, S, area, button, cast, choose, column = win.APP, win.B, win.C, win.F, win.NEW, win.R, win.S, win.area, win.button, win.cast, win.choose, win.column
    combo, cur, entry, heavy, later, link, main_button, minutes = win.combo, win.cur, win.entry, win.heavy, win.later, win.link, win.main_button, win.minutes
    modes, page, pic, store, strong, text, tickbox, wrap = win.modes, win.page, win.pic, win.store, win.strong, win.text, win.tickbox, win.wrap
    def flip(k):
        store()
        if S[k] or k == 'rec' or heavy(k): S[k] = not S[k]; page('new')
        if k == 'rec' and S[k] and R._api.get('sp'): R._api['sp'].focus_set()
    # --- 1. assignment, simple
    def by_ai(m, x):                                                               # what the small AI added to this scene: visible, can be changed, erased or written again -> keeps the change
        k = x['text'].strip(); o = S['dopsano'].get(k)
        if not o or not S['ai']: return lambda: None
        h = tk.Frame(m, bg=BG); h.pack(fill='x', pady=(10, 4)); text(h, t_('Scénu dopsala malá AI (anglicky). Můžeš ji změnit nebo smazat.'), 11, fg=SOFT).pack(side='left'); link(h, t_('Napsat znovu'), lambda: (store(), S['dopsano'].pop(k, None), cur.update(keep=None), page('new'))).pack(side='right'); a = area(m, 2, 12); a.pack(fill='x', pady=(0, 6)); a.insert('1.0', o[0]); R._api['by'] = a
        def keep():
            z = a.get('1.0', 'end').strip()
            if k in S['dopsano'] and z != o[0]: S['dopsano'][k] = [z] + (o[1:] if z else [])
        return keep
    def p_new():
        if S['podrobne']: return p_adv()
        x = S['sceny'][0]; m = column(); h = tk.Frame(m, bg=BG); h.pack(fill='x', pady=(10, 14)); text(h, t_('Co má být na obrázku?') if S['foto'] else t_('Co má být ve videu?'), 24, True).pack(side='left'); modes(h).pack(side='right')
        tx = area(m, 5, 15); tx.pack(fill='x'); tx.insert('1.0', x['text'])
        if not x['text']: link(m, t_('Nevíš? Vlož si příklad'), lambda: (x.update(text=t_('Stará dřevěná loď pluje po klidném moři při západu slunce. Kamera se pomalu přibližuje.')), cur.update(keep=None), page('new'))).pack(anchor='w')
        by = by_ai(m, x); g = tk.Frame(m, bg=BG); g.pack(fill='x', pady=14)
        button(g, ('✓ ' if S['foto'] else '+ ') + t_('Jen obrázek'), lambda: flip('foto'), bg=SEA if S['foto'] else BTN).pack(side='left', padx=(0, 8))
        if S['foto']: pass                                                         # no beginning, speech or music for a picture
        elif x['img']: tk.Label(g, image=pic(x['img'], 74, 42), bg=BG, bd=0).pack(side='left', padx=(0, 6)); button(g, '✕ ' + t_('Fotka'), lambda: (store(), x.update(img=None), page('new')), bg=SEA).pack(side='left', padx=(0, 8))
        else: button(g, '+ ' + t_('Fotka'), lambda: choose(x, 'img')).pack(side='left', padx=(0, 8))
        if x['img'] and not S['foto']:                                             # a second photo: the video goes from the first one to it
            if x['end']: tk.Label(g, image=pic(x['end'], 74, 42), bg=BG, bd=0).pack(side='left', padx=(0, 6))
            button(g, ('✕ ' if x['end'] else '→ ') + t_('Přechod na druhou fotku'), lambda: (store(), x.update(end=None), page('new')) if x['end'] else choose(x, 'end'), bg=SEA if x['end'] else BTN).pack(side='left', padx=(0, 8))
        for k, n in () if S['foto'] else (('hudba', t_('Hudba')), ('zvuky', t_('Zvuky'))): button(g, ('✓ ' if S[k] else '+ ') + n, lambda k=k: flip(k), bg=SEA if S[k] else BTN).pack(side='left', padx=(0, 8))
        button(g, t_('Filmový') if S['film'] else t_('Realistický'), lambda: flip('film'), bg=BTN).pack(side='left', padx=(0, 8))   # a click changes it
        S['foto'] or cast(g)
        f = tk.Frame(m, bg=BG); f.pack(fill='x', pady=(8, 0)); main_button(f, t_('Vytvořit obrázek') if S['foto'] else t_('Vytvořit video'), win.go).pack(side='left'); es = text(f, '', fg=SOFT); es.pack(side='left', padx=18)
        def keep(): by(); x['text'] = tx.get('1.0', 'end').strip()
        def est(*_): keep(); es.config(text=t_('Bude to trvat asi %d min') % minutes()[0])
        cur['keep'] = keep; tx.bind('<KeyRelease>', est); est(); tx.focus_set(); R._api.update(tx=tx, sp=None)
    # --- 1. assignment, detailed: three parts, one of them visible
    def p_adv():
        foot = tk.Frame(B, bg=WHITE, padx=22, pady=12); foot.pack(side='bottom', fill='x'); L = tk.Frame(B, bg=BG, padx=16, pady=18, width=258); L.pack(side='left', fill='y'); L.pack_propagate(False); O = tk.Frame(B, bg=BG); O.pack(side='left', fill='both', expand=True); m = scrolled(O, BG); R._f = m; m = tk.Frame(m, bg=BG, padx=16, pady=18); m.pack(fill='x'); modes(L, True).pack(fill='x', pady=(0, 18))
        def tab(k): store(); cur['tab'] = k; page('new')
        w_ = [t_('Řeč') if S['rec'] else '', t_('Hudba') if S['hudba'] else '', t_('Zvuky') if S['zvuky'] else '']
        for n, (k, a, b) in enumerate((('sceny', t_('Scény'), str(len(S['sceny']))), ('zvuk', t_('Zvuk'), ', '.join(x for x in w_ if x) or t_('bez zvuku')), ('obraz', t_('Obraz'), t_(S['kvalita']).split(' (')[0]))): button(L, '%d.  %s\n      %s' % (n + 1, a, b), lambda k=k: tab(k), bg=SEA if cur['tab'] == k else BG, font=F(12, 'bold') if cur['tab'] == k else F(), anchor='w', justify='left', padx=12, pady=9).pack(fill='x', pady=2)
        su = text(foot, '', fg=SOFT); main_button(foot, t_('Vytvořit obrázek') if S['foto'] else t_('Vytvořit video'), win.go, pady=9).pack(side='right'); su.pack(side='left'); foot.lift()                # Tab comes to it last
        def est(*_):
            cur['keep'] and cur['keep']()
            try: n, q = minutes(); su.config(text=t_('Scén: %d, celkem %d s') % (len(q), round(sum(x['sec'] for x in q))) + '   ·   ' + t_('Bude to trvat asi %d min') % n)
            except Exception: su.config(text='')
        dict(sceny=a_scenes, zvuk=a_sound, obraz=a_picture)[cur['tab']](m, est); est()
    def a_scenes(m, est):
        Z = S['sceny']; cur['at'] = i = min(cur['at'], len(Z) - 1); x = Z[i]; st = tk.Frame(m, bg=BG); st.pack(fill='x')
        def pick(k): store(); cur['at'] = k; page('new')
        def add(): store(); Z.insert(i + 1, dict(NEW)); cur['at'] = i + 1; page('new')
        def move(d): store(); Z.insert(i + d, Z.pop(i)); cur['at'] = i + d; page('new')
        def drop():
            if (x['text'] or x['img']) and not messagebox.askyesno(APP, t_('Smazat scénu %d?') % (i + 1)): return
            cur['keep'] = None; Z.pop(i); cur['at'] = max(0, i - 1); page('new')
        for k, z in enumerate(Z):                                                  # film strip
            c = tk.Frame(st, bg=GO if k == i else BG, padx=2, pady=2); c.grid(row=k // 6, column=k % 6, padx=(0, 6), pady=(0, 6)); kw = dict(image=pic(z['img'], 96, 54), compound='center') if z['img'] else dict(image=R._e, compound='center'); button(c, str(k + 1), lambda k=k: pick(k), font=F(14, 'bold'), padx=0, pady=0, highlightcolor=INK, bg=BTN, **kw).pack()
        if len(Z) < 36: c = tk.Frame(st, bg=BG, padx=2, pady=2); c.grid(row=len(Z) // 6, column=len(Z) % 6, pady=(0, 6)); button(c, '+ ' + t_('Scéna'), add, image=R._e, compound='center', padx=0, pady=0, bg=BG, fg='#7fcdf5').pack()
        h = tk.Frame(m, bg=BG); h.pack(fill='x', pady=(12, 6)); text(h, t_('Scéna %d: co se děje?') % (i + 1), 15, True).pack(side='left', padx=(0, 14)); S['foto'] or cast(h, pady=3)
        if len(Z) > 1:
            link(h, t_('Smazat'), drop).pack(side='right')
            if i < len(Z) - 1: link(h, '→', lambda: move(1)).pack(side='right')
            if i: link(h, '←', lambda: move(-1)).pack(side='right')
        tx = area(m, 4, 13); tx.pack(fill='x'); tx.insert('1.0', x['text']); ti = wrap(text(m, '', 11, fg='#f0c26a')); ti.pack(fill='x'); by = by_ai(m, x); g = tk.Frame(m, bg=BG); g.pack(fill='x', pady=(6, 0), before=ti); vo_ = {}; ch = dict(x.get('volby') or {})
        def flow(e=None, g=g):                                                     # what does not fit goes to the next line
            X = Y = 0; W = max(g.winfo_width(), 200); g.update_idletasks()
            for b in g.winfo_children():
                w, h = b.winfo_reqwidth(), b.winfo_reqheight(); X, Y = (0, Y + h + 6) if X and X + w > W else (X, Y); b.place(x=X, y=Y); X += w + 8
            g.config(height=Y + h)
        def chip(k, a, ys, get, put):                                              # a small menu that shows what is chosen
            b = tk.Menubutton(g, font=F(11), activebackground=SEA, activeforeground=INK, relief='flat', padx=12, pady=7, cursor='hand2', takefocus=True, highlightthickness=2, highlightbackground=BG, highlightcolor=GO); mm = tk.Menu(b, tearoff=0, font=F(), bg=WHITE, fg=INK, activebackground=SEA, activeforeground=INK); b.config(menu=mm)
            def show_(): y = get(); b.config(text=(t_(next(n for n, v in ys if v == y)) if y else a) + ' ▾', bg=SEA if y else BTN, fg=INK)
            def take(v): put(v); show_(); flow(); est()
            for n, v in ((t_('nevybráno'), None), *((t_(n), v) for n, v in ys)): mm.add_command(label=n, command=lambda v=v: take(v))
            show_(); vo_[k] = take
        for k, a, ys in CHOICES: chip(k, t_(a), [(y, y) for y, _ in ys], lambda k=k: ch.get(k), lambda v, k=k: ch.update({k: v}))
        chip('filtr', t_('Filtr') if len(Z) == 1 else t_('Filtr videa'), FILTERS, lambda: S['filtr'], lambda v: S.update(filtr=v)); g.bind('<Configure>', flow); flow()
        g = tk.Frame(m, bg=BG); g.pack(fill='x', pady=(12, 0))
        for n, (side, t) in enumerate((('img', t_('Fotka na začátku')), ('end', t_('Fotka na konci')))):
            c = tk.Frame(g, bg=BG); c.grid(row=0, column=n, sticky='nw', padx=(0, 18)); text(c, t, 11, fg=SOFT).pack(anchor='w', pady=(0, 4)); r = tk.Frame(c, bg=BG); r.pack(anchor='w'); button(r, '' if x[side] else '+', lambda s_=side: choose(x, s_), image=pic(x[side], 128, 74) if x[side] else R._e2, compound='center', font=F(18), padx=0, pady=0).pack(side='left')
            if x[side]: link(r, '✕', lambda s_=side: (store(), x.update({s_: None}), page('new'))).pack(side='left', anchor='n')
        c = tk.Frame(g, bg=BG); c.grid(row=0, column=2, sticky='nw'); text(c, t_('Délka'), 11, fg=SOFT).pack(anchor='w', pady=(0, 4)); LE = {t_('sama podle popisu'): None, **{'%d s' % n: n for n in (3, 5, 8, 10, 15, 20)}}; le = tk.StringVar(value=next((a for a, b in LE.items() if b == x['sec']), '%d s' % (x['sec'] or 5))); LE.setdefault(le.get(), x['sec']); combo(c, le, list(LE), 18).pack(anchor='w'); JO = {t_('navazuje na předchozí'): True, t_('nový záběr'): False}; jo = tk.StringVar(value=[a for a, b in JO.items() if b == x['join']][0])
        if i and not x['img']: text(c, t_('Začátek scény'), 11, fg=SOFT).pack(anchor='w', pady=(8, 4)); combo(c, jo, list(JO), 18).pack(anchor='w')
        cm = tk.StringVar(value=S['spolecne'])
        if len(Z) > 1: text(m, t_('Co platí pro všechny scény (hrdina, místo, styl)'), 11, fg=SOFT).pack(anchor='w', pady=(16, 4)); entry(m, cm).pack(fill='x', ipady=7)
        def keep(): by(); x.update(text=tx.get('1.0', 'end').strip(), sec=LE[le.get()], join=JO[jo.get()], volby={k: v for k, v in ch.items() if v}); S['spolecne'] = cm.get().strip()
        def hint(*_): keep(); ti.config(text=tip(x['text'], x['sec'] or 0, x['end'])); est()
        def spread():                                                              # a pasted story with empty lines becomes several scenes
            Q_ = [b.strip() for b in re.split(r'\n\s*\n', tx.get('1.0', 'end').strip()) if b.strip()]
            if len(Q_) > 1: keep(); x['text'] = Q_[0]; cur['keep'] = None; Z[i + 1:i + 1] = [dict(NEW, text=b, join=False) for b in Q_[1:36]]; page('new')
        cur['keep'] = keep; tx.bind('<KeyRelease>', hint); tx.bind('<<Paste>>', lambda e: R.after(50, spread)); [v.trace_add('write', hint) for v in (le, jo)]; hint(); tx.focus_set(); R._api.update(tx=tx, add=add, spread=spread, le=le, volby=vo_)
    def a_sound(m, est):
        def block(k, n, d): f = tk.Frame(m, bg=WHITE, padx=16, pady=14); f.pack(fill='x', pady=(0, 12)); h = tk.Frame(f, bg=WHITE); h.pack(fill='x'); text(h, n, 14, True).pack(side='left'); button(h, t_('Zapnuto') if S[k] else t_('Vypnuto'), lambda: flip(k), bg=SEA if S[k] else BTN, pady=4).pack(side='right'); S[k] or wrap(text(f, d, 11, fg=SOFT)).pack(fill='x', pady=(4, 0)); return f
        sp = None; vo, mu, sn = tk.StringVar(value=t_(S['hlas'])), tk.StringVar(value=S['styl']), tk.StringVar(); f = block('rec', t_('Řeč'), t_('Někdo ve videu mluví nebo vypráví.'))
        if S['rec']:
            sp = area(f, 3); sp.pack(fill='x', pady=(10, 4)); sp.insert('1.0', S['rec_text']); wrap(text(f, t_('Rozhovor: každou větu na nový řádek, třeba  Babička: Pojďte jíst!'), 11, fg=SOFT)).pack(fill='x'); q = tk.Frame(f, bg=WHITE); q.pack(fill='x', pady=(10, 0)); text(q, t_('Hlas')).pack(side='left'); combo(q, vo, [t_(AUTO)] + [t_(v) for v in (VOICES if app.UI == 'cs' else EN)], 24).pack(side='left', padx=10); hi = wrap(text(f, '', 11, fg=SOFT))
            def hear():
                store(); hb.config(state='disabled'); hi.pack(fill='x', pady=(6, 0)); say = lambda x: later(hi.config, dict(text=x))
                def w():
                    try:
                        if S['rec_text']: voices_ready(say, {}); g_ = []; o, d = speak(S['rec_text'], S['hlas'], say, '\n'.join(x['text'] for x in S['sceny']), g_, learnt()['hlasy']); say(t_('Řeč trvá %.1f s. Mluví: %s') % (d, ', '.join(dict.fromkeys(g_)))); play(o)
                        else: say(t_('Nejdřív napiš, co má zaznít.'))
                    except Exception as x: say(t_('Chyba hlasu: ') + repr(x)[:250])
                    later(lambda: hb.winfo_exists() and hb.config(state='normal'))
                threading.Thread(target=w, daemon=True).start()
            hb = button(q, t_('Poslechnout'), hear); hb.pack(side='left')
            if C and C[1] >= 10:
                nv = tk.BooleanVar(value=bool(setting().get('prirozene')))
                def natural():
                    from zvuk import verze
                    if nv.get() and missing(verze.REC) and not messagebox.askyesno(APP, t_('Přirozené hlasy potřebují jednou stáhnout asi 13,6 GB. Stáhnou se při prvním použití. Zapnout?')): nv.set(False); return
                    setting(prirozene=nv.get())
                tickbox(f, t_('Přirozené hlasy (připravují se déle)'), nv, natural).pack(anchor='w', pady=(10, 0))
            pu = tk.BooleanVar(value=S['pusa']); f.u = pu; tickbox(f, t_('Postava ve videu mluví: otevírá pusu podle řeči (musí být vidět zepředu)'), pu, lambda: S.update(pusa=pu.get())).pack(anchor='w', pady=(6, 0))
        f = block('hudba', t_('Hudba'), t_('Hudba na pozadí.'))
        if S['hudba']: text(f, t_('Jaká má být? Prázdné = podle děje'), 11, fg=SOFT).pack(anchor='w', pady=(10, 4)); entry(f, mu).pack(fill='x', ipady=7)
        f = block('zvuky', t_('Zvuky'), t_('Vlny, kroky, vítr a jiné zvuky děje.')); SN = {t_('Podle popisu'): 'moss', t_('Podle obrazu (jen nekomerčně)'): 'mmaudio'}; sn.set(next(a for a, b in SN.items() if b == S['druh']))
        zt = tk.StringVar(value=S['zvuk_text'])
        if S['zvuky']: text(f, t_('Co má být slyšet? Třeba pískot gum. Prázdné = podle děje'), 11, fg=SOFT).pack(anchor='w', pady=(10, 4)); entry(f, zt).pack(fill='x', ipady=7); S['custom'] or combo(f, sn, list(SN), 32).pack(anchor='w', pady=(10, 0))
        def keep(): S.update(hlas=back(vo.get(), VOICES), styl=mu.get().strip(), druh=SN[sn.get()], zvuk_text=zt.get().strip()); sp and S.update(rec_text=sp.get('1.0', 'end').strip())
        cur['keep'] = keep; R._api.update(sp=sp)
    def a_picture(m, est):
        def opts(t, k, V_):                                                        # every choice is visible with a short explanation
            text(m, t, 14, True).pack(anchor='w', pady=(0, 6)); g = tk.Frame(m, bg=BG); g.pack(fill='x', pady=(0, 18))
            for n, (v, a, b) in enumerate(V_): button(g, a + ('  ✓' if S[k] == v else '') + ('\n' + b if b else ''), lambda v=v: (store(), S.update({k: v}), page('new')), bg=SEA if S[k] == v else BTN, justify='left', anchor='w', padx=14, pady=10).grid(row=n // 2, column=n % 2, sticky='nsew', padx=(0, 8), pady=(0, 8)); g.columnconfigure(n % 2, weight=1, uniform='o')
        opts(t_('Co má vzniknout'), 'foto', [(False, t_('Video'), ''), (True, t_('Jen obrázek'), t_('z první scény, bez zvuku'))])
        opts(t_('Kvalita'), 'kvalita', [(q, t_(q).split(' (')[0], '%s   ·   %s' % (t_(q).split(' (')[1].rstrip(')'), t_('asi %d min na 5 s') % max(1, round(pace(win.mins) * QUAL[q][2])))) for q in QUAL])
        opts(t_('Vzhled'), 'film', [(True, t_('Filmový'), t_('barvy a světlo jako z kina')), (False, t_('Realistický'), t_('jako natočené obyčejnou kamerou'))])
        if S['custom']:                                                            # format, quality, look and movement; the rest is up to the program
            opts(t_('Tvar'), 'tall', [(False, t_('Na šířku'), t_('počítač, televize')), (True, t_('Na výšku'), t_('telefon'))]); opts(t_('Plynulost'), 'plynule', [(False, t_('Běžná'), t_('rychlejší')), (True, t_('24 snímků za vteřinu'), t_('ostřejší obraz, klidnější pohyb, trvá déle'))])
            link(m, t_('Nastavit všechno ručně'), lambda: (store(), S.update(custom=False), page('new'))).pack(anchor='w'); return
        opts(t_('Hlídat zadání'), 'hlidat', [(True, t_('Kontrolovat obraz'), t_('když něco z popisu chybí, zkusí jiný náčrt')), (False, t_('Nekontrolovat'), t_('rychlejší'))])
        opts(t_('Popis scény'), 'vzhled', [(True, t_('Doplnit vzhled'), t_('program přidá, jak věci vypadají')), (False, t_('Jen můj text'), t_('přesně jak jsem ho napsal'))])
        mala.able(C) and opts(t_('Scéna'), 'ai', [(True, t_('Dopíše malá AI'), t_('místo, světlo a pohyb; poprvé stáhne 4,5 GB')), (False, t_('Nechat na mně'), t_('nic se nevymýšlí'))])
        strong and opts(t_('První obrázek'), 'flux', [(True, t_('Nakreslí FLUX'), t_('přesnější a hezčí scéna; poprvé stáhne 5 GB')), (False, t_('Rovnou video'), t_('o minutu až dvě rychlejší'))])
        opts(t_('Hrany'), 'neat', [(True, t_('Vyhladit a doostřit'), t_('čistší vlasy, lana a okraje, asi o půl minuty déle')), (False, t_('Nechat, jak vyjdou'), t_('rychlejší'))])
        opts(t_('Plynulost'), 'plynule', [(False, t_('Běžná'), t_('rychlejší')), (True, t_('24 snímků za vteřinu'), t_('ostřejší obraz, klidnější pohyb, trvá déle'))])
        opts(t_('Obličeje lidí'), 'obliceje', [(True, t_('Zpřesnit'), t_('malé obličeje se dopočítají, trvá to déle')), (False, t_('Nechat, jak vyjdou'), t_('rychlejší'))])
        opts(t_('Tvar'), 'tall', [(False, t_('Na šířku'), t_('počítač, televize')), (True, t_('Na výšku'), t_('telefon'))]); opts(t_('Kolik pokusů'), 'pokusu', [(1, '1', ''), (2, '2', t_('vybereš si lepší')), (3, '3', ''), (4, '4', '')])
    win.flip, win.p_new, win.p_adv = flip, p_new, p_adv
