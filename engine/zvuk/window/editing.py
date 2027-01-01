# Part of the window: the page "Edit video".
from PIL import ImageTk
from tkinter import filedialog
from tkinter import messagebox
from tkinter import ttk
import os
import re
import threading
import time
import tkinter as tk
def add(app, win):                                                                     # app = the program (vlastni.py), win = what the parts of the window share
    AUTO, BG, DARK, EN, EYES, GO, GO2, INK, LINE, No, OUT, SEA = app.AUTO, app.BG, app.DARK, app.EN, app.EYES, app.GO, app.GO2, app.INK, app.LINE, app.No, app.OUT, app.SEA
    SOFT, STOP, VOICES, WHITE, _m, back, change_video = app.SOFT, app.STOP, app.VOICES, app.WHITE, app._m, app.back, app.change_video
    fetch_models, frame, gb, kind, learn, learnt, names, needed = app.fetch_models, app.frame, app.gb, app.kind, app.learn, app.learnt, app.names, app.needed
    opened, repair, reveal, setting, start, t_, thumb, who = app.opened, app.repair, app.reveal, app.setting, app.start, app.t_, app.thumb, app.who
    APP, C, F, LOCK, R, area, busy, button, column, combo, later = win.APP, win.C, win.F, win.LOCK, win.R, win.area, win.busy, win.button, win.column, win.combo, win.later
    main_button, page, pic, strip, text, unstrip, wrap = win.main_button, win.page, win.pic, win.strip, win.text, win.unstrip, win.wrap
    todo = []
    def ask_next():                                                                # should a repeated change become a habit?
        unstrip('ask')
        if not todo: return
        t, k, v = todo[0]; f = lambda y: (learn(t, k, v, y), todo.pop(0), ask_next()); strip('ask', (t_('%s děláš vždycky jinak hlasitě. Nastavit příště na %d %%?') % (kind(k), v)) if t == 'hlasitost' else t_('%s: má příště mluvit hlasem %s?') % (who(k), t_(v)), (t_('Ano, zapamatovat'), lambda: f(True)), (t_('Ne'), lambda: f(False)))
    # --- editing of a finished video
    def other():
        p = filedialog.askopenfilename(initialdir=setting().get('videa') or OUT, parent=R, filetypes=[(t_('Videa'), '*.mp4 *.mov *.mkv *.webm *.avi *.m4v'), ('*', '*')])
        if p: setting(videa=os.path.dirname(p)); editor(p)
    def editor(p):
        if busy(): messagebox.showinfo(APP, t_('Počkej prosím, až se dodělá video, které se právě tvoří.')); return
        R.config(cursor='watch'); R.update_idletasks()                             # a video without notes is searched for the mark, a few seconds
        try: O = opened(p); im = frame(p, O['sec'] / 2, (230, 150))
        except No as x: messagebox.showinfo(APP, str(x)); return
        except Exception as x: messagebox.showinfo(APP, t_('Tohle video neumím otevřít.')); print(repr(x)); return
        finally: R.config(cursor='')
        i, tr = O['info'], O['tr']; E = tk.Toplevel(R, bg=BG); E.title(t_('Upravit video')); E.transient(R); E.geometry('760x%d' % min(740, R.winfo_screenheight() - 90)); E.minsize(620, 420)
        foot = tk.Frame(E, bg=BG, padx=20, pady=12); foot.pack(side='bottom', fill='x'); c = tk.Canvas(E, bg=BG, highlightthickness=0, bd=0); s_ = ttk.Scrollbar(E, command=c.yview); c.config(yscrollcommand=s_.set, yscrollincrement=30); s_.pack(side='right', fill='y'); c.pack(fill='both', expand=True)
        M = tk.Frame(c, bg=BG, padx=20, pady=16); mw = c.create_window(0, 0, window=M, anchor='nw'); c.bind('<Configure>', lambda e: c.itemconfig(mw, width=e.width)); M.bind('<Configure>', lambda e: c.config(scrollregion=(0, 0, 1, M.winfo_reqheight())))
        M._cv, M._bar, E._f = c, s_, M; h = tk.Frame(M, bg=BG); h.pack(fill='x'); E._i = ImageTk.PhotoImage(im); tk.Label(h, image=E._i, bg=BG, bd=0).pack(side='left', padx=(0, 16)); h2 = tk.Frame(h, bg=BG); h2.pack(side='left', fill='both', expand=True)
        wrap(text(h2, names().get(os.path.basename(p)[:-4]) or os.path.basename(p), 13, True)).pack(fill='x'); wrap(text(h2, t_('Naše video. Z tvých úprav se můžu něco naučit.') if O['ours'] and not i['cizi'] else t_('Tohle video nevzniklo tady nebo k němu nemám podklady. Upravit jde, učit se z něj nebudu.'), 10, fg=SOFT)).pack(fill='x', pady=4)
        q = tk.Frame(h2, bg=BG); q.pack(anchor='w', pady=(4, 0)); a, b_ = tk.StringVar(value='0'), tk.StringVar(value='%.1f' % O['sec']); 
        for n, v in ((t_('Od (s)'), a), (t_('Do (s)'), b_)): text(q, n, 10).pack(side='left', padx=(0, 6)); ttk.Spinbox(q, from_=0, to=round(O['sec'], 1), increment=.5, textvariable=v, width=6, font=F()).pack(side='left', padx=(0, 14))
        vols = {}
        def box(t, k):
            f = tk.Frame(M, bg=WHITE, padx=14, pady=10); f.pack(fill='x', pady=(12, 0)); g = tk.Frame(f, bg=WHITE); g.pack(fill='x'); text(g, t, 11, True).pack(side='left'); vols[k] = tk.IntVar(value=i['vol'].get(k, 100))
            l = text(g, '%d %%' % vols[k].get(), 10, width=6); l.pack(side='right', padx=(8, 0)); ttk.Scale(g, from_=0, to=200, orient='horizontal', length=190, value=vols[k].get(), command=lambda x: (vols[k].set(round(float(x) / 5) * 5), l.config(text='%d %%' % vols[k].get()))).pack(side='right'); text(g, t_('Hlasitost'), 10, fg=SOFT).pack(side='right', padx=8); return f
        def line(f, v): x = tk.Entry(f, font=F(), bg=WHITE, fg=INK, insertbackground=INK, relief='flat', highlightthickness=1, highlightbackground=LINE, highlightcolor=GO); x.insert(0, v); x.pack(fill='x', pady=(6, 0), ipady=5); return x
        if 'puvodni' in tr: box(t_('Původní zvuk'), 'puvodni')
        f = box(t_('Řeč'), 'hlas'); sp2 = area(f, 2); sp2.insert('1.0', i['rec']); sp2.pack(fill='x', pady=(6, 0)); vr = tk.Frame(f, bg=WHITE); vr.pack(fill='x'); vs = {}; LV_ = [t_(AUTO)] + [t_(v) for v in (VOICES if app.UI == 'cs' else EN)]; made = [None]
        def people(*_):                                                            # one voice for every speaker found in the text
            N_ = list(dict.fromkeys(m[1].split(' (')[0].strip().lower() if m else '' for m in (re.match(r'([^:.!?]{2,24}):\s*(.+)', x.strip()) for x in sp2.get('1.0', 'end').split('\n') if x.strip())))[:6]
            if N_ == made[0]: return
            made[0] = N_; [x.destroy() for x in vr.winfo_children()]
            for n in N_: vs.setdefault(n, tk.StringVar(value=t_(i['hlasy'].get(n) or learnt()['hlasy'].get(n) or AUTO))); r = tk.Frame(vr, bg=WHITE); r.pack(fill='x', pady=(6, 0)); text(r, who(n) if n else t_('Hlas'), width=16).pack(side='left'); combo(r, vs[n], LV_, 26).pack(side='left')
        sp2.bind('<KeyRelease>', people); people()
        f = box(t_('Hudba'), 'hudba'); m2 = line(f, i['hudba'] or (t_('podle děje') if 'hudba' in tr else '')); i['hudba'] = m2.get(); again = tk.BooleanVar()
        if 'hudba' in tr: tk.Checkbutton(f, text=t_('Složit jinou melodii'), variable=again, font=F(10), bg=WHITE, fg=INK, activebackground=WHITE, activeforeground=INK, selectcolor=WHITE, highlightthickness=2, highlightbackground=WHITE, highlightcolor=GO, bd=0).pack(anchor='w', pady=(6, 0))
        f = box(t_('Zvuky'), 'ruchy'); z2 = line(f, i['zvuky']); wrap(text(f, t_('Prázdné políčko = bez zvuku. Obraz se nepočítá znovu, takže je úprava rychlá.'), 10, fg=SOFT)).pack(fill='x', pady=(6, 0))
        ei = tk.StringVar(); es = lambda s: later(ei.set, s)
        def save():
            try: od, do = [float(x.get().replace(',', '.')) for x in (a, b_)]
            except ValueError: ei.set(t_('Začátek a konec musí být čísla.')); return
            sb2.config(state='disabled'); do = O['sec'] if abs(do - O['sec']) < .06 else do; A = (sp2.get('1.0', 'end').strip(), {n: back(v.get(), VOICES) for n, v in vs.items() if n in (made[0] or []) and back(v.get(), VOICES) != AUTO}, m2.get().strip(), z2.get().strip(), {k: v.get() for k, v in vols.items()}, again.get())
            def done(n, Q_): E.destroy(); todo.extend(x for x in Q_ if x not in todo); ask_next(); page('work')
            def w():
                T_ = dict(text='', stop=False)
                def tell(x): T_['text'] = x; D = T_.get('dl'); es(x + ('\n%d %%  –  ' % gb(D)[0] + gb(D)[1] if D else ''))
                try:
                    q_ = i['hudba'] != A[2] and A[2] or A[5], i['zvuky'] != A[3] and A[3]; fetch_models(needed(None, *q_)[4:], tell, T_); n, Q_ = change_video(O, od, do, *A, es); t = names().get(os.path.basename(p)[:-4], os.path.basename(p)[:-4]); E_ = ' (' + t_('upraveno') + ')'; names(**{n: t if t.endswith(E_) else t + E_}); _m['mine'] = [n]; _m['odhad'] = 2; start(); later(done, n, Q_)
                except No as x: es(str(x)); later(lambda: sb2.config(state='normal'))
                except Exception as x: es(t_('Chyba: ') + repr(x)[:200]); later(lambda: sb2.config(state='normal'))
            threading.Thread(target=w, daemon=True).start()
        sb2 = button(foot, t_('Uložit jako nové video'), save, font=F(12, 'bold'), fg=DARK, bg=GO, activebackground=GO2, activeforeground=DARK, disabledforeground=SEA, padx=22, pady=8); sb2.pack(side='left'); button(foot, t_('Přehrát'), lambda: reveal(p)).pack(side='left', padx=10); O['ours'] and not i['cizi'] and button(foot, t_('Opravit místo'), lambda: place(p, O, E)).pack(side='left'); wrap(tk.Label(foot, textvariable=ei, font=F(10), bg=BG, fg=INK, anchor='w', justify='left')).pack(side='left', fill='x', expand=True)
        E.bind('<Escape>', lambda e: E.destroy()); R._ed = dict(place=lambda: place(p, O, E), win=E, save=save, sp=sp2, vs=vs, mus=m2, snd=z2, vols=vols, a=a, b=b_, again=again, people=people, msg=ei)
    def place(p, O, E):
        X = tk.Toplevel(R, bg=BG, padx=20, pady=16); X.title(t_('Opravit místo')); X.transient(R); sh = R.winfo_screenheight(); im = frame(p, 0, (860, min(480, sh - 540))); CW, CH = im.size; S_ = dict(box=None, at=0., job=None, pic=None)
        wrap(text(X, t_('Najdi vteřinu, kde je místo v pořádku nebo aspoň dobře vidět, a myší ho označ.'), 11)).pack(fill='x', pady=(0, 8)); CB = tk.Frame(X, bg=BG, padx=2, pady=2); C_ = tk.Canvas(CB, width=CW, height=CH, bg=WHITE, highlightthickness=0, cursor='crosshair', takefocus=True); CB.pack(anchor='w'); C_.pack(); wrap(text(X, t_('Bez myši: Tab na obrázek, šipky místo posouvají, Shift + šipky mění velikost.'), 10, fg=SOFT)).pack(fill='x')
        def draw(i): S_['pic'] = ImageTk.PhotoImage(i); C_.delete('pic'); C_.create_image(0, 0, image=S_['pic'], anchor='nw', tags='pic'); C_.tag_lower('pic')
        draw(im); tl = tk.StringVar(value='0.0 s')
        def seek():
            S_['job'] = None
            try: draw(frame(p, min(S_['at'], O['sec'] - .1), (860, min(480, sh - 540))))
            except Exception as x: print(repr(x))
        def slide(v): S_['at'] = float(v); tl.set('%.1f s' % S_['at']); S_['job'] and X.after_cancel(S_['job']); S_['job'] = X.after(180, seek)
        q = tk.Frame(X, bg=BG); q.pack(fill='x', pady=6); ttk.Scale(q, from_=0, to=O['sec'], orient='horizontal', length=CW - 70, command=slide).pack(side='left'); tk.Label(q, textvariable=tl, font=F(10), bg=BG, fg=INK, width=7).pack(side='left')
        def down(e): S_['a'] = (e.x, e.y); C_.delete('box')
        def move(e):
            a, b = S_['a'], (min(CW, max(0, e.x)), min(CH, max(0, e.y))); x, y, x2, y2 = min(a[0], b[0]), min(a[1], b[1]), max(a[0], b[0]), max(a[1], b[1]); S_['box'] = (x / CW, y / CH, (x2 - x) / CW, (y2 - y) / CH); C_.delete('box'); C_.create_rectangle(x, y, x2, y2, outline=WHITE, width=4, tags='box'); C_.create_rectangle(x, y, x2, y2, outline=GO, width=2, tags='box')
        def key(dx, dy, size):
            x, y, w, h = S_['box'] or (.35, .35, .3, .3)
            if S_['box']: x, y, w, h = (x, y, min(1 - x, max(.04, w + dx)), min(1 - y, max(.04, h + dy))) if size else (min(1 - w, max(0, x + dx)), min(1 - h, max(0, y + dy)), w, h)
            P = lambda a, b: type('E', (), dict(x=round(a * CW), y=round(b * CH))); down(P(x, y)); move(P(x + w, y + h)); return 'break'
        [C_.bind('<%s%s>' % (m, k), lambda e, a=dx, b=dy, z=bool(m): key(a, b, z)) for m in ('', 'Shift-') for k, dx, dy in (('Left', -.02, 0), ('Right', .02, 0), ('Up', 0, -.02), ('Down', 0, .02))]
        C_.bind('<FocusIn>', lambda e: CB.config(bg=GO)); C_.bind('<FocusOut>', lambda e: CB.config(bg=BG)); C_.bind('<Button-1>', lambda e: (C_.focus_set(), down(e))); C_.bind('<B1-Motion>', move); text(X, t_('Co na tom místě má být'), 11, True).pack(anchor='w'); w_ = area(X, 2); w_.pack(fill='x', pady=(4, 8))
        md = tk.StringVar(value='zostrit'); ho = tk.BooleanVar(value=True); rk = dict(font=F(), bg=BG, fg=INK, activebackground=BG, activeforeground=INK, selectcolor=WHITE, highlightthickness=2, highlightbackground=BG, highlightcolor=GO, bd=0, anchor='w')
        for v, n in (('zostrit', t_('Zostřit detaily (tvar a pohyb zůstanou)')), ('znovu', t_('Vymyslet znovu podle tohoto snímku a popisu (nejvýš 5,9 s)')), ('zmenit', t_('Přidat nebo změnit, co popíšu (okolí zůstane beze změny)'))): tk.Radiobutton(X, text=n, value=v, variable=md, **rk).pack(anchor='w')
        tk.Checkbutton(X, text=t_('Vrátit se na konci k tomuto snímku (drží tvar, vhodné pro klidné věci)'), variable=ho, **rk).pack(anchor='w', padx=(22, 0)); wrap(text(X, t_('Popiš všechny lidi v označeném místě, popis platí pro každého z nich. U skupiny lidí zvol Zostřit, vymyšlení znovu je deformuje.'), 10, fg=SOFT), 640).pack(anchor='w', pady=(4, 0))
        q = tk.Frame(X, bg=BG); q.pack(fill='x', pady=(8, 0)); a, b_, tn = tk.StringVar(value='0'), tk.StringVar(value='%.1f' % O['sec']), tk.StringVar(value='2')
        for n, v, m in ((t_('Od (s)'), a, O['sec']), (t_('Do (s)'), b_, O['sec']), (t_('Počet pokusů'), tn, 4)): text(q, n, 10).pack(side='left', padx=(0, 6)); ttk.Spinbox(q, from_=0 if m != 4 else 1, to=round(m, 1), increment=.5 if m != 4 else 1, textvariable=v, width=5, font=F()).pack(side='left', padx=(0, 14))
        ei = tk.StringVar(); q = tk.Frame(X, bg=BG); q.pack(fill='x', pady=(12, 0))
        def run():
            try: od, do = [float(x.get().replace(',', '.')) for x in (a, b_)]; nt_ = min(4, max(1, int(tn.get())))
            except ValueError: ei.set(t_('Začátek a konec musí být čísla.')); return
            if not S_['box']: ei.set(t_('Označ prosím větší místo.')); return
            sb3.config(state='disabled'); T_ = dict(text='', stop=False); A = (S_['box'], od, do, S_['at'], w_.get('1.0', 'end').strip(), md.get() if md.get() == 'zmenit' else md.get() == 'znovu', ho.get(), nt_)
            def tell(x): T_['text'] = x; D = T_.get('dl'); later(ei.set, x + ('\n%d %%  –  ' % gb(D)[0] + gb(D)[1] if D else ''))
            def done(): X.destroy(); E.destroy(); page('work')
            def w():
                with LOCK:
                    try: fetch_models(needed(C), tell, T_); n = repair(O, *A, tell); t = names().get(os.path.basename(p)[:-4], os.path.basename(p)[:-4]); names(**{y: '%s (%s %d)' % (t, t_('oprava'), z + 1) for z, y in enumerate(n)}); _m['mine'] = n; _m['odhad'] = 3 * len(n); start(); later(done)
                    except No as x: tell(str(x)); later(lambda: sb3.config(state='normal'))
                    except Exception as x: tell(t_('Chyba: ') + repr(x)[:200]); later(lambda: sb3.config(state='normal'))
            threading.Thread(target=w, daemon=True).start()
        sb3 = button(q, t_('Opravit'), run, font=F(12, 'bold'), fg=DARK, bg=GO, activebackground=GO2, activeforeground=DARK, disabledforeground=SEA, padx=22, pady=8); sb3.pack(side='left'); wrap(tk.Label(q, textvariable=ei, font=F(10), bg=BG, fg=INK, anchor='w', justify='left')).pack(side='left', fill='x', expand=True, padx=12)
        X.bind('<Escape>', lambda e: X.destroy()); X.lift(); X.focus_set(); R._pl = dict(win=X, cv=C_, key=key, S=S_, what=w_, run=run, down=down, move=move, md=md, msg=ei, a=a, b=b_, tn=tn, slide=slide)
    def p_edit(p=None):                                                            # changes by a text (engine/zvuk/upravy.py); speech, music, sounds and repairs are in the detailed window
        from zvuk import upravy
        m = column(720); still = bool(p) and os.path.exists(p[:-4] + '.png'); text(m, t_('Upravit obrázek') if still else t_('Úpravy videa'), 24, True).pack(anchor='w', pady=(0, 12))
        def choose():
            x = filedialog.askopenfilename(initialdir=setting().get('videa') or OUT, parent=R, filetypes=[(t_('Videa'), '*.mp4 *.mov *.mkv *.webm *.avi *.m4v'), ('*', '*')])
            if x: setting(videa=os.path.dirname(x)); page('edit', x)
        if not p: wrap(text(m, t_('Vyber video, které chceš změnit. Originál zůstane beze změny.'), 13, fg=SOFT)).pack(fill='x', pady=(0, 16)); main_button(m, t_('Vybrat video'), choose).pack(anchor='w'); return
        h = tk.Frame(m, bg=BG); h.pack(fill='x', pady=(0, 14)); n = os.path.basename(p)[:-4]
        try: button(h, '', lambda: reveal(p), image=pic(thumb(p), 260, 150, True), padx=0, pady=0, bg=WHITE).pack(side='left', padx=(0, 16))
        except Exception as x: print(repr(x))
        g = tk.Frame(h, bg=BG); g.pack(side='left', fill='both', expand=True); wrap(text(g, names().get(n, os.path.basename(p)), 13, True)).pack(fill='x', pady=(0, 10)); button(g, t_('Vybrat jiné video'), choose).pack(anchor='w', pady=(0, 8)); button(g, t_('Řeč, hudba, zvuky, oprava místa'), lambda: editor(p)).pack(anchor='w')
        text(m, t_('Co se má změnit?'), 13, True).pack(anchor='w', pady=(0, 6)); w = area(m, 3, 13); w.pack(fill='x'); wrap(text(m, ('' if still else t_('Třeba: ořízni na prvních 5 sekund, zrychli 2×, vypni zvuk, přidej titulek "Ahoj"') + '\n') + t_('Nebo změna obrazu: přidej mraky na oblohu, změň trávník na sníh, odstraň stůl.'), 11, fg=SOFT)).pack(fill='x', pady=(6, 14))
        msg = tk.StringVar(); b = main_button(m, t_('Upravit'), lambda: run()); b.pack(anchor='w'); l = wrap(tk.Label(m, textvariable=msg, font=F(12), bg=BG, fg=INK, anchor='w', justify='left')); l.pack(fill='x', pady=(12, 0))
        def redraw(what):                                                          # a change of the picture itself, computed by the video model
            b.config(state='disabled'); T_ = dict(text='', stop=False)
            def tell(x): D = T_.get('dl'); later(lambda: l.winfo_exists() and msg.set(x + ('\n%d %%  –  ' % gb(D)[0] + gb(D)[1] if D else '')))
            def work():
                with LOCK:
                    try:
                        O = opened(p)
                        if not O['ours'] or O['info']['cizi']: raise No(t_('Měnit obraz jde jen u videí vytvořených v OpenOars.'))
                        if O['sec'] > 20: raise No(t_('Změnit obraz jde u videa dlouhého nejvýš 20 s. Nejdřív ho prosím zkrať.'))
                        fetch_models(EYES + needed(C), tell, T_); z = place(O, what, tell); N_ = repair(O, (0, 0, 1, 1), 0, O['sec'], 0, what, 'zmenit', False, 1, tell, z); names(**{y: '%s (%s)' % (names().get(n, n), what[:40]) for y in N_}); _m['mine'] = N_; _m['odhad'] = 4 * max(1, O['sec'] / 6); start(); later(lambda: page('work')); return
                    except No as x: bad = str(x)
                    except Exception as x: bad = t_('Chyba: ') + repr(x)[:200]
                    later(lambda: l.winfo_exists() and (msg.set(bad), b.config(state='normal')))
            threading.Thread(target=work, daemon=True).start()
        def run():
            ops, rest = upravy.parse(w.get('1.0', 'end'))
            if rest and ops: msg.set(t_('Změnu obrazu napiš prosím samostatně, bez střihu, titulku a zvuku: %s') % ', '.join(rest)[:150]); return
            if rest: return redraw(w.get('1.0', 'end').strip())
            if not ops: w.focus_set(); return
            if any(o[0] == 'title' and STOP.search(o[1]) for o in ops): msg.set(t_('Tohle téma program nedělá, zkus prosím jiný text.')); return
            b.config(state='disabled'); msg.set(t_('Upravuji…')); new = 'uprava_' + time.strftime('%m%d_%H%M%S'); dst = os.path.join(OUT, new + '.mp4')
            def fin(bad):
                if not bad:
                    t = names().get(n, n); E_ = ' (' + t_('upraveno') + ')'; names(**{new: t if t.endswith(E_) else t + E_})
                    if l.winfo_exists(): page('done', dst)
                    else: strip('done', t_('Video je hotové.'), (t_('Ukázat'), lambda: page('done', dst)))
                elif l.winfo_exists(): msg.set(bad); b.config(state='normal')
            def work():
                try: upravy.edit(p, dst, ops, new); bad = ''
                except ValueError as x: bad = t_('Z videa by skoro nic nezbylo. Oprav prosím začátek a konec.') if str(x) == 'kratke' else t_('Na titulek jsem v počítači nenašel písmo.') if str(x) == 'pismo' else t_('Chyba: ') + repr(x)[:200]
                except Exception as x: bad = t_('Chyba: ') + repr(x)[:200]
                later(fin, bad)
            threading.Thread(target=work, daemon=True).start()
        w.focus_set(); R._te = dict(w=w, run=run, msg=msg)
    win.todo, win.ask_next, win.other, win.editor, win.p_edit = todo, ask_next, other, editor, p_edit
