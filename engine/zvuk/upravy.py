# Edits a finished video by a short text: cut, speed, title, loudness. ffmpeg does it, nothing is generated and the original stays.
import os, re, shutil, subprocess, tempfile
N = r'(\d+(?:[.,]\d+)?)'; U = r'\s*(?:s\b|sec\w*|sek\w*|seg\w*)'                      # words in Czech, English, German, Spanish, French, Polish
FIRST = r'(?:prvn\w*|first|erste\w*|primer\w*|premi[eè]r\w*|pierwsz\w*)'; LAST = r'(?:posledn\w*|last|letzte\w*|[uú]ltim\w*|derni[eè]r\w*|ostatni\w*)'
RANGE = r'\b(?:od|from|von|desde|de)\s+' + N + r'(?:' + U + r')?\s*(?:do|to|until|bis|hasta|a|à)\s+' + N
GONE = r'odstra[nň]|sma[zž]|vynech|vyho[dď]|vystřih|ustřih|u[rř][ií]zn|odřízn|remove|delete|cut (?:off|out)|drop|skip|entfern|lösch|quita|elimin|borra|supprim|enl[eè]v|usu[nń]|wytnij|skasuj'
FAST = r'zrychl|speed(?:ed)? ?up|faster|schneller|beschleunig|aceler|acc[eé]l|przyspiesz'; SLOW = r'zpomal|slow|langsamer|verlangsam|ralenti|spowoln|zwolni'
MUTE = r'(?:vypni|odstra[nň]|sma[zž]) zvuk|bez zvuku|ztlum|\bmute|(?:no|without|remove) (?:the )?sound|stumm|ohne ton|silenci|sin sonido|coup\w* le son|sans son|wycisz|bez dźwięku'
QUIET = r'ztiš|tišš|tišej|quieter|leiser|más bajo|moins fort|ciszej'; LOUD = r'zesil|hlasitěj|louder|lauter|más alto|plus fort|głośniej'
TITLE = r'titul|n[aá]pis|text|title|caption|titel|t[ií]tulo|titre|tytuł'
def parse(text):                                                                   # -> operations, parts of the text it did not understand
    f = lambda x: float(x.replace(',', '.')); q = []
    s = re.sub(r'["„“”«»]([^"„“”«»]+)["„“”«»]', lambda m: (q.append(m[1].strip()), '\0')[1], text); ops, rest = [], []
    for c in re.split(r'[;\n]|[.,](?!\d)|(?<!\d)\s(?:a pak|and then|a|and|und|y|et|i|pak|then|dann)\s(?!\d|los\b|las\b|la\b|el\b)', s):
        l = (c or '').lower().strip()
        if not l: continue
        away = 'drop' if re.search(GONE, l) else 'keep'; m = re.search(RANGE, l); a = re.search(FIRST + r'\s+' + N + U + '|' + N + r'\s+' + FIRST + U, l); z = re.search(LAST + r'\s+' + N + U + '|' + N + r'\s+' + LAST + U, l); k = re.search(FAST + '|' + SLOW, l)
        if '\0' in l and re.search(TITLE, l) and q: ops.append(('title', q.pop(0)))
        elif re.search(MUTE, l): ops.append(('volume', 0.))
        elif re.search(QUIET, l): ops.append(('volume', .4))
        elif re.search(LOUD, l): ops.append(('volume', 1.8))
        elif m and f(m[2]) > f(m[1]): ops.append((away, f(m[1]), f(m[2])))
        elif a: ops.append((away, 0., f(a[1] or a[2])))
        elif z: ops.append((away, -f(z[1] or z[2]), None))
        elif k and '%' not in l: n = re.search(N, l); n = min(20., max(.05, f(n[1]))) if n else 2.; ops.append(('speed', n if re.search(FAST, l) else 1 / n))
        else: rest.append(c.replace('\0', '„%s“' % q.pop(0) if q else '').strip())
    return ops, rest
def _look(ff, p, nw):
    x = subprocess.run([ff, '-hide_banner', '-i', p], capture_output=True, stdin=subprocess.DEVNULL, **nw).stderr.decode('utf-8', 'replace')
    d = re.search(r'Duration: (\d+):(\d+):([\d.]+)', x); r = re.search(r'([\d.]+) fps', x)
    return int(d[1]) * 3600 + int(d[2]) * 60 + float(d[3]), float(r[1]) if r else 30., bool(re.search(r'Stream #.*Audio:', x))
def left(ops, sec):                                                                # -> seconds of the original that stay, the condition for ffmpeg
    P = [(o[0], max(0., sec + o[1]) if o[1] < 0 else o[1], sec + 1 if o[2] is None else o[2]) for o in ops if o[0] in ('keep', 'drop')]
    if not P: return sec, None
    inside = lambda t: all((a <= t < b) == (k == 'keep') for k, a, b in P)
    return sum(inside(i / 50) for i in range(int(sec * 50))) / 50, '*'.join(('%s(gte(t,%.3f)*lt(t,%.3f))' % ('' if k == 'keep' else 'not', a, b)) for k, a, b in P)
