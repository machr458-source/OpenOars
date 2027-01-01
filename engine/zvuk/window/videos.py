# Part of the window: the page "My videos" and joining of videos.
from tkinter import filedialog
from tkinter import messagebox
import os
import threading
import time
import tkinter as tk
def add(app, win):                                                                     # app = the program (vlastni.py), win = what the parts of the window share
    BG, No, OUT, SEA, SOFT, WHITE, _m, finished, names, probe = app.BG, app.No, app.OUT, app.SEA, app.SOFT, app.WHITE, app._m, app.finished, app.names, app.probe
    reveal, setting, t_, thumb = app.reveal, app.setting, app.t_, app.thumb
    APP, F, R, button, column, cur, later, main_button, page, pic = win.APP, win.F, win.R, win.button, win.column, win.cur, win.later, win.main_button, win.page, win.pic
    text, tickbox, wrap = win.text, win.tickbox, win.wrap
    def p_mine():
        m = column(900); h = tk.Frame(m, bg=BG); h.pack(fill='x', pady=(0, 14)); text(h, t_('Moje videa'), 24, True).pack(side='left'); button(h, t_('Otevřít složku'), lambda: reveal(OUT)).pack(side='right'); button(h, t_('Upravit jiné video'), win.other).pack(side='right', padx=8); button(h, t_('Spojit do klipu'), lambda: page('join')).pack(side='right'); V = finished(60); g = tk.Frame(m, bg=BG); g.pack(fill='x'); lab = {}
        if not V: wrap(text(g, t_('Zatím tu nic není.') , 13, fg=SOFT)).pack(anchor='w', pady=(0, 16)); main_button(g, t_('Vytvořit první video'), lambda: page('new')).pack(anchor='w'); return
        for i, (p, t, w) in enumerate(V):
            c = tk.Frame(g, bg=BG); c.grid(row=i // 3, column=i % 3, padx=(0, 14), pady=(0, 16), sticky='nw'); lab[p] = button(c, '', lambda p=p: page('done', p), image=R._e3, padx=0, pady=0); lab[p].pack(); text(c, (t if len(t) < 30 else t[:28] + '…'), 11).pack(anchor='w'); text(c, w, 10, fg=SOFT).pack(anchor='w')
        def put(p, f):
            if lab[p].winfo_exists(): lab[p].config(image=pic(f, 280, 160))
        def w():
            for p in lab:
                if cur['page'] != 'mine': return
                try: later(put, p, thumb(p))
                except Exception as x: print(repr(x))
        threading.Thread(target=w, daemon=True).start()
    # --- shots joined into one clip; it runs on the processor, so it works while the card computes
    def p_join():
        from zvuk import join as J_; M = _m.setdefault('join', dict(L=[], song='', own=True, tone=True, run=None)); L = M['L']; L[:] = [x for x in L if os.path.exists(x['p'])]; m = column(900); K_ = dict(cut=t_('Střih'), fade=t_('Prolnutí'), black=t_('Přes černou'), slide=t_('Posun')); again = lambda: page('join')
        def add(P):
            for p in P:
                try: sec, snd, name = probe(p); L.append(dict(p=p, sec=sec, snd=snd, ours=bool(name), kind='fade', t=names().get(os.path.basename(p)[:-4]) or os.path.basename(p)))
                except No as x: messagebox.showinfo(APP, os.path.basename(p) + ': ' + str(x))
            again()
        def pick():
            P = filedialog.askopenfilenames(initialdir=setting().get('videa') or OUT, parent=R, filetypes=[(t_('Videa'), '*.mp4 *.mov *.mkv *.webm *.avi *.m4v'), ('*', '*')])
            if P: setting(videa=os.path.dirname(P[0])); add(sorted(P))
        def move(i, d):
            if 0 <= i + d < len(L): L[i], L[i + d] = L[i + d], L[i]; again()
        h = tk.Frame(m, bg=BG); h.pack(fill='x', pady=(0, 6)); text(h, t_('Spojit do klipu'), 24, True).pack(side='left'); button(h, '+ ' + t_('Přidat záběry'), pick).pack(side='right')
        wrap(text(m, t_('Vyber záběry a seřaď je. Kliknutím na přechod mezi nimi ho změníš. Původní videa zůstanou.'), 11, fg=SOFT)).pack(fill='x', pady=(0, 14))
        for i, x in enumerate(L):
            if i:                                                                  # the transition from the shot before
                y = L[i - 1]; k = list(K_); button(m, '↓  ' + K_[y['kind']], lambda y=y, k=k: (y.update(kind=k[(k.index(y['kind']) + 1) % len(k)]), again()), pady=3, font=F(11)).pack(anchor='w', padx=(56, 0), pady=3)
            f = tk.Frame(m, bg=WHITE, padx=10, pady=6); f.pack(fill='x'); text(f, '%d.' % (i + 1), 13, True, width=3).pack(side='left')
            try: tk.Label(f, image=pic(thumb(x['p']), 96, 54), bg=WHITE, bd=0).pack(side='left', padx=(0, 10))
            except Exception as q: print(repr(q))
            text(f, x['t'][:44] + ('…' if len(x['t']) > 44 else ''), 12).pack(side='left'); text(f, '   %.1f s' % x['sec'], 11, fg=SOFT).pack(side='left')
            for s, c in (('✕', lambda i=i: (L.pop(i), again())), ('↓', lambda i=i: move(i, 1)), ('↑', lambda i=i: move(i, -1))): button(f, s, c, pady=3, padx=10).pack(side='right', padx=(4, 0))
        if len(L) > 1:
            q = tk.Frame(m, bg=BG); q.pack(fill='x', pady=(12, 0)); text(q, t_('Všechny přechody:'), 11, fg=SOFT).pack(side='left', padx=(0, 8)); [button(q, K_[k], lambda k=k: ([y.update(kind=k) for y in L], again()), pady=3, font=F(11)).pack(side='left', padx=(0, 6)) for k in K_]
        f = tk.Frame(m, bg=BG); f.pack(fill='x', pady=(16, 0))
        def song():
            p = filedialog.askopenfilename(parent=R, filetypes=[(t_('Hudba'), '*.mp3 *.wav *.flac *.m4a *.ogg *.opus'), ('*', '*')])
            if p: M.update(song=p); again()
        if M['song']: button(f, '✕ ' + os.path.basename(M['song'])[:40], lambda: (M.update(song=''), again()), bg=SEA).pack(side='left')
        else: button(f, '+ ' + t_('Písnička'), song).pack(side='left')
        ow = tk.BooleanVar(value=M['own']); f.v = ow; tickbox(f, t_('Nechat i zvuk záběrů'), ow, lambda: M.update(own=ow.get())).pack(side='left', padx=14)
        to = tk.BooleanVar(value=M['tone']); f.w = to; tickbox(f, t_('Sladit barvy záběrů'), to, lambda: M.update(tone=to.get())).pack(side='left')
        V = [x for x in finished(60) if x[0] not in {y['p'] for y in L}][:18]
        f = tk.Frame(m, bg=BG); f.pack(fill='x', pady=(18, 0)); go_ = main_button(f, t_('Spojit'), lambda: None); go_.pack(side='left'); st = text(f, t_('Délka klipu: %d:%02d') % divmod(round(J_.total([x['sec'] for x in L], [x['kind'] for x in L[:-1]])), 60) if len(L) > 1 else t_('Přidej aspoň dva záběry.'), fg=SOFT); st.pack(side='left', padx=16)
        if V: text(m, t_('Moje videa'), 14, True).pack(anchor='w', pady=(22, 8)); g = tk.Frame(m, bg=BG); g.pack(fill='x')
        for i, (p, t, w) in enumerate(V):
            c = tk.Frame(g, bg=BG); c.grid(row=i // 6, column=i % 6, padx=(0, 8), pady=(0, 10), sticky='nw')
            try: button(c, '', lambda p=p: add([p]), image=pic(thumb(p), 134, 76), padx=0, pady=0).pack()
            except Exception as q: print(repr(q)); continue
            text(c, t[:18] + ('…' if len(t) > 18 else ''), 10, fg=SOFT).pack(anchor='w')
        def make_():
            n = 'klip_' + time.strftime('%m%d_%H%M%S'); out = os.path.join(OUT, n + '.mp4'); X = [dict(x) for x in L]; so, own, tone_ = M['song'], M['own'], M['tone']; ai = 'trainedAlgorithmicMedia' if all(x['ours'] for x in X) else 'compositeWithTrainedAlgorithmicMedia' if any(x['ours'] for x in X) else ''
            def tell(c): M['run'] = c; later(lambda: st.winfo_exists() and st.config(text=t_('Spojuji %d %%') % c))
            def w():
                import imageio_ffmpeg; from zvuk import znacka; bad = ''
                try: J_.join(imageio_ffmpeg.get_ffmpeg_exe(), [x['p'] for x in X], [x['sec'] for x in X], [x['snd'] for x in X], [x['kind'] for x in X[:-1]], out, so, own and any(x['snd'] for x in X), tell, ('AI-generated video' if ai.startswith('trained') else 'Contains AI-generated parts') + ' (OpenOars)' if ai else '', 'OpenOars ' + n if ai.startswith('trained') else '', tone_); ai and znacka.mark(out, ai); names(**{n: t_('Klip') + ' ' + time.strftime('%d.%m. %H:%M')})
                except Exception as x: bad = repr(x)[:300]
                M['run'] = None; later(lambda: messagebox.showinfo(APP, t_('Chyba: ') + bad) if bad else page('done', out)); bad and later(lambda: cur['page'] == 'join' and again())
            tell(0); go_.config(state='disabled'); threading.Thread(target=w, daemon=True).start()
        go_.config(command=make_, state='normal' if len(L) > 1 and M['run'] is None else 'disabled')
        if M['run'] is not None: st.config(text=t_('Spojuji %d %%') % M['run'])
    win.p_mine, win.p_join = p_mine, p_join
