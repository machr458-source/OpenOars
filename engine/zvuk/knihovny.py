# Libraries the program needs but the computer does not have: happens when a newer ZIP is unpacked over an older installation.
import os, re, subprocess, sys
from importlib.metadata import version, PackageNotFoundError
HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
def lacks(lines):                                                                  # -> lines of requirements.txt that are not installed in the wanted version
    o = []
    for l in (x.split('#')[0].strip() for x in lines):
        if not l: continue
        n, _, w = l.partition('==')
        try: v = version(n.strip())
        except PackageNotFoundError: v = None
        if v is None or w and v != w.strip(): o.append(l)
    return o
def repair():                                                                      # installs only what is missing; without internet the worker then says itself what it lacks
    L = lacks(open(os.path.join(HERE, 'requirements.txt'), encoding='utf-8')); uv = os.path.join(HERE, 'uv.exe' if os.name == 'nt' else 'uv')
    if not L or not os.path.exists(uv): return L
    print('chybi knihovny, instaluji:', *L, flush=True)
    subprocess.run([uv, 'pip', 'install', '--python', sys.executable, *L], env=dict(os.environ, UV_CACHE_DIR=os.path.join(HERE, 'cache'), UV_LINK_MODE='copy'), stdout=sys.stdout, stderr=sys.stdout, stdin=subprocess.DEVNULL, creationflags=0x08000000 if os.name == 'nt' else 0)
    return L
