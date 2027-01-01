# Part of the window: the pages shown while a video is made, when it is finished and when it failed.
from tkinter import messagebox
import os
import re
import threading
import time
import tkinter as tk
def add(app, win):                                                                     # app = the program (vlastni.py), win = what the parts of the window share
    BECAUSE, BG, BTN, GO, OUT, SEA, SOFT, SRC, THUMBS, WHITE, _m = app.BECAUSE, app.BG, app.BTN, app.GO, app.OUT, app.SEA, app.SOFT, app.SRC, app.THUMBS, app.WHITE, app._m
    cancel, done_jobs, names, pending, reveal, show_file, size_of = app.cancel, app.done_jobs, app.names, app.pending, app.reveal, app.show_file, app.size_of
    source, t_, thumb = app.source, app.t_, app.thumb
    APP, C, F, R, S, busy, button, column, cur, gauge, later = win.APP, win.C, win.F, win.R, win.S, win.busy, win.button, win.column, win.cur, win.gauge, win.later
    link, main_button, page, pic, text, wrap = win.link, win.main_button, win.page, win.pic, win.text, win.wrap
    def p_work():
        m = column(720); f = tk.Frame(m, bg=WHITE, width=720, height=380); f.pack(); f.pack_propagate(False); big = tk.Label(f, bg=WHITE, fg=SOFT, font=F(13), text=t_('Obrázek se ukáže, až bude hotový.') if S['foto'] else t_('První náhled se ukáže za chvíli.')); big.pack(expand=True)
        q = tk.Frame(m, bg=BG); q.pack(fill='x', pady=(12, 0)); st = []
        for n in range(5): q.columnconfigure(n, weight=1, uniform='k'); l = tk.Label(q, font=F(11), bg=BG, fg=SOFT, anchor='w'); l.grid(row=0, column=n, sticky='ew'); st.append(l)
        h = tk.Frame(m, bg=BG); h.pack(fill='x', pady=(10, 6)); pc = text(h, '', 26, True, fg=GO); pc.pack(side='left'); a = text(h, '', 15); a.pack(side='left', padx=12); b = text(h, '', 18, True); b.pack(side='right'); bar = gauge(m, 20); bar.pack(fill='x'); f = tk.Frame(m, bg=BG); f.pack(fill='x', pady=(10, 0)); c = button(f, t_('Zrušit'), stop_it); c.pack(side='right'); d = text(f, '', 12, fg=SOFT, wraplength=560); d.pack(side='left', fill='x', expand=True); u = text(m, '', 11, fg=SOFT); u.pack(anchor='w', pady=(10, 0)); R._work = dict(u=u, big=big, a=a, b=b, bar=bar, d=d, c=c, st=st, pc=pc, t=0, k=0)
    def stop_it():
        P_ = _m.get('prep')
        if P_: P_['stop'] = True; _m['prep'] = None; page('new'); return
        if not messagebox.askyesno(APP, t_('Zrušit video? Co se už spočítalo, se zahodí.')): return
        I_ = _m.get('mine') or pending(); _m['mine'] = []; _m['prep'] = dict(text='', od=time.time(), stop=False, rusim=True)
        def w():
            try: cancel(I_)
            except Exception as x: print(repr(x))
            _m['prep'] = None; later(page, 'new')
        threading.Thread(target=w, daemon=True).start()
    def p_fail(why):
        why = t_(why); m = column(); text(m, t_('Tentokrát to nevyšlo'), 24, True).pack(anchor='w', pady=(60, 12)); wrap(text(m, why, 13)).pack(fill='x', pady=(0, 24)); _m['bad'] = why; f = tk.Frame(m, bg=BG); f.pack(anchor='w'); main_button(f, t_('Zpátky k zadání'), lambda: page('new')).pack(side='left'); button(f, t_('Nahlásit problém'), win.tell_us, pady=14).pack(side='left', padx=10)
    # --- 3. done
    def p_done(p):
        cur['video'] = v = p; n = os.path.basename(p)[:-4]; ph = p[:-4] + '.png'; ph = ph if os.path.exists(ph) else ''; p = ph or p; m = column(720); h = tk.Frame(m, bg=BG); h.pack(fill='x', pady=(0, 12)); text(h, t_('Neprošlo kontrolou') if (source(n) or {}).get('chybi') else t_('Hotovo') if n in (_m.get('last') or []) else t_('Video'), 24, True).pack(side='left'); t = names().get(n, n); text(h, t if len(t) < 52 else t[:50] + '…', fg=SOFT).pack(side='right')
        try: button(m, '', lambda: reveal(p), image=pic(thumb(v), 720, 412, not ph), padx=0, pady=0, bg=WHITE).pack()
        except Exception as x: print(repr(x)); button(m, t_('Přehrát'), lambda: reveal(p)).pack()
        L_ = [x for x in (_m.get('last') or []) if os.path.exists(os.path.join(OUT, x + '.mp4'))]
        if n in L_ and len(L_) > 1:                                                # more attempts: pick the better one
            f = tk.Frame(m, bg=BG); f.pack(fill='x', pady=(10, 0)); text(f, t_('Pokusy:'), fg=SOFT).pack(side='left', padx=(0, 8)); [button(f, str(k + 1), lambda x=x: page('done', os.path.join(OUT, x + '.mp4')), bg=SEA if x == n else BTN, pady=4).pack(side='left', padx=(0, 6)) for k, x in enumerate(L_)]
            choice(m, L_, n)
        ch = (source(n) or {}).get('chybi') or []; P_ = (source(n) or {}).get('why') or {}
        if ch: wrap(text(m, t_('Kontrola: v obraze jsem nenašel %s') % '; '.join('%s (%s)' % (', '.join(re.sub('^size ', t_('mění velikost:') + ' ', re.sub('^whole ', t_('celé:') + ' ', re.sub('^movement: ', t_('pohyb:') + ' ', x))) for x in w), t_('od %.0f s') % s) for s, w in ch[:4]) + '. ' + ' '.join(t_(BECAUSE[c]) % ', '.join(x for x, y in P_.items() if y == c) for c in BECAUSE if c in P_.values()) + ' ' + t_('Zkus to popsat jinak, nebo to doplň přes Úpravy videa.'), 11, fg=SOFT)).pack(fill='x', pady=(10, 0))
        f = tk.Frame(m, bg=BG); f.pack(fill='x', pady=(14, 0))
        def again():
            if busy(): page('work')
            else: win.go()
        def remove():
            if messagebox.askyesno(APP, t_('Smazat tenhle obrázek z počítače?') if ph else t_('Smazat tohle video z počítače?')):
                import shutil; 
                try: os.remove(v); ph and os.remove(ph)
                except OSError: messagebox.showinfo(APP, t_('Video je právě otevřené v jiném programu. Zavři ho a zkus to znovu.')); return
                shutil.rmtree(os.path.join(SRC, n), ignore_errors=True); done_jobs(n)
                for x in (os.path.join(THUMBS, n + '.jpg'),): os.path.exists(x) and os.remove(x)
                page('mine')
        def move(): S.update(foto=False); S['sceny'][0].update(text='', img=ph, end=None); cur.update(keep=None, at=0, tab='sceny'); page('new')   # the picture becomes the beginning of a new video
        B_ = [main_button(f, t_('Otevřít') if ph else t_('Přehrát'), lambda: reveal(p), font=F(13, 'bold'), padx=26, pady=9)] + ([button(f, t_('Zkusit znovu'), again, pady=10)] if n in L_ else []) + [button(f, t_('Upravit obrázek'), lambda: page('edit', v), pady=10)] * bool(ph) + [button(f, t_('Rozhýbat'), move, pady=10) if ph else button(f, t_('Úpravy videa'), lambda: page('edit', p), pady=10), button(f, t_('Ukázat soubor'), lambda: show_file(p), pady=10)]; [x.pack(side='left', padx=(0, 8)) for x in B_]; link(f, t_('Smazat'), remove).pack(side='right'); link(f, t_('Nahlásit'), win.tell_us).pack(side='right', padx=8)
        link(m, t_('Něco není, jak jsi chtěl? Zeptej se v poradně'), lambda: page('help', '', 'vse')).pack(anchor='w', pady=(6, 0))
        if n in L_ and _m.get('en'): text(m, t_('Model dostal: ') + _m['en'][:600], 10, fg=SOFT, wraplength=700).pack(anchor='w', pady=(12, 0))
    def choice(m, L_, n):                                                          # which of the pair is better; only when the user helps with tuning
        from zvuk import poznatky as K; I_ = {x: (source(x) or {}).get('tahla') for x in L_}; me = I_.get(n); two = [x for x in L_ if me and I_[x] and I_[x][0] == me[0]]
        if len(two) != 2: return
        won = K.voted(size_of(C), me[0]); f = tk.Frame(m, bg=WHITE, padx=14, pady=10); f.pack(fill='x', pady=(10, 0)); text(f, t_('Který z pokusů %d a %d je lepší?') % tuple(L_.index(x) + 1 for x in two)).pack(side='left')
        def pick(x): K.vote(size_of(C), me[0], I_[x][1]); page('done', os.path.join(OUT, n + '.mp4'))
        for x in two[::-1]: button(f, ('✓ ' if won == I_[x][1] else '') + t_('Pokus %d') % (L_.index(x) + 1), lambda x=x: pick(x), bg=SEA if won == I_[x][1] else BTN, pady=4).pack(side='right', padx=(6, 0))
    win.p_work, win.stop_it, win.p_fail, win.p_done = p_work, stop_it, p_fail, p_done
