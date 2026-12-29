# Help desk of the program. It does not make anything up: every answer is read from what the program knows about the video (engine/zdroje/<video>/info.json, its tracks, the last error). Words of the question only choose the subject; when they do not, the small AI picks one of the subjects by its number (mala.py, way 'pomoc').
import re
SUBJECTS = (   # (name, words in the seven languages and in English after translation, what the small AI reads); the first one that fits wins
    ('nevyslo', r'nevytvo[rř]|nedod[eě]l|spadl|zasekl|chyb(?:a|u|ov)\b|havar|crash|error|fail|not (?:been )?(?:made|created|finished)|abgest[uü]rzt|fehler|erreur|plant[ée]|fall[oó]\b|b[lł][aą]d', 'the program failed, crashed or showed an error'),
    ('lide', r'fotk\w* (?:\w+ )?(?:babi|d[eě]d|m[aá]m|t[aá]t|lid|lud|[cč]lov|osob|d[ií]t[eě]|syn|dce|man[zž])|(?:babi[cč]k|m[aá]m|t[aá]t|[cč]lov[eě]k)\w* (?:z|na) fot|photo of (?:my|me|a person|people|grand)|person in the photo|foto (?:meiner|von mir|de mi)|photo de (?:ma|mon|moi)|zdj[eę]ci\w* (?:babci|osob|mam)', 'a photo of a real person does not move'),
    ('rec', r'mluv|[rř]e[cč]\b|hlas(?!it)|hovor|voice|speak|speech|talk|narrat|stimme|sprech|spricht|\bvoz\b|habla|\bvoix\b|parle|g[lł]os(?!n)|m[oó]wi', 'nobody speaks, how to add a voice'),
    ('hudba', r'hudb|hudob|muzik|p[ií]s(?:e[nň]|ni[cč])|music|musik|m[uú]sica|musique|muzyk|\bsong', 'there is no music, how to add music'),
    ('zvuk', r'zvuk|sly[sš]|\btich|n[eě]m[eéý]\b|hlasit|sound|audio|silent|mute|hear|h[oö]r[et]|quiet|\bton\b|\bstumm|sonido|\bson\b|muet|d[zź]wi[eę]k|cich', 'the video is silent, there is no sound'),
    ('rozumel', r'pochop|(?:roz)?um[eě]l|rozum|ch[aá]p|understand|understood|comprehen|versteh|verstand|entend|compr|zrozum', 'did the program understand my description'),
    ('rozmazane', r'rozmaz|neost|ostr[eéý]|kvalit|o[sš]kliv|blur|sharp|quality|ugly|unscharf|verschwom|borros|calidad|flou|qualit|niewyra|rozmy', 'the picture is blurred, ugly or the camera slides away'),
    ('cekani', r'dlouho|pomal|kolik minut|jak rychl|tak dlouh|how long does|slow|takes? (?:so |too )?long|waiting|lange|langsam|tarda|lento|longtemps|lent\b|d[lł]ugo|wolno', 'it takes a long time'),
    ('delka', r'd[eé]lk|jak dlouh[eé]|nejv[yý][sš]|max|how long can|length|l[aä]nge|duraci|dur[ée]e|d[lł]ugo[sś][cć]', 'how long a video can be'),
    ('kde', r'(?:kde|where|\bwo\b|d[oó]nde|\bo[uù]\b|gdzie).*(?:video|vid[ée]o|film|soubor|hotov|file|datei|archivo|fichier|plik|wideo)|slo[zž]k|ulo[zž]en|folder|saved|ordner|gespeichert|carpeta|dossier', 'where the finished video is saved'),
    ('chybi', r'chyb[ií]|nen[ií] (?:tam|v)|zmiz|jin[eéýaá]|m[ií]sto|[sš]patn|nel[ií]b|nesed|missing|not there|disappear|wrong|instead|different|like it|fehlt|falsch|falta|manque|brak|[zź]le', 'something is missing or wrong in the picture'))
def subject(q):                                                                    # -> name of the subject, '' = the words do not tell
    return next((n for n, r, _ in SUBJECTS if re.search(r, q, re.I)), '')
def asks(q): return '?' in q or bool(re.match(r'\s*(?:pro[cč]|jak|kde|kdy|kolik|kdo|co |m[uů][zž]|um[ií]|d[aá] se|lze|why|how|where|when|what|who|can |does|is |do |warum|wie|wo |wann|was |kann|por qu|c[oó]mo|d[oó]nde|pourquoi|comment|o[uù] |dlaczego|gdzie|czy )', q, re.I))   # a question, not a complaint
def heard(i, tr):                                                                  # i = notes about the video, tr = its tracks -> what was wanted, what of it is not there, what is turned down to zero, what was not wanted
    w = dict(hlas=bool(i.get('rec')), hudba=bool(i.get('hudba')), ruchy=bool(i.get('druh') or i.get('zvuky'))); w = {k: v or k in tr for k, v in w.items()}; V = i.get('vol') or {}
    return [k for k in w if w[k] and k in tr and V.get(k, 100) > 0], [k for k in w if w[k] and k not in tr], [k for k in w if k in tr and V.get(k, 100) <= 0], [k for k in w if not w[k]]
