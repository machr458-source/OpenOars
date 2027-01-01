# Part of the window: the page "Settings", the rules, the language and updates.
from tkinter import filedialog
from tkinter import messagebox
import os
import sys
import threading
import time
import tkinter as tk
def add(app, win):                                                                     # app = the program (vlastni.py), win = what the parts of the window share
    ADD, BG, BTN, GO, HERE, INK, No, OUT, REPO, ROOT, SOFT, TERMS = app.ADD, app.BG, app.BTN, app.GO, app.HERE, app.INK, app.No, app.OUT, app.REPO, app.ROOT, app.SOFT, app.TERMS
    TX, VERSION, WHITE, _m, add_addon, addons, advice, forget, gb = app.TX, app.VERSION, app.WHITE, app._m, app.add_addon, app.addons, app.advice, app.forget, app.gb
    halt_all, install, lessons, newest, night_ready, num, setting = app.halt_all, app.install, app.lessons, app.newest, app.night_ready, app.num, app.setting
    size_of, start, t_, told, web = app.size_of, app.start, app.t_, app.told, app.web
    APP, C, F, LOCK, R, busy, button, column, combo, cur, gauge = win.APP, win.C, win.F, win.LOCK, win.R, win.busy, win.button, win.column, win.combo, win.cur, win.gauge
    later, link, main_button, page, store, strip, text, tickbox = win.later, win.link, win.main_button, win.page, win.store, win.strip, win.text, win.tickbox
    wrap = win.wrap
    def p_rules():                                                                 # once, and again when the rules change
        m = column(720); h = tk.Frame(m, bg=BG); h.pack(fill='x', pady=(10, 14)); text(h, t_('Než začneš'), 24, True).pack(side='left'); language(h).pack(side='right')
        for x in (t_('Za to, co vložíš a co s videem uděláš, odpovídáš ty. Používej jen obrázky, texty a zvuky, na které máš právo.'), t_('Nenapodobuj skutečné lidi bez jejich souhlasu a nikomu videem neubližuj.'), t_('Nahotu, sexuální obsah a obrázky s lidmi program odmítá. Kontroly se ale můžou splést.'), t_('Když video zveřejníš, napiš, že ho vytvořila AI. Nevydávej ho za skutečný záznam.'), t_('Program je zdarma a bez záruky.')):
            q = tk.Frame(m, bg=WHITE, padx=16, pady=11); q.pack(fill='x', pady=(0, 8)); wrap(text(q, x, 12)).pack(fill='x')
        y = tk.BooleanVar(value=False); f = tk.Frame(m, bg=BG); f.pack(fill='x', pady=(10, 0))
        def go():
            if y.get(): setting(pravidla=dict(verze=TERMS, program=VERSION, kdy=time.strftime('%Y-%m-%d %H:%M'))); page('new')
        def full(): web('https://github.com/%s/blob/main/%sACCEPTABLE-USE.md' % (REPO, 'docs/cs/' if app.UI == 'cs' else ''))
        b = main_button(f, t_('Začít'), go); b.config(state='disabled', bg=BTN, disabledforeground=SOFT); tickbox(m, t_('Rozumím a budu se tím řídit'), y, lambda: b.config(state='normal' if y.get() else 'disabled', bg=GO if y.get() else BTN)).pack(anchor='w', before=f); b.pack(side='left'); button(f, t_('Celá pravidla'), full, pady=14).pack(side='left', padx=10)
        wrap(text(m, t_('Uloží se jen v tomhle počítači: verze pravidel, verze programu, datum a čas.'), 10, fg=SOFT)).pack(fill='x', pady=(14, 0)); R._ru = (y, go)
    # --- settings: everything that is not needed every day
    def language(f):
        LN = {'Čeština': 'cs', **{v.get('_name', k): k for k, v in TX.items()}}; lv = tk.StringVar(value=next((k for k, v in LN.items() if v == app.UI), 'English')); lc = combo(f, lv, list(LN), 16); lc.v = lv
        def change(e):
            if LN[lv.get()] != app.UI: store(); app.UI = LN[lv.get()]; setting(jazyk=app.UI); _m['page'] = 'set'; R._again = True; R._end = True; R.destroy()
        lc.bind('<<ComboboxSelected>>', change); return lc
    def p_set():
        m = column(); h = tk.Frame(m, bg=BG); h.pack(fill='x', pady=(0, 8)); text(h, t_('Nastavení'), 24, True).pack(side='left'); button(h, t_('Nahlásit problém nebo nápad'), win.tell_us).pack(side='right')
        def part(t): f = tk.Frame(m, bg=WHITE, padx=16, pady=14); f.pack(fill='x', pady=(0, 12)); text(f, t, 14, True).pack(anchor='w', pady=(0, 8)); return f
        language(part(t_('Jazyk'))).pack(anchor='w'); f = part(t_('Aktualizace') + '   ' + VERSION); q = tk.Frame(f, bg=WHITE); q.pack(fill='x'); button(q, t_('Zkontrolovat novou verzi'), upd).pack(side='left'); au = tk.BooleanVar(value=setting().get('kontrola', True)); q.v = au; tickbox(q, t_('Kontrolovat při spuštění'), au, lambda: setting(kontrola=au.get())).pack(side='left', padx=16); R._u = wrap(text(f, '', 11, fg=SOFT)); R._u.pack(fill='x', pady=(6, 0))
        f = part(t_('Učení z úprav')); lr = tk.BooleanVar(value=setting().get('ucit', True)); f.v = lr; tickbox(f, t_('Učit se z mých úprav'), lr, lambda: (setting(ucit=lr.get()), page('set'))).pack(anchor='w'); L_ = lessons(); I_ = [(t, k, v) for t in ('hlasitost', 'hlasy') for k, v in L_[t].items()]
        if lr.get(): q = tk.Frame(f, bg=WHITE); q.pack(fill='x', pady=(6, 0)); I_ or text(q, t_('Zatím jsem se nic nenaučil.'), 11, fg=SOFT).pack(anchor='w'); [button(q, told(t, k, v) + '   ✕', lambda t=t, k=k: (forget(t, k), page('set')), font=F(11), pady=3).grid(row=n // 3, column=n % 3, padx=(0, 6), pady=(0, 6), sticky='w') for n, (t, k, v) in enumerate(I_[:12])]
        f = part(t_('Doplňky (LoRA)')); wrap(text(f, t_('Doplněk naučí model něco nového, třeba určitou věc nebo styl. Používej jen doplňky, které smíš použít, a žádné skutečné lidi.'), 11, fg=SOFT)).pack(fill='x', pady=(0, 8)); A_ = addons(C); on_ = dict(setting().get('doplnky') or {}); f.v = []
        for x in A_:
            q = tk.Frame(f, bg=WHITE); q.pack(fill='x', pady=2); b = tk.BooleanVar(value=x['zap'] and x['sedi']); f.v.append(b)
            def flip_(x=x, b=b): on_.pop(x['soubor'], None); b.get() and on_.update({x['soubor']: x['sila']}); setting(doplnky=on_)
            y = tickbox(q, x['jmeno'], b, flip_); y.pack(side='left'); x['sedi'] or (y.config(state='disabled'), text(q, t_('je pro jinou velikost modelu'), 11, fg=SOFT).pack(side='left', padx=8)); link(q, t_('Smazat'), lambda x=x: messagebox.askyesno(APP, t_('Smazat doplněk %s?') % x['jmeno']) and (os.remove(os.path.join(ADD, x['soubor'])), on_.pop(x['soubor'], None), setting(doplnky=on_), page('set'))).pack(side='right')
            if x['sedi']:
                w = tk.StringVar(value='%d %%' % round(100 * x['sila'])); z = combo(q, w, ['50 %', '75 %', '100 %', '125 %'], 6); z.v = w; z.pack(side='right', padx=8); text(q, t_('Síla'), 11, fg=SOFT).pack(side='right')
                def power(e, x=x, w=w, b=b): x['sila'] = int(w.get().split()[0]) / 100; b.get() and (on_.update({x['soubor']: x['sila']}), setting(doplnky=on_))
                z.bind('<<ComboboxSelected>>', power)
        def new_addon():
            p = filedialog.askopenfilename(parent=R, filetypes=[(t_('Doplňky (LoRA)'), '*.safetensors')])
            if p:
                try: add_addon(p); page('set')
                except No as e: messagebox.showinfo(APP, str(e))
        button(f, '+ ' + t_('Přidat doplněk'), new_addon).pack(anchor='w', pady=(8, 0))
        from zvuk import poznatky as K
        f = part(t_('Pomoct s vývojem')); wrap(text(f, t_('Když uděláš dva pokusy, budou se lišit jen jemným nastavením modelu a ty vybereš lepší. Když zapneš i noční učení, tvůj počítač nejdřív nakreslí asi 1000 obrázků pro společný test. Výsledky zůstanou v tomhle počítači, dokud je sám nepošleš.'), 11, fg=SOFT)).pack(fill='x', pady=(0, 8)); hp = tk.BooleanVar(value=bool(setting().get('pomoc'))); f.v = hp; tickbox(f, t_('Porovnávat pokusy a pomáhat ladit model'), hp, lambda: setting(pomoc=hp.get())).pack(anchor='w'); c_ = K.count()
        if K.SCHRANKA: ps = tk.BooleanVar(value=bool(setting().get('posilat'))); f.w = ps; tickbox(f, t_('Výsledky společného testu posílat samy (jen čísla, žádné osobní údaje)'), ps, lambda: setting(posilat=ps.get())).pack(anchor='w', pady=(4, 0))
        text(f, t_('Volby: %d, nových: %d') % tuple(c_), 11, fg=SOFT).pack(anchor='w', pady=(6, 0)); q = tk.Frame(f, bg=WHITE); q.pack(fill='x', pady=(8, 0)); button(q, t_('Poslat, co jsem zjistil'), share).pack(side='left'); button(q, t_('Navrhnout, co model neumí'), lambda: win.tell_us('neumi')).pack(side='left', padx=8)
        from zvuk import noc; f = part(t_('Noční učení')); wrap(text(f, t_('Když nic netvoříš, program kreslí malé fotky náhodných věcí, sám kontroluje, jestli sedí s popisem, a podle toho ladí model. Nech okno otevřené, nejlíp přes noc. Změna se použije, jen když projde zkouškou na 96 obrázcích a nezhorší ostrost.'), 11, fg=SOFT)).pack(fill='x', pady=(0, 8)); nv = tk.BooleanVar(value=bool(setting().get('noc'))); f.v = nv; ns = noc.state(size_of(C)); nm = tk.StringVar(value=t_('Kroků: %d   ·   zlepšení ve zkoušce: %.1f %%') % (ns['n'], 100 * ns['zisk']))
        def nightly():
            if not nv.get(): setting(noc=False); return
            T_ = dict(text='', stop=False)
            def tell(x): D = T_.get('dl'); later(nm.set, x + ('   %d %%' % gb(D)[0] if D else ''))
            def w():
                with LOCK:
                    try: night_ready(C, tell, T_); setting(noc=True); start(); later(nm.set, t_('Zapnuto, učí se, když nic netvoříš.'))
                    except Exception as x: later(lambda x=x: (nv.set(False), nm.set(t_('Chyba: ') + repr(x)[:200])))
            threading.Thread(target=w, daemon=True).start()
        if C: tickbox(f, t_('Učit se, když je karta volná'), nv, nightly).pack(anchor='w')
        wrap(tk.Label(f, textvariable=nm, font=F(11), bg=WHITE, fg=SOFT, anchor='w', justify='left')).pack(fill='x', pady=(6, 0)); R._noc = nv, nightly, nm
        from zvuk import pamet
        if C and pamet.choice(C[1] * 1.0737):                                      # only cards that can run both
            f = part(t_('Model pro video')); bg_ = tk.BooleanVar(value=pamet.large(C[1] * 1.0737)); f.v = bg_; wrap(text(f, t_('Velký model kreslí lepší obraz, ale na téhle kartě počítá po částech a trvá to několikrát déle. Poprvé se stáhne asi 11 GB. Změna platí od dalšího videa.'), 11, fg=SOFT)).pack(fill='x', pady=(0, 8))
            def bigger(): setting(velky=bg_.get()); pc = os.path.join(HERE, 'rychlost.json'); os.path.exists(pc) and os.remove(pc); win.ct, win.best, win.mins = advice(C)
            tickbox(f, t_('Používat velký model'), bg_, bigger).pack(anchor='w'); R._vm = bg_, bigger
        f = part(t_('Značka AI')); wrap(text(f, t_('Každé video z OpenOars nese neviditelnou značku, že ho vytvořila AI. Tady ji můžeš v jakémkoli videu vyhledat.'), 11, fg=SOFT)).pack(fill='x', pady=(0, 8)); q = tk.Frame(f, bg=WHITE); q.pack(fill='x'); R._zn = zl = wrap(text(f, '', 11, fg=INK)); zl.pack(fill='x', pady=(6, 0)); button(q, t_('Zkontrolovat video'), lambda: check_mark(zl)).pack(side='left')
        f = part(t_('Počítač')); wrap(text(f, win.ct, 11, fg=SOFT)).pack(fill='x', pady=(0, 8)); R._mt = {}
        for k, n in (('cpu', t_('Procesor')), ('ram', 'RAM'), ('gpu', t_('Karta')), ('vram', t_('Paměť karty'))): q = tk.Frame(f, bg=WHITE); q.pack(fill='x', pady=2); text(q, n, 11, width=14).pack(side='left'); y = gauge(q, 10, width=280); y.pack(side='left'); l = text(q, '', 11, fg=SOFT); l.pack(side='left', padx=12); R._mt[k] = (y, l)
    def share():                                                                   # shows the exact text first, then opens GitHub, where the user sends it
        from zvuk import poznatky as K; b = K.parcel()
        if not b: messagebox.showinfo(APP, t_('Zatím není co poslat. Porovnej dva pokusy nebo zapni noční učení.')); return
        X = tk.Toplevel(R, bg=BG, padx=22, pady=18); X.title(t_('Poslat, co jsem zjistil')); X.transient(R); X.geometry('680x520'); wrap(text(X, t_('Odejde přesně tenhle text a nic jiného. Bude na GitHubu veřejný pod tvým účtem.'), 12), 620).pack(fill='x', pady=(0, 10)); foot = tk.Frame(X, bg=BG); foot.pack(side='bottom', fill='x', pady=(12, 0)); v = tk.Text(X, height=10, width=10, wrap='word', font=F(10), bg=WHITE, fg=INK, relief='flat', bd=0, padx=10, pady=8); v.insert('1.0', b); v.config(state='disabled'); v.pack(fill='both', expand=True)
        def send(): import urllib.parse; web('https://github.com/%s/issues/new?' % REPO + urllib.parse.urlencode(dict(title='[poznatky] ' + VERSION, body='```\n%s\n```' % b))); K.sent(); X.destroy(); cur['page'] == 'set' and page('set')
        main_button(foot, t_('Pokračovat na GitHub'), send, font=F(13, 'bold'), padx=24, pady=9).pack(side='left'); button(foot, t_('Zrušit'), X.destroy, pady=10).pack(side='left', padx=10); X.bind('<Escape>', lambda e: X.destroy()); R._sh = dict(win=X, body=b)
    def check_mark(l, p=None):
        p = p or filedialog.askopenfilename(initialdir=setting().get('videa') or OUT, parent=R, filetypes=[(t_('Videa'), '*.mp4 *.mov *.mkv *.webm *.avi *.m4v'), ('*', '*')])
        if not p: return
        l.config(text=t_('Hledám značku…'))
        def w():
            try: from zvuk import znacka; k = znacka.check(p); x = (t_('Ano, značka OpenOars tu je') + ': ' + ', '.join(t_(dict(udaj='v údajích souboru', obraz='v obraze', zvuk='ve zvuku')[y]) for y in k) + '.') if k else t_('Značku jsem nenašel. Neznamená to, že video není z AI, jen že není z OpenOars nebo se značka ztratila.')
            except Exception as e: x = t_('Chyba: ') + repr(e)[:200]
            later(lambda: l.winfo_exists() and l.config(text=x))
        threading.Thread(target=w, daemon=True).start()
    def meters(o):
        w = getattr(R, '_work', None)
        if w and w['u'].winfo_exists(): N = dict(cpu=t_('Procesor'), ram='RAM', gpu=t_('Karta'), vram=t_('Paměť karty')); w['u'].config(text='   ·   '.join('%s %s' % (N[k], d if k in ('ram', 'vram') else '%d %%' % round(v) + (', ' + d if d else '')) for k, v, d in o))
        for k, v, d in o:
            y, l = getattr(R, '_mt', {}).get(k, (None, None))
            if y is not None and y.winfo_exists(): y.put(v); l.config(text='%d %%' % round(v) + ('   ' + d if d else ''))
    # --- updates
    def told_(x): later(lambda: hasattr(R, '_u') and R._u.winfo_exists() and R._u.config(text=x))
    def update(v):
        strip('up', t_('Stahuji novou verzi…'))
        def w():
            try: install(v); later(restart)
            except Exception as x: later(strip, 'up', t_('Aktualizace se nepovedla: ') + repr(x)[:200], (t_('Zavřít'), lambda: None))
        threading.Thread(target=w, daemon=True).start()
    def restart(): import subprocess; store(); halt_all(); subprocess.Popen([sys.executable, os.path.abspath(app.__file__), '--po'], cwd=ROOT); R._end = True; R.destroy()
    def offer(v): strip('up', t_('Je tu nová verze %s.') % v, (t_('Aktualizovat'), lambda: update(v) if not busy() or messagebox.askyesno(APP, t_('Právě se tvoří video. Aktualizace ho přeruší a pak se bude pokračovat. Aktualizovat?')) else offer(v)), (t_('Teď ne'), lambda: setting(preskocit=v)))
    def upd(quiet=False):                                                          # quiet = the check at start: says nothing when there is no news or no internet
        quiet or told_(t_('Hledám novou verzi…'))
        def w():
            try:
                v = newest()
                if num(v) > num(VERSION):
                    quiet or told_('')
                    if not quiet or setting().get('preskocit') != v: later(offer, v)
                elif not quiet: told_(t_('Máš nejnovější verzi (%s).') % VERSION)
            except Exception as x: quiet or told_(t_('Kontrola se nepovedla: ') + repr(x)[:200])
        threading.Thread(target=w, daemon=True).start()
    win.p_rules, win.p_set, win.meters, win.restart, win.offer, win.upd = p_rules, p_set, meters, restart, offer, upd
