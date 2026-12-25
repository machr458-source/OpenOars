# Teaches the check of the picture in the trial folder (nocni) after the trial videos are done. The installed program goes first: when it gets work, the teaching stops, its progress is kept, and it goes on afterwards.
import os, sys, time, subprocess, socket
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); MAIN = os.environ.get('OO_HLAVNI') or os.path.dirname(ROOT); IN = os.path.join(MAIN, 'ulohy'); FLAG = os.path.join(IN, 'uceni_kontroly.tmp'); LOG = os.path.join(ROOT, 'hotovo', 'uceni_kontroly.txt'); LIB = os.path.join(ROOT, 'knihovny')
def zips(d): return [x for x in os.listdir(d) if x.endswith('.zip')]
def port(n):
    try: socket.create_connection(('127.0.0.1', n), .5).close(); return True
    except OSError: return False
def say(*a): s = time.strftime('%H:%M:%S  ') + ' '.join(map(str, a)); print(s, flush=True); open(LOG, 'a', encoding='utf-8').write(s + '\n')
def main():
    if os.name == 'nt': import ctypes; ctypes.windll.kernel32.SetThreadExecutionState(0x80000001)
    env = dict(os.environ, PYTHONPATH=LIB, PYTHONUTF8='1', PYTHONUNBUFFERED='1', HF_HOME=os.environ.get('OO_MODELS') or os.path.join(MAIN, 'engine', 'modely')); py = sys.executable
    if subprocess.run([py, '-c', 'import pyarrow'], env=env, capture_output=True).returncode: say('Stahuji pyarrow'); subprocess.run([os.path.join(MAIN, 'engine', 'uv.exe' if os.name == 'nt' else 'uv'), 'pip', 'install', '--python', py, '--target', LIB, 'pyarrow'], check=True, env=dict(env, UV_CACHE_DIR=os.path.join(MAIN, 'engine', 'cache'), UV_LINK_MODE='copy'))
    say('Cekam, az budou hotova zkusebni videa')
    while zips(os.path.join(ROOT, 'ulohy')): time.sleep(5)
    open(FLAG, 'w').close()                                                        # the trial sees that the card is wanted and lets it go
    while port(47931): time.sleep(2)
    while True:
        while zips(IN): time.sleep(5)
        time.sleep(5); say('Ucim kontrolu'); f = open(LOG, 'a', encoding='utf-8'); k = subprocess.Popen([py, os.path.join(ROOT, 'uceni', 'kontrola.py'), *sys.argv[1:]], env=env, stdout=f, stderr=f, stdin=subprocess.DEVNULL)
        while k.poll() is None and not zips(IN): time.sleep(2)
        if k.poll() is not None: say('Konec uceni', k.returncode); return
        k.kill(); k.wait(); say('Karta je potreba jinde, cekam')
if __name__ == '__main__':
    try: main()
    except BaseException as x: say('SPADLO', repr(x)[:300]); raise
    finally: os.path.exists(FLAG) and os.remove(FLAG)
