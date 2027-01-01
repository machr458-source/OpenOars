# Part of the window: the page with characters.
from PIL import Image
from tkinter import messagebox
import os
import threading
import tkinter as tk
def add(app, win):                                                                     # app = the program (vlastni.py), win = what the parts of the window share
    BG, BTN, Cancel, DARK, GO, No, SEA, SOFT, STOP, _m, english = app.BG, app.BTN, app.Cancel, app.DARK, app.GO, app.No, app.SEA, app.SOFT, app.STOP, app._m, app.english
    fetch_models, gb, halt_all, missing, t_ = app.fetch_models, app.gb, app.halt_all, app.missing, app.t_
    APP, C, F, LOCK, R, S, area, busy, button, column, cur, entry = win.APP, win.C, win.F, win.LOCK, win.R, win.S, win.area, win.busy, win.button, win.column, win.cur, win.entry
    later, link, main_button, page, pic, text, wrap = win.later, win.link, win.main_button, win.page, win.pic, win.text, win.wrap
    def p_who():
        from zvuk import postavy as P; L = P.load(); S['postavy'] = [n for n in S['postavy'] if n in L]; m = column(); W_ = _m.setdefault('who', dict(run=None, pics=[], name='', popis='', en='', text=''))
        h = tk.Frame(m, bg=BG); h.pack(fill='x', pady=(10, 4)); text(h, t_('Postavy'), 24, True).pack(side='left'); button(h, '← ' + t_('Zpět k zadání'), lambda: page('new')).pack(side='right')
        wrap(text(m, t_('Vybraná postava zůstane stejná v celém videu. V popisu scény ji piš jejím jménem, třeba: Karel kosí trávu.'), fg=SOFT)).pack(fill='x', pady=(0, 10))
        g = tk.Frame(m, bg=BG); g.pack(fill='x')
        def pick(n):
            if n in S['postavy']: S['postavy'].remove(n)
            elif len(S['postavy']) >= P.MOST: messagebox.showinfo(APP, t_('V jednom videu můžou být nejvýš tři postavy.')); return
            else: S['postavy'].append(n)
            page('who')
        def away(n):
            if messagebox.askyesno(APP, t_('Smazat postavu %s?') % n): P.drop(n); page('who')
        for k, (n, x) in enumerate(L.items()):
            on = n in S['postavy']; c = tk.Frame(g, bg=GO if on else BG, padx=3, pady=3); c.grid(row=k // 4, column=k % 4, padx=(0, 10), pady=(0, 10)); button(c, ('✓ ' if on else '') + n, lambda n=n: pick(n), image=pic(x['file'], 168, 96), compound='top', padx=0, pady=2, bg=SEA if on else BTN).pack(); link(c, t_('Smazat'), lambda n=n: away(n), font=F(10), fg=DARK if on else '#7fcdf5').pack()
        text(m, t_('Nová postava'), 15, True).pack(anchor='w', pady=(14, 6))
        if not (C and C[1] >= 9.5): wrap(text(m, t_('Kreslení postav potřebuje grafickou kartu s 10 GB paměti nebo víc.'), fg=SOFT)).pack(fill='x'); return
        if W_['run']: bar = text(m, W_['text'], fg=GO); bar.pack(anchor='w', pady=8); R._who = bar; button(m, t_('Zrušit'), lambda: W_['run'].update(stop=True)).pack(anchor='w'); return
        if W_['pics']:
            wrap(text(m, t_('Klepni na tu, která se ti líbí: %s') % W_['name'])).pack(fill='x', pady=(0, 6)); f = tk.Frame(m, bg=BG); f.pack(fill='x')
            def take(p): P.save(W_['name'], W_['popis'], W_['en'], p); W_['name'] in S['postavy'] or len(S['postavy']) >= P.MOST or S['postavy'].append(W_['name']); W_.update(pics=[], name='', popis=''); page('who')
            for p in W_['pics']: button(f, '', lambda p=p: take(p), image=pic(p, 236, 135), padx=0, pady=0).pack(side='left', padx=(0, 8))
            f = tk.Frame(m, bg=BG); f.pack(fill='x', pady=10); button(f, t_('Nakreslit jiné'), lambda: sketch()).pack(side='left', padx=(0, 8)); button(f, t_('Zrušit'), lambda: (W_.update(pics=[]), page('who'))).pack(side='left')
        else:
            nv = tk.StringVar(value=W_['name']); f = tk.Frame(m, bg=BG); f.pack(fill='x'); text(f, t_('Jméno'), 11, fg=SOFT).pack(side='left', padx=(0, 10)); entry(f, nv).pack(side='left', fill='x', expand=True, ipady=6); text(m, t_('Jak vypadá (věk, vlasy, oblečení, zvíře nebo robot)'), 11, fg=SOFT).pack(anchor='w', pady=(10, 4)); tx = area(m, 3, 13); tx.pack(fill='x'); tx.insert('1.0', W_['popis'])
            def ready():
                W_.update(name=nv.get().strip(), popis=tx.get('1.0', 'end').strip()); sketch()
            main_button(m, t_('Nakreslit tři návrhy'), ready).pack(anchor='w', pady=12); wrap(text(m, t_('Postavu si vymysli. Skutečné lidi a známé postavy program nekreslí.'), 11, fg=SOFT)).pack(fill='x'); R._api.update(nv=nv, wx=tx)
        def sketch():
            n, d = W_['name'], W_['popis']
            if len(n) < 3 or not n[0].isupper() or ' ' in n: messagebox.showinfo(APP, t_('Napiš jméno jedním slovem s velkým písmenem, aspoň tři písmena.')); return
            if len(d) < 8: messagebox.showinfo(APP, t_('Napiš prosím, jak postava vypadá.')); return
            if P.named(d): messagebox.showinfo(APP, t_('Popiš vzhled vlastními slovy, bez jmen skutečných lidí a známých postav.')); return
            if busy(): messagebox.showinfo(APP, t_('Počkej prosím, až se dokončí video.')); return
            from zvuk import kresba; L_ = missing(kresba.NEED)
            if L_ and not messagebox.askyesno(APP, t_('Kreslení postav potřebuje jednou stáhnout asi 9 GB. Stáhnout?')): return
            T_ = dict(text='', stop=False); W_.update(run=T_, pics=[], text=t_('Připravuji…')); page('who')
            def tell(x):
                if T_['stop']: raise Cancel()
                x = t_('Kreslím návrhy: %d ze 3') % x if isinstance(x, int) else x; D_ = T_.get('dl'); W_['text'] = x + ('   %d %%  –  %s' % gb(D_) if D_ else ''); later(lambda: getattr(R, '_who', None) and R._who.winfo_exists() and R._who.config(text=W_['text']))
            def w():
                bad = None
                with LOCK:
                    try:
                        en = english(d)
                        if STOP.search(d + ' ' + n) or STOP.search(en): raise No(t_('Tohle téma program nedělá, zkus prosím jiný popis.'))
                        halt_all(); fetch_models(kresba.NEED, tell, T_); T_.pop('dl', None); o = os.path.join(P.D, 'navrhy'); __import__('shutil').rmtree(o, ignore_errors=True); os.makedirs(o); from zvuk import kontrola
                        A = [p for p in P.tries(en, o, tell) if not kontrola.bad_picture(Image.open(p).convert('RGB'))]
                        if not A: raise No(t_('Tohle téma program nedělá, zkus prosím jiný popis.'))
                        W_.update(pics=A, en=en)
                    except Cancel: pass
                    except No as x: bad = str(x)
                    except Exception as x: print('postavy', repr(x)); bad = t_('Chyba: ') + repr(x)[:300]
                    W_['run'] = None
                later(lambda: (cur['page'] == 'who' and page('who'), bad and messagebox.showinfo(APP, bad)))
            threading.Thread(target=w, daemon=True).start()
    win.p_who = p_who
