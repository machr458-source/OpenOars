# Which of two attempts was better, in a small database (SQLite) in this computer. No descriptions of videos, pictures or names of people are kept here.
import os, json, time, sqlite3, contextlib
FILE = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'poznatky.db')
@contextlib.contextmanager
def db():
    c = sqlite3.connect(FILE, timeout=10)
    try:
        c.execute('CREATE TABLE IF NOT EXISTS volby(id INTEGER PRIMARY KEY, model TEXT, cislo INTEGER, vyhral INTEGER, kdy TEXT, poslano INTEGER DEFAULT 0, UNIQUE(model, cislo))'); yield c; c.commit()
    finally: c.close()
def vote(model, seed, won):                                                        # won = +1 or -1, the direction of the better attempt
    with db() as c: c.execute('INSERT OR REPLACE INTO volby(model, cislo, vyhral, kdy) VALUES(?,?,?,?)', (model, int(seed), 1 if won > 0 else -1, time.strftime('%Y-%m-%d')))
def voted(model, seed):
    with db() as c: r = c.execute('SELECT vyhral FROM volby WHERE model=? AND cislo=?', (model, int(seed))).fetchone(); return r and r[0]
def parcel():                                                                      # -> exactly the text that leaves the computer, '' = nothing new
    with db() as c: return '\n'.join(json.dumps(dict(volba=list(x))) for x in c.execute('SELECT model, cislo, vyhral FROM volby WHERE poslano=0 ORDER BY id LIMIT 60'))
def sent():
    with db() as c: c.execute('UPDATE volby SET poslano=1 WHERE id IN (SELECT id FROM volby WHERE poslano=0 ORDER BY id LIMIT 60)')
def count():
    with db() as c: return [c.execute('SELECT COUNT(*) FROM volby' + w).fetchone()[0] for w in ('', ' WHERE poslano=0')]
