# Part of the window: the help desk and the window for reports.
from tkinter import messagebox
import os
import re
import threading
import tkinter as tk
def add(app, win):                                                                     # app = the program (vlastni.py), win = what the parts of the window share
    BECAUSE, BG, BTN, KINDS, LONG, No, OUT, REPO, SEA, SOFT, SRC = app.BECAUSE, app.BG, app.BTN, app.KINDS, app.LONG, app.No, app.OUT, app.REPO, app.SEA, app.SOFT, app.SRC
    WHITE, _m, dream, english, finished, kind, missing, names = app.WHITE, app._m, app.dream, app.english, app.finished, app.kind, app.missing, app.names
    redo, report, show_file, source, t_, web = app.redo, app.report, app.show_file, app.source, app.t_, app.web
    APP, F, NEW, R, S, area, busy, button, column, cur, entry = win.APP, win.F, win.NEW, win.R, win.S, win.area, win.busy, win.button, win.column, win.cur, win.entry
    later, main_button, page, text, tickbox, wrap = win.later, win.main_button, win.page, win.text, win.tickbox, win.wrap
    def p_help(q='', n=None):                                                      # help desk: what is wrong with a video and what to do about it (zvuk/poradna.py)
        from zvuk import poradna as Q; v = cur.get('video'); v = v if v and os.path.exists(v) else next((x[0] for x in finished(1)), None); m = column(720); text(m, t_('Poradna'), 24, True).pack(anchor='w'); nm = os.path.basename(v)[:-4] if v else ''
        f = tk.Frame(m, bg=BG); f.pack(fill='x', pady=(6, 12)); wrap(text(f, t_('Mluvíme o videu: %s') % names().get(nm, nm)[:70] if v else t_('Zatím tu není žádné hotové video.'), 12, fg=SOFT)).pack(side='left', fill='x', expand=True); v and button(f, t_('Vybrat jiné video'), lambda: page('mine'), pady=4).pack(side='right')
        e = tk.StringVar(value=q); text(m, t_('Napiš, co je špatně nebo co má být jinak'), 13).pack(anchor='w', pady=(0, 4)); f = tk.Frame(m, bg=BG); f.pack(fill='x'); w = entry(f, e); w.pack(side='left', fill='x', expand=True, ipady=8, padx=(0, 8)); box = tk.Frame(m, bg=BG)
        def show_(n, said=''):
            if not box.winfo_exists(): return
            [x.destroy() for x in box.winfo_children()]; b = sorted((os.path.join(OUT, x) for x in os.listdir(OUT) if x.endswith('.chyba')), key=os.path.getmtime)[-1:]; bad = t_(re.split(r'\b(?:Nudity|Nejde): ', open(b[0], encoding='utf-8', errors='replace').read().strip().split('\n')[-1][:300])[-1]) if b and (not v or os.path.getmtime(b[0]) > os.path.getmtime(v)) else ''
            i = source(nm) if nm else None; d = os.path.join(SRC, nm); tr = [k for k in KINDS if nm and os.path.exists(os.path.join(d, k + '.flac'))]; go_ = dict(edit=(t_('Úpravy videa'), lambda: page('edit', v)), new=(t_('Nové video'), lambda: page('new')), mine=(t_('Moje videa'), lambda: page('mine')), report=(t_('Nahlásit problém'), tell_us), file=(t_('Ukázat soubor'), lambda: show_file(v))); used = set()
            for s_, x, a in Q.answer(n, i, tr, bad, LONG, BECAUSE):
                x = ', '.join(kind(k) for k in x) if isinstance(x, list) else x; c = tk.Frame(box, bg=WHITE, padx=16, pady=11); c.pack(fill='x', pady=(0, 8)); wrap(text(c, t_(s_) % x if '%s' in s_ else t_(s_), 12)).pack(fill='x')
                if a in go_ and a not in used and (v or a not in ('edit', 'file')): used.add(a); button(c, *go_[a], pady=4).pack(anchor='w', pady=(8, 0))
            i = i or {}; t0 = (i.get('popis') or '').strip()
            if said and v and t0 and '\n' not in t0 and n in ('', 'chybi', 'rozmazane') and not Q.asks(said):   # not a question but a complaint: the description is rewritten for the user, he never has to see it
                [x.destroy() for x in box.winfo_children()] if not n else None; c = tk.Frame(box, bg=SEA, padx=16, pady=12); c.pack(fill='x', pady=(4, 8)); wrap(text(c, t_('Tohle umím opravit za tebe. Zadání přepíšu tak, aby platilo: „%s“, a udělám video znovu.') % said[:160], 12)).pack(fill='x'); z = text(c, '', 11); bt = main_button(c, t_('Opravit a udělat znovu'), lambda: fix(), font=F(13, 'bold'), padx=22, pady=8); bt.pack(anchor='w', pady=(10, 0)); z.pack(anchor='w', pady=(6, 0))
                def fix():
                    if busy(): return z.config(text=t_('Teď se počítá jiné video. Zkus to, až doběhne.'))
                    bt.config(state='disabled'); z.config(text=t_('Přepisuju zadání…'))
                    def work():
                        try: ok_, x = redo(t0, said), ''
                        except No as ex: ok_, x = False, str(ex)
                        except Exception as ex: print('prepis', repr(ex)[:200]); ok_, x = False, ''
                        later(end, ok_, x)
                    def end(ok_, x):
                        if x: bt.winfo_exists() and (bt.config(state='normal'), z.config(text=x)); return
                        S['foto'] = os.path.exists(v[:-4] + '.png')
                        if S['sceny'][0]['text'].strip() != t0 or len(S['sceny']) > 1: S['sceny'] = [dict(NEW, volby={}, text=t0)]
                        cur.update(keep=None, at=0); win.go()                          # not rewritten = another try of the same, that often helps too
                    threading.Thread(target=work, daemon=True).start()
                R._hf = fix
            R._he = box
        def ask(n=None):
            s_ = e.get().strip()
            if n or len(s_) < 3: n and show_(n); return w.focus_set()
            n = Q.subject(s_)
            if n: return show_(n, s_)
            [x.destroy() for x in box.winfo_children()]; text(box, t_('Přemýšlím…'), fg=SOFT).pack(anchor='w')
            def work():                                                            # other words: the question in English, then the small AI, when the card is free
                n = ''
                try:
                    y = english(s_); n = Q.subject(y)
                    if not n and not busy() and not missing([(mala_.REPO, mala_.FILES)]): x = re.search(r'\d+', (dream([[y, '', 'pomoc']]) or [''])[0]); n = Q.SUBJECTS[int(x[0]) - 1][0] if x and 0 < int(x[0]) <= len(Q.SUBJECTS) else ''
                except Exception as x: print('poradna', repr(x)[:200])
                later(show_, n, s_)
            from zvuk import mala as mala_; threading.Thread(target=work, daemon=True).start()
        main_button(f, t_('Zeptat se'), ask, font=F(13, 'bold'), padx=22, pady=8).pack(side='left'); w.bind('<Return>', lambda _: ask()); f = tk.Frame(m, bg=BG); f.pack(fill='x', pady=(10, 14))
        for k, (n_, s_) in enumerate((('vse', t_('Co je špatně?')), ('zvuk', t_('Proč nemá zvuk?')), ('rozumel', t_('Pochopil jsi zadání?')), ('rozmazane', t_('Proč je rozmazané?')), ('cekani', t_('Proč to trvá dlouho?')), ('nevyslo', t_('Video se nevytvořilo')))): button(f, s_, lambda n_=n_: ask(n_), pady=5).grid(row=k // 3, column=k % 3, sticky='ew', padx=(0, 8), pady=(0, 8)); f.columnconfigure(k % 3, weight=1)
        box.pack(fill='x'); R._hq = (e, ask); n and show_(n); w.focus_set()
    def tell_us(kind_='chyba'):
        from zvuk import poznatky as K
        X = tk.Toplevel(R, bg=BG, padx=22, pady=18); X.title(t_('Nahlásit')); X.transient(R); X.geometry('680x600'); kv = tk.StringVar(value=kind_); text(X, t_('Co se děje?'), 20, True).pack(anchor='w', pady=(0, 10)); q = tk.Frame(X, bg=BG); q.pack(anchor='w', pady=(0, 10)); bs = {}
        def pick(k): kv.set(k); [b.config(bg=SEA if n == k else BTN) for n, b in bs.items()]; sb.config(text=t_('Nahlásit chybu') if k == 'chyba' else t_('Odeslat'))
        foot = tk.Frame(X, bg=BG); foot.pack(side='bottom', fill='x', pady=(12, 0)); sb = main_button(foot, '', lambda: send(), font=F(13, 'bold'), padx=24, pady=9); sb.pack(side='left')
        for k, n in (('chyba', t_('Něco nefunguje')), ('napad', t_('Mám nápad')), ('neumi', t_('Model neumí'))): bs[k] = button(q, n, lambda k=k: pick(k)); bs[k].pack(side='left', padx=(0, 6))
        pick(kind_); w = area(X, 4, 13); w.pack(fill='x'); te = tk.BooleanVar(value=True); X.v = (kv, te); tickbox(X, t_('Přidat údaje o programu, kartě a poslední chybě'), te, lambda: see()).pack(anchor='w', pady=(10, 4)); v = tk.Text(X, height=8, width=10, wrap='word', font=F(9), bg=WHITE, fg=SOFT, relief='flat', bd=0, padx=10, pady=8); note = wrap(text(X, t_('Odešle se přesně tenhle text a nic jiného. Uvidí ho jen autor programu.') if K.HLASENI else t_('Hlášení se otevře na GitHubu, kde ho sám odešleš. Je veřejné. Fotku tam můžeš přetáhnout myší.'), 11, fg=SOFT), 620); note.pack(side='bottom', fill='x', pady=(8, 0)); v.pack(fill='both', expand=True)
        def both(): return report(kv.get(), w.get('1.0', 'end'), te.get())
        def see(*_): b = both()[1]; v.config(state='normal'); v.delete('1.0', 'end'); v.insert('1.0', b[len(w.get('1.0', 'end').strip()):].strip() if te.get() else ''); v.config(state='disabled')
        def send():
            a, b = both()
            if len(w.get('1.0', 'end').strip()) < 5 and not (te.get() and kv.get() == 'chyba' and _m.get('bad')): messagebox.showinfo(APP, t_('Napiš prosím do horního políčka pár slov, co se děje.'), parent=X); w.focus_set(); return   # after an error the report says enough by itself
            if K.HLASENI:                                                          # one click, no account needed; GitHub in the browser only when the mailbox does not answer
                sb.config(state='disabled', text=t_('Odesílám…'))
                def work(): ok = K.tell(a, b); later(lambda: X.winfo_exists() and (thanks() if ok else (sb.config(state='normal'), pick(kv.get()), github(a, b))))
                threading.Thread(target=work, daemon=True).start(); return
            github(a, b)
        def thanks(): sb.config(text='✓ ' + t_('Odesláno, děkujeme')); X.after(1500, lambda: X.winfo_exists() and X.destroy())
        def github(a, b):
            import urllib.parse; u = 'https://github.com/%s/issues/new?' % REPO; n = 4500
            while n > 300 and len(urllib.parse.urlencode(dict(title=a, body=b[:n]))) > 7000: n -= 200   # GitHub refuses longer addresses, a letter with an accent takes six characters
            R.clipboard_clear(); R.clipboard_append(a + '\n\n' + b)
            if web(u + urllib.parse.urlencode(dict(title=a, body=b[:n]))): X.destroy()
            else: messagebox.showinfo(APP, t_('Prohlížeč se neotevřel. Text hlášení je zkopírovaný, vlož ho prosím sem:') + '\n\n' + u[:-1], parent=X)
        def copy(): R.clipboard_clear(); R.clipboard_append('\n\n'.join(both())); cb.config(text='✓ ' + t_('Zkopírováno'))
        cb = button(foot, t_('Zkopírovat text'), copy, pady=10); cb.pack(side='left', padx=10); X.bind('<Escape>', lambda e: X.destroy()); see(); w.focus_set(); R._tu = dict(win=X, w=w, both=both, see=see, send=send)
    win.p_help, win.tell_us = p_help, tell_us
