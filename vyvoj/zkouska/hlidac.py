# Waits for work and does it, so that the tests need no clicking: work.json = {"id": "anything new", "run": [["fix3.py", "draw"], ...]}. Only scripts from this folder and from vyvoj/uceni are run, nothing else.
# Log hlidac.txt. Closing the window ends it.
import os, sys, json, time, subprocess, socket
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE); W, L, DONE = [os.path.join(HERE, n) for n in ('work.json', 'hlidac.txt', 'hlidac_done.txt')]
def say(*x): s = time.strftime('%d.%m. %H:%M:%S ') + ' '.join(map(str, x)); print(s, flush=True); open(L, 'a', encoding='utf-8').write(s + '\n')
def script(n):                                                                     # the full path of an allowed script, or None
    p = os.path.realpath(os.path.join(HERE, n)); ok = [os.path.realpath(d) for d in (HERE, os.path.join(ROOT, 'uceni'))]; return p if p.endswith('.py') and os.path.dirname(p) in ok and os.path.isfile(p) else None
def busy():                                                                        # the program makes a video (its port is open) or something else holds the card
    try: socket.create_connection(('127.0.0.1', 47831), 1).close(); return True
    except OSError: pass
    try: return int(subprocess.run(['nvidia-smi', '--query-gpu=memory.used', '--format=csv,noheader,nounits'], capture_output=True, text=True, timeout=15).stdout.split()[0]) > 4000
    except (OSError, ValueError, IndexError, subprocess.TimeoutExpired): return False
def rest():                                                                        # the job may have left the worker of the program waiting with the card in its hands; before the job the port was free, so it is not the user's
    try: c = socket.create_connection(('127.0.0.1', 47831), 1); c.sendall(b'STOP'); c.close(); say('the worker was still waiting, stopped')
    except OSError: pass
def free(calm=6):                                                                  # waits until the card is free for a minute
    n = 0; busy() and say('THE CARD IS TAKEN, waiting')
    while n < calm: n = 0 if busy() else n + 1; time.sleep(10)
def once():
    try: w = json.load(open(W, encoding='utf-8')); i = str(w['id'])
    except (OSError, ValueError, KeyError): return False                           # nothing there, or it is being written just now
    if os.path.exists(DONE) and i in open(DONE, encoding='utf-8').read().split('\n'): return False
    open(DONE, 'a', encoding='utf-8').write(i + '\n')                              # written first: work that breaks the computer is not started again and again
    for r in w['run']:
        p = script(r[0])
        if not p: say('NOT ALLOWED', r[0]); continue
        free()
        say('START', *r); k = subprocess.call([sys.executable, p] + [str(a) for a in r[1:]], cwd=HERE); say('END', r[0], 'code', k); rest()
    say('WAITING'); return True
if __name__ == '__main__':
    say('READY')
    while '--once' not in sys.argv: once(); time.sleep(10)
    once()