def answer(n, i, tr=(), bad='', long=20, because=None):                            # -> [(sentence, what is filled in it, button)]; sentences are translated by the window. button: edit, new, report, file, ''
    o = []; i = i or {}; tr = set(tr); on, lost, zero, off = heard(i, tr); know = bool(i)
    if n == 'nevyslo': return [('Poslední video se nevytvořilo: %s', bad, 'new'), ('Když to nepomůže, nahlas mi to. Údaje o chybě se přidají samy.', '', 'report')] if bad else [('Žádnou nedávnou chybu tu nevidím. Napiš mi do hlášení, co se stalo.', '', 'report')]
    if n == 'lide': return [('Fotky s lidmi program nerozhýbe, ani rodinné. Je to schválně, aby nikdo nedělal falešná videa skutečných lidí. Člověka popiš slovy a program si ho vymyslí.', '', 'new')]
    if n == 'delka': return [('Video může mít nejvýš 3 minuty, jedna scéna nejvýš %s vteřin. Delší příběh rozděl na víc scén, nebo spoj hotová videa v Moje videa.', '%d' % long, 'new')]
    if n == 'cekani': return [('Nejvíc času bere samotné video. Zkrátíš ho menší kvalitou, kratší délkou a jedním pokusem místo dvou. Nastavíš to v režimu Pro.', '', 'new')]
    if n == 'rozmazane': return [('Rozmazání nejčastěji vznikne rychlým pohybem nebo když ujede kamera. Napiš jeden klidný pohyb, kameru nastav na „Stojí“ a zkus to znovu.', '', 'new'), ('Malé věci a obličeje v dálce jsou neostré častěji. Popiš záběr víc zblízka.', '', '')]
    if not n: return [('Tomuhle nerozumím. Zeptej se jinak, nebo mi to nahlas.', '', 'report')]
    if not know: return [('K tomuhle videu nemám poznámky, nejspíš nevzniklo v tomhle počítači. Vyber jiné v Moje videa.', '', 'mine')]
    if n == 'kde': return [('Tady je, otevřu ti složku.', '', 'file')]
    if n in ('zvuk', 'vse'):
        if not on and not lost and not zero: o.append(('Video je tiché, protože nic z toho nebylo zapnuté: řeč, hudba ani zvuky. Přidat je můžeš i teď.', '', 'edit'))
        else:
            if on: o.append(('Ve videu je: %s. Když nic neslyšíš, podívej se na hlasitost v přehrávači a v počítači.', on, ''))
            if off and n == 'zvuk': o.append(('Zapnuté nebylo: %s.', off, 'edit'))
    if n in ('rec', 'hudba'):
        k = 'hlas' if n == 'rec' else 'hudba'
        if k in on: o.append(('Ve videu je: %s. Když nic neslyšíš, podívej se na hlasitost v přehrávači a v počítači.', [k], ''))
        if k in off: o.append(('Nikdo nemluví, protože text pro řeč zůstal prázdný. Napiš ho v Úpravách videa, nebo příště rovnou do zadání.', '', 'edit') if n == 'rec' else ('Hudba nebyla zapnutá. Přidáš ji v Úpravách videa, stačí napsat, jaká má být.', '', 'edit'))
        lost, zero = [x for x in lost if x == k], [x for x in zero if x == k]
    if n in ('zvuk', 'rec', 'hudba', 'vse'):
        if lost: o.append(('Tohle mělo být ve videu, ale nevytvořilo se: %s. Zkus to znovu v Úpravách videa.', lost, 'edit'))
        if zero: o.append(('Tohle ve videu je, ale má hlasitost na nule: %s.', zero, 'edit'))
    if n in ('chybi', 'rozumel', 'vse'):
        M = list(dict.fromkeys(x for _, w in i.get('chybi') or [] for x in w)); W = i.get('why') or {}
        if M:
            o.append(('V obraze jsem nenašel: %s.', ', '.join(M), 'new'))
            for c, s in (because or {}).items():
                x = [a for a, b in W.items() if b == c]
                if x: o.append((s, ', '.join(x), ''))
        elif n != 'rozumel': o.append(('V obraze jsem nic chybějícího nezapsal. Napiš nahoru, co má být jinak, nebo to doplň v Úpravách videa.', '', 'edit'))
    if n in ('rozumel', 'chybi') and i.get('model'):
        o.append(('Tvoje zadání: %s', i.get('popis') or '', '')); o.append(('Takhle ho dostal model, anglicky: %s', i['model'][:500], '')); o.append(('Jestli je tam něco jinak, než jsi myslel, napiš to jednodušeji: kdo, co dělá a kde.', '', 'new'))
    return o
