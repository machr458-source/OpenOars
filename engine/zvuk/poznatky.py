# What the user taught the program, in a small database (SQLite) in this computer: own words of the dictionary and which of two attempts was better. No descriptions of videos, pictures or names of people are kept here.
import os, re, json, time, sqlite3, contextlib
FILE = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'poznatky.db')
@contextlib.contextmanager
def db():
    c = sqlite3.connect(FILE, timeout=10)
    try:
        c.execute('CREATE TABLE IF NOT EXISTS slova(nazev TEXT PRIMARY KEY, vzhled TEXT, en TEXT, en_vzhled TEXT, kdy TEXT, poslano INTEGER DEFAULT 0)')
        c.execute('CREATE TABLE IF NOT EXISTS volby(id INTEGER PRIMARY KEY, model TEXT, cislo INTEGER, vyhral INTEGER, kdy TEXT, poslano INTEGER DEFAULT 0, UNIQUE(model, cislo))'); yield c; c.commit()
    finally: c.close()
def add(name, look, en, en_look):
    with db() as c: c.execute('INSERT OR REPLACE INTO slova VALUES(?,?,?,?,?,0)', (name.strip()[:60], look.strip()[:400], en.strip()[:80], en_look.strip()[:500], time.strftime('%Y-%m-%d')))
def drop(name):
    with db() as c: c.execute('DELETE FROM slova WHERE nazev=?', (name,))
def words():
    with db() as c: return [dict(zip(('nazev', 'vzhled', 'en', 'en_vzhled', 'poslano'), r)) for r in c.execute('SELECT nazev, vzhled, en, en_vzhled, poslano FROM slova ORDER BY nazev')]
def used(text, en):                                                                # own words that a text mentions; endings may differ (roleta, rolety, roletou)
    def there(n, t):
        W = re.findall(r'\w+', n.lower()); return bool(W) and re.search(r'\b' + r'\W+'.join(re.escape(w[:max(3, len(w) - 2)] if len(w) > 4 else w) + (r'\w{0,4}' if len(w) > 3 else '') for w in W) + r'\b', t.lower())
    return [w['en_vzhled'].rstrip('. ') + '.' for w in words() if there(w['nazev'], text) or there(w['en'], en)][:3]
def vote(model, seed, won):                                                        # won = +1 or -1, the direction of the better attempt
    with db() as c: c.execute('INSERT OR REPLACE INTO volby(model, cislo, vyhral, kdy) VALUES(?,?,?,?)', (model, int(seed), 1 if won > 0 else -1, time.strftime('%Y-%m-%d')))
def voted(model, seed):
    with db() as c: r = c.execute('SELECT vyhral FROM volby WHERE model=? AND cislo=?', (model, int(seed))).fetchone(); return r and r[0]
def parcel():                                                                      # -> exactly the text that leaves the computer, '' = nothing new
    with db() as c:
        s = c.execute('SELECT nazev, vzhled, en, en_vzhled FROM slova WHERE poslano=0 LIMIT 12').fetchall(); h = c.execute('SELECT model, cislo, vyhral FROM volby WHERE poslano=0 ORDER BY id LIMIT 60').fetchall()
    return '\n'.join([json.dumps(dict(slovo=list(x)), ensure_ascii=False) for x in s] + [json.dumps(dict(volba=list(x))) for x in h])
def sent():
    with db() as c: c.execute('UPDATE slova SET poslano=1 WHERE nazev IN (SELECT nazev FROM slova WHERE poslano=0 LIMIT 12)'); c.execute('UPDATE volby SET poslano=1 WHERE id IN (SELECT id FROM volby WHERE poslano=0 ORDER BY id LIMIT 60)')
def count():
    with db() as c: return [c.execute('SELECT COUNT(*) FROM %s%s' % (t, w)).fetchone()[0] for t in ('slova', 'volby') for w in ('', ' WHERE poslano=0')]
