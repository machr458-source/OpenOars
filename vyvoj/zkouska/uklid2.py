# The clean-up the owner agreed to (29.12.): the trial copy of the text model, the old exam zkouska.npz and the cache xet are deleted, finished starters go to nocni/stare_bat. Nothing else is touched. Log hlidac.txt.
import os, sys, shutil
R = os.path.abspath(sys.argv[1]) if len(sys.argv) > 1 else os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', '..')); LOG = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'hlidac.txt')
KEEP = {'START.bat', 'HLIDAC.bat', 'ZALOHA.bat', 'OZNACOVANI.bat', 'OZNACOVANI_MOBIL.bat'}
def say(*x): s = 'UKLID ' + ' '.join(map(str, x)); print(s, flush=True); open(LOG, 'a', encoding='utf-8').write(s + '\n')
P = lambda *a: os.path.join(R, *a)
def size(p): return os.path.getsize(p) if os.path.isfile(p) else sum(os.path.getsize(os.path.join(d, f)) for d, _, F in os.walk(p) for f in F)
def drop(p, why=True):
    if not os.path.exists(p): return say('neni tam', p)
    if not why: return say('nechavam', p)
    n = size(p); shutil.rmtree(p) if os.path.isdir(p) else os.remove(p); say('smazano %.2f GB' % (n / 1e9), p)
if not os.path.exists(P('START.bat')) or not os.path.isdir(P('engine', 'modely')): sys.exit('not the folder of the program: ' + R)
q = P('engine', 'modely', 'hub', 'models--city96--t5-v1_1-xxl-encoder-bf16', 'snapshots', '1b9c856aadb864af93c1dcdc226c2774fa67bc86', 'model.safetensors')
drop(q + '.q8', os.path.exists(q))                                                 # only when the original is there
K = P('nocni', 'uceni', 'data_kontrola'); drop(os.path.join(K, 'zkouska.npz'), os.path.exists(os.path.join(K, 'zkouska2.npz')))
drop(P('engine', 'modely', 'xet'))
D = P('nocni', 'stare_bat'); os.makedirs(D, exist_ok=True); n = 0
for f in sorted(os.listdir(R)):
    if f.lower().endswith('.bat') and f not in KEEP: os.replace(P(f), os.path.join(D, f)); n += 1
say('presunuto', n, 'spoustecu do nocni/stare_bat'); say('volno na disku %.0f GB' % (shutil.disk_usage(R).free / 1e9))
