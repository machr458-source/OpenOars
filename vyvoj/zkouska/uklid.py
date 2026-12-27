# Vanocni uklid slozky OpenOars. Nejdriv ukaze seznam s velikostmi, maze az po potvrzeni pismenem A. Videa, cekajici ulohy a pouzivane modely nechava byt.
import os, glob, shutil, sys
R = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))) if len(sys.argv) < 2 else sys.argv[1]; P = lambda *a: os.path.join(R, *a); H = P('engine', 'modely', 'hub')
def size(p): return os.path.getsize(p) if os.path.isfile(p) else sum(os.path.getsize(os.path.join(d, f)) for d, _, F in os.walk(p) for f in F)
qwen = [x for x in glob.glob(os.path.join(H, 'models--Qwen--Qwen3.5-2B', 'snapshots', '*', 'model.safetensors-00001-of-00001.safetensors'))]; dup = P('nocni', 'scenarista', 'model'); mine = os.path.join(dup, 'model.safetensors-00001-of-00001.safetensors')
same = qwen and os.path.exists(mine) and os.path.getsize(qwen[0]) == os.path.getsize(mine)
L = [('instalacni soubory knihoven (program uz je ma nainstalovane)', [P('engine', 'cache')]),
     ('maly model videa 2B (tvoje karta pouziva velky)', glob.glob(os.path.join(H, 'models--Lightricks--LTX-Video', 'snapshots', '*', 'ltxv-2b-0.9.8-distilled.safetensors'))),
     ('druha kopie male AI z nocnich testu', [dup] if same else []),
     ('pripravene texty z velkeho nocniho testu, ten uz skoncil', [P('nocni', 'velky', 'texty')]),
     ('Florence-2 (zkouseli jsme ji, nepouziva se)', [os.path.join(H, 'models--florence-community--Florence-2-base')]),
     ('cizi zrychlovace, na kterych spadla mala AI', glob.glob(os.path.join(H, 'kernels--kernels-community--*')) + [os.path.join(H, '.verified-kernels')]),
     ('rozbalene archivy a nedodelane kousky videi', [P('nocni.zip'), P('nocni2.zip'), P('zkouska-0.5.zip')] + glob.glob(P('nocni', 'hotovo', '*.part.mp4')))]
L = [(n, [p for p in ps if os.path.exists(p)]) for n, ps in L]; L = [(n, ps, sum(map(size, ps))) for n, ps in L if ps]
if not L: print('Uz je uklizeno.'); sys.exit()
print('Na disku je volno %.1f GB.\n\nSmazalo by se:' % (shutil.disk_usage(R).free / 1e9))
for n, ps, z in L: print('  %6.2f GB  %s' % (z / 1e9, n)); [print('             ' + os.path.relpath(p, R)) for p in ps]
print('\n  %6.2f GB  celkem\n\nNesaha na: hotovo, ulohy, zkouska-0.5, data na uceni a modely, ktere program pouziva.\nSmazane nejde vratit z kose, modely se ale daji stahnout znovu.' % (sum(z for *_, z in L) / 1e9))
if input('\nSmazat? Napis A a Enter, cokoli jineho nic nesmaze: ').strip().lower() != 'a': print('Nic jsem nesmazal.'); sys.exit()
def undo(f, p, e): os.chmod(p, 0o700); f(p)                                        # soubory jen pro cteni
for n, ps, z in L:
    for p in ps:
        try: shutil.rmtree(p, onerror=undo) if os.path.isdir(p) else os.remove(p); print('smazano:', os.path.relpath(p, R))
        except Exception as x: print('NESLO SMAZAT:', os.path.relpath(p, R), repr(x)[:120])
print('\nHotovo. Na disku je volno %.1f GB.' % (shutil.disk_usage(R).free / 1e9))
