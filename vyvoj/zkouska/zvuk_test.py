# To listen: natural speech (MOSS-TTS) with invented voices, and which of the models that are already here can make sounds and music too, so that fewer of them are needed.
#   python zvuk_test.py        results in hotovo/zvuk_test, what happened in vysledek_zvuk.txt; what exists is not made again
import os, sys, json, subprocess, time
HERE = os.path.dirname(os.path.abspath(__file__)); ENG = os.path.join(os.path.dirname(os.path.dirname(HERE)), 'engine'); sys.path.insert(0, ENG); import vlastni as v
D = os.path.join(v.OUT, 'zvuk_test'); os.makedirs(os.path.join(D, 'hlasy'), exist_ok=True); W = lambda n: os.path.join(D, n + '.wav'); C = lambda n: os.path.join(D, 'hlasy', n + '.npy')
def say(*x): s = time.strftime('%H:%M:%S ') + ' '.join(map(str, x)); print(s, flush=True); open(os.path.join(HERE, 'vysledek_zvuk.txt'), 'a', encoding='utf-8').write(s + '\n')
def run(name, file, *a):
    t = time.time(); k = subprocess.Popen([sys.executable, os.path.join(ENG, 'zvuk', file), *a], stdout=subprocess.PIPE, stderr=subprocess.STDOUT); last = b''
    while x := k.stdout.read1(4096): last = (last + x)[-4000:]; sys.stdout.write(x.decode('utf-8', 'replace')); sys.stdout.flush()
    k.wait(); say(name, 'v poradku' if not k.returncode else 'NEJDE: ' + ' '.join(last.decode('utf-8', 'replace').split())[-600:], '| %.1f min' % ((time.time() - t) / 60))
WHO = [('babicka', 'An elderly woman with a warm, kind voice.', 'Pojďte jíst, děti! Oběd už je na stole a polévka stydne.', 'A umyjte si ruce, ano?'), ('deda', 'An old man with a deep, friendly voice.', 'Už běžím! A co je dneska dobrého?', 'Hm, ta polévka krásně voní.'),
    ('vypravec', 'A calm male storyteller with a low voice.', 'Za sedmero horami stál starý hrad. A v tom hradu už sto let nikdo nebydlel.', 'Až jednoho rána se v okně rozsvítilo světlo.'), ('mlada_zena', 'A young woman with a clear, lively voice.', 'Dobrý den! Dnes vám ukážu, jak se na frézce obrábí kus železa.', 'Nejdřív ho pevně upneme do svěráku.')]
if os.name == 'nt': import ctypes; ctypes.windll.kernel32.SetThreadExecutionState(0x80000001)
v.halt_all(); free = __import__('shutil').disk_usage(ENG).free / 1e9; say('ZKOUSKA ZVUKU, volno na disku %.0f GB' % free)
J = [dict(text=t, jazyk='Czech', pokyn=p, seed=s, out=W('rec_%s_%d' % (n, s)), kody=C('%s_%d' % (n, s))) for n, p, t, _ in WHO for s in (1, 2, 3)]
J += [dict(text=t2, jazyk='Czech', hlas=C('%s_1' % n), seed=9, out=W('rec_%s_1_dalsi_veta' % n)) for n, _, _, t2 in WHO]                                     # the same voice again, another sentence
J += [dict(text='', kolem=k, seed=1, nejvys=6, out=W('mosstts_zvuk_' + n)) for n, k in (('vlny', 'Sea waves breaking on a rocky shore, seagulls in the distance.'), ('hudba', 'Calm harp and flute music.'))]   # its makers do not promise this
J = [j for j in J if not os.path.exists(j['out'])]
if J and free < 16 and not os.path.isdir(os.path.join(os.environ['HF_HOME'], 'hub', 'models--OpenMOSS-Team--MOSS-TTS-Local-Transformer-v1.5')): say('NEJDE: na disku je malo mista, rec potrebuje 14 GB')
elif J: f = os.path.join(D, 'vstup.json'); json.dump(J, open(f, 'w', encoding='utf-8'), ensure_ascii=False); run('REC MOSS-TTS', 'hlas.py', f); os.remove(f)
S = [('vlny', 'Sea waves breaking on a rocky shore, seagulls in the distance.'), ('bagr', 'A diesel excavator digging, engine rumble, stones falling from the bucket.'), ('hudba_harfa', 'Calm instrumental music, harp and flute, slow and gentle.')]
for n, p in S:
    if not os.path.exists(W('moss_' + n)): run('MOSS ZVUKY ' + n, 'moss.py', W('moss_' + n), '8', '1', p)
for n, p in S[:2]:
    if not os.path.exists(W('ace_' + n)): run('ACE-STEP ' + n, 'hudba.py', W('ace_' + n), '8', '1', 'sound effect, field recording, no music, no melody, no instruments: ' + p)
say('HOTOVO')