FONTS = [os.path.join(os.environ.get('WINDIR', r'C:\Windows'), 'Fonts', x) for x in ('segoeuib.ttf', 'arialbd.ttf', 'arial.ttf')] + ['/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf', '/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf', '/usr/share/fonts/TTF/DejaVuSans-Bold.ttf', '/usr/share/fonts/dejavu-sans-fonts/DejaVuSans-Bold.ttf']
def _title(ff, src, t, png, nw):                                                   # drawn here: the ffmpeg for Linux cannot write text
    import io; from PIL import Image, ImageDraw, ImageFont
    W, H = Image.open(io.BytesIO(subprocess.run([ff, '-v', 'error', '-i', os.path.abspath(src), '-frames:v', '1', '-f', 'image2pipe', '-c:v', 'png', '-'], capture_output=True, stdin=subprocess.DEVNULL, **nw).stdout)).size
    font = next((x for x in FONTS if os.path.exists(x)), None)
    if not font: raise ValueError('pismo')
    i = Image.new('RGBA', (W, H)); g = ImageDraw.Draw(i); z = max(12, min(W, H) // 11)
    while True:
        F = ImageFont.truetype(font, z); L = ['']
        for w in t.split(): L[-1:] = [L[-1] + ' ' + w] if L[-1] and g.textlength(L[-1] + ' ' + w, F) < W * .9 else [L[-1], w] if L[-1] else [w]
        if z <= 12 or len(L) < 4 and max(g.textlength(x, F) for x in L) < W * .94: break
        z = max(12, int(z * .9))
    g.multiline_text((W / 2, H - H / 14), '\n'.join(L), font=F, fill='white', stroke_width=max(2, z // 12), stroke_fill='black', anchor='md', align='center'); i.save(png)
def edit(src, dst, ops, name):                                                     # raises ValueError('kratke') when nothing would be left, ValueError('pismo') without a font
    import imageio_ffmpeg; ff = imageio_ffmpeg.get_ffmpeg_exe(); nw = dict(creationflags=0x08000000) if os.name == 'nt' else {}
    sec, fps, snd = _look(ff, src, nw); stays, cond = left(ops, sec); vf, af = ['fps=%.5g' % fps], []; d = tempfile.mkdtemp(prefix='openoars_')
    if stays < .5: raise ValueError('kratke')
    if cond: vf += ["select='%s'" % cond, 'setpts=N/FRAME_RATE/TB']; af += ["aselect='%s'" % cond, 'asetpts=N/SR/TB']
    speed = 1.
    for o in ops:
        if o[0] == 'speed': speed *= o[1]
        if o[0] == 'volume' and o[1] == 0: snd = False
        elif o[0] == 'volume': af.append('volume=%.2f,alimiter=limit=0.95' % o[1])
    if stays / speed < .5: raise ValueError('kratke')
    if speed != 1:
        vf += ['setpts=PTS/%.6f' % speed, 'fps=%.5g' % fps]
        while speed > 2: af.append('atempo=2'); speed /= 2
        while speed < .5: af.append('atempo=0.5'); speed *= 2
        af.append('atempo=%.6f' % speed)
    try:
        T = ' '.join(o[1] for o in ops if o[0] == 'title'); part = os.path.join(d, 'x.mp4'); vf.append('crop=trunc(iw/2)*2:trunc(ih/2)*2'); inp, pic = [], ''
        if T: _title(ff, src, T, os.path.join(d, 't.png'), nw); inp = ['-i', 't.png']; pic = '[p];[p][1:v]overlay=0:0'
        a = ['-map', '0:a:0', '-af', ','.join(af) or 'anull', '-c:a', 'aac', '-b:a', '160k'] if snd else ['-an']
        r = subprocess.run([ff, '-v', 'error', '-y', '-i', os.path.abspath(src), *inp, '-filter_complex', '[0:v:0]' + ','.join(vf) + pic + '[v]', '-map', '[v]', '-c:v', 'libx264', '-crf', '16', '-pix_fmt', 'yuv420p', *a, '-metadata', 'comment=OpenOars ' + name, '-movflags', '+faststart', part], cwd=d, capture_output=True, stdin=subprocess.DEVNULL, **nw)
        if r.returncode: raise RuntimeError(r.stderr.decode('utf-8', 'replace').strip()[-300:])
        with open(src, 'rb') as f: f.seek(max(0, os.path.getsize(src) - 65536)); e = f.read()   # the note "made by AI" stays also in the edited video
        k = e.rfind(b'uuid' + bytes.fromhex('BE7ACFCB97A942E89C71999491E3AFAC'))
        if k >= 4: open(part, 'ab').write(e[k - 4:k - 4 + int.from_bytes(e[k - 4:k], 'big')])
        shutil.copy(part, dst + '.part'); os.replace(dst + '.part', dst)
    finally: shutil.rmtree(d, ignore_errors=True)
