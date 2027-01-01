# Part of the window: the button "Create video": checks the description, prepares everything and starts the job.
from tkinter import messagebox
from zvuk import mala
import os
import re
import threading
import time
def add(app, win):                                                                     # app = the program (vlastni.py), win = what the parts of the window share
    Cancel, MUS, No, OUT, STOP, _m, addons, asked, brain, cancel = app.Cancel, app.MUS, app.No, app.OUT, app.STOP, app._m, app.addons, app.asked, app.brain, app.cancel
    chosen, english, eyes, fetch_models, halt_all, lang, make = app.chosen, app.english, app.eyes, app.fetch_models, app.halt_all, app.lang, app.make
    names, needed, scenes_of, setting, start, still, t_ = app.names, app.needed, app.scenes_of, app.setting, app.start, app.still, app.t_
    voices_ready, weak = app.voices_ready, app.weak
    APP, C, LOCK, S, cur, flux_photo, job, later, minutes, page = win.APP, win.C, win.LOCK, win.S, win.cur, win.flux_photo, win.job, win.later, win.minutes, win.page
    store, strong = win.store, win.strong
    # --- 2. making
    def go():
        import tempfile, shutil
        store(); Z, common, tries, q, kind_, style, voice = job(); Z = [dict(x) for x in Z]
        if any(len(x['text']) < 3 for x in Z): n = next(k for k, x in enumerate(Z) if len(x['text']) < 3); S['podrobne'] and (cur.update(tab='sceny', at=n), page('new')); messagebox.showinfo(APP, t_('Napiš prosím aspoň jednu větu, co se má stát.')); return
        from zvuk import opravy
        for x in Z:                                                                # ten times a fox in the forest and now a boat in the forest: asks once, the answer is remembered
            l = lang(x['text']); t = opravy.fix(x['text'], l); s = opravy.slip(t, [opravy.fix(y, lang(y)) for y in asked()]); keep_ = setting().get('nechat') or []
            if not s or s[0] in keep_ or re.sub(r'^(?:the|an?) ', '', english(s[1], l).lower().strip(' .')) not in opravy.library(): continue   # a thing was changed, not "runs" for "jumps"
            if messagebox.askyesno(APP, t_('V posledních videích bylo „%s“. Nemyslel jsi ho i teď, místo „%s“?') % (s[1], s[0])): x['text'] = re.sub(r'(?i)\b%s\b' % re.escape(s[0]), s[1], t)
            else: setting(nechat=(keep_ + [s[0]])[-50:])
        k = dict(speech=S['rec_text'] if S['rec'] and S['podrobne'] else '', voice=voice, sounds=kind_ if S['zvuky'] else '', tune=S['hudba'], style=style if S['hudba'] else '', quality=q, look=S['filtr'] if S['podrobne'] else None, faces=S['obliceje'] and (S['podrobne'] or not weak(C)), sketches=1 if weak(C) else 2, fluent=S['plynule'] and S['podrobne'], detail=S['vzhled'] or not S['podrobne'], watch=S['hlidat'] or not S['podrobne'], lora=addons(C, True), pairs=bool(setting().get('pomoc')), photo=S['foto'], ai=S['ai'] and mala.able(C), written=S['dopsano'], film=S['film'], neat=S['neat'] or not S['podrobne'], noise=S['zvuk_text'] if S['podrobne'] else '', lips=S['pusa']); S['foto'] and k.update(speech='', sounds='', tune=False); mu_ = not S['foto'] and (S['hudba'] or MUS.search(' '.join(x['text'] for x in Z))); title = Z[0]['text'].split('\n')[0].strip(); T_ = dict(text='', od=time.time(), stop=False, celkem=minutes()[0]); _m['prep'] = T_; _m['odhad'] = T_['celkem']; page('work')
        def tell(x):                                                               # every message is also the place where a cancelled job ends
            if T_['stop']: raise Cancel()
            T_['text'] = x
        tmp_ = tempfile.mkdtemp()
        def people_in(Z, tell, T_, d):                                             # the scenes with chosen characters get their first picture
            from zvuk import postavy as P, kresba; N_ = [n for n in S['postavy'] if n in P.load()]
            if not N_ or S['foto'] or not strong: return Z
            t = ' '.join(x['text'] for x in Z)
            if STOP.search(t) or STOP.search(english(t)): raise No(t_('Tohle téma program nedělá, zkus prosím jiný popis.'))
            fetch_models(kresba.NEED, tell, T_); T_.pop('dl', None); halt_all(); return P.scenes(scenes_of(Z), N_, english, d, S['tall'], lambda a, b: tell(t_('Kreslím postavy: %d z %d') % (a, b)))
        def drawn(Z, tell, T_, d):                                                 # every other scene gets its first picture from FLUX and a sentence that says only what moves
            if not S['flux'] or S['foto'] or not k['ai'] or not strong: return Z
            from zvuk import postavy as P, kresba; Z = scenes_of(Z); t = ' '.join(x['text'] for x in Z)
            if STOP.search(t) or STOP.search(english(t)): raise No(t_('Tohle téma program nedělá, zkus prosím jiný popis.'))
            fetch_models(kresba.NEED, tell, T_); T_.pop('dl', None); halt_all(); return P.first(Z, __import__('sys').modules[__name__], d, S['tall'], tell, lambda a, b: tell(t_('Kreslím obrázky: %d z %d') % (a, b)))
        def paint():                                                               # just a picture: FLUX draws it, the video model stays asleep and does not even have to be downloaded
            from zvuk import kresba, kontrola; use = strong and k['ai'] and k['detail'] and brain(tell, T_); fetch_models(kresba.NEED + [(kontrola.REPO, kontrola.FILES_)], tell, T_); T_.pop('dl', None); halt_all()
            en, fs = still(' '.join(x.strip() for x in (Z[0]['text'], common) if x.strip()), tries, S['tall'], tell, q, chosen(Z[0]), k['look'] or ('film' if k['film'] else ''), C, use, lambda x: T_.update(podil=x)); names(**{f[:-4]: title + (' (%d)' % (i + 1) if len(fs) > 1 else '') for i, f in enumerate(fs)}); _m['en'] = en
            if _m.get('prep') is T_: later(page, 'done', os.path.join(OUT, fs[0]))
        def w():
            with LOCK:
                bad = None
                try:
                    if flux_photo(): paint()
                    else:
                        tell(''); fetch_models(needed(C, mu_, k['sounds'] == 'moss'), tell, T_); k['speech'] and voices_ready(tell, T_); k['watch'] = k['watch'] and eyes(tell, T_); k['ai'] = k['ai'] and k['detail'] and brain(tell, T_); Y = drawn(people_in(Z, tell, T_, tmp_), tell, T_, tmp_); en, fs = make(Y, common, tries, S['tall'], tell, **k); names(**{f[:-4]: title + (' (%d)' % (i + 1) if len(fs) > 1 else '') for i, f in enumerate(fs)}); 
                        if T_['stop']: cancel([f[:-4] for f in fs]); raise Cancel()
                        _m['mine'] = [f[:-4] for f in fs]; _m['en'] = en; start()
                except Cancel: pass
                except No as x: bad = str(x)
                except MemoryError: bad = t_('Došla paměť počítače (RAM). Zavři prosím prohlížeč a další programy a zkus to znovu.')
                except Exception as x: bad = t_('Chyba: ') + repr(x)[:300]
                shutil.rmtree(tmp_, ignore_errors=True)
                if _m.get('prep') is T_: _m['prep'] = None
                if bad and not T_['stop']: later(page, 'fail', bad)
        threading.Thread(target=w, daemon=True).start()
    win.go = go
