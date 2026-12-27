# Invisible mark "made by AI in OpenOars" in the picture and in the sound, and the check that finds it again. It carries no name, number or other data about the user or the computer.
import numpy as np, cv2, os, re, subprocess
KEY = 0x0A125; WP, HP = 480, 270                                                   # the pattern is defined for a picture 480 points wide and repeats itself
def _noise(k, h, w, sg):                                                           # soft random spots without edges and without a visible grid
    f = np.fft.rfft2(np.random.default_rng(k).standard_normal((h, w))); y, x = np.fft.fftfreq(h)[:, None], np.fft.rfftfreq(w)[None]; r = np.hypot(x, y); n = np.fft.irfft2(f * np.exp(-(r * sg * 2 * np.pi) ** 2 / 2) * (1 - np.exp(-(r / .045) ** 2)), (h, w)); return (n / n.std()).clip(-2.5, 2.5).astype(np.float32)
_P = {}
def _tile():
    if 'p' not in _P: _P['p'] = _noise(KEY, HP, WP, 1.1)
    return _P['p']
def _full(W, H):                                                                   # the pattern for a whole picture; the shorter side decides, so it works for wide and tall videos
    if (W, H) not in _P: s = min(W, H) / HP; p = np.tile(_tile(), (int(H / s / HP) + 2, int(W / s / WP) + 2)); _P[W, H] = cv2.resize(p, None, fx=s, fy=s, interpolation=cv2.INTER_CUBIC)[:H, :W]
    return _P[W, H]
def picture(f, part=None, at=(0, 0), size=None):                                   # -> the picture with the mark; stronger in busy places, weaker on plain ones. part: how strongly each point is marked
    h, w = f.shape[:2]; W, H = size or (w, h); p = _full(W, H)[at[1]:at[1] + h, at[0]:at[0] + w]; g = cv2.cvtColor(f, cv2.COLOR_RGB2GRAY); s = cv2.resize(g, (max(8, w // 4), max(8, h // 4)), interpolation=cv2.INTER_AREA).astype(np.float32)
    v = cv2.GaussianBlur(s * s, (0, 0), 4) - cv2.GaussianBlur(s, (0, 0), 4) ** 2; a = cv2.resize(.65 + .065 * np.sqrt(np.maximum(v, 0)).clip(0, 14), (w, h), interpolation=cv2.INTER_LINEAR); d = p * a
    if part is not None: d = d * part
    n = np.random.default_rng(7).random((h, w), np.float32) - .5; d = (d + n).round().astype(np.int16)   # dither: weak marks survive the rounding
    return np.clip(f.astype(np.int16) + d[..., None], 0, 255).astype(np.uint8)
SR, NF, HOP, BANDS, LONG, HOLD = 44100, 2048, 1024, 28, 32, 3                      # sound: 28 bands between 400 and 7000 Hz, the pattern changes every 70 ms and repeats after 2.2 s
def _bands(): e = np.geomspace(400, 7000, BANDS + 1) * NF / SR; return [(int(round(a)), max(int(round(a)) + 1, int(round(b)))) for a, b in zip(e[:-1], e[1:])]
def _sound_pattern(): q = np.sign(np.random.default_rng(KEY + 1).standard_normal((LONG, BANDS))); return np.repeat(q, HOLD, 0).astype(np.float32)
def sound(x, db=.9):                                                               # x: mono samples -1..1 at 44100 Hz -> the same with the mark: single bands a touch louder or quieter
    n = len(x); w = np.hanning(NF + 1)[:-1] ** .5; y = np.concatenate([np.zeros(NF), x, np.zeros(2 * NF)]).astype(np.float32); o = np.zeros_like(y); P = _sound_pattern(); L = len(P); B = _bands(); G = np.ones((L, NF // 2 + 1), np.float32)
    for k, (a, b) in enumerate(B): G[:, a:b] = 10 ** (P[:, k:k + 1] * db / 20)
    G = sum(np.roll(G, k, 1) for k in (-1, 0, 1)) / 3; G = .5 * G + .25 * (np.roll(G, 1, 0) + np.roll(G, -1, 0))
    for i in range((len(y) - NF) // HOP + 1): o[i * HOP:i * HOP + NF] += np.fft.irfft(np.fft.rfft(y[i * HOP:i * HOP + NF] * w) * G[i % L], NF).astype(np.float32) * w
    return o[NF:NF + n]
def sound_file(p):                                                                 # a 16-bit wav, changed in place; both channels get the same mark
    import wave
    with wave.open(p) as w: r, c, x = w.getframerate(), w.getnchannels(), np.frombuffer(w.readframes(w.getnframes()), '<i2').astype(np.float32) / 32768
    x = np.stack([sound(y) for y in x.reshape(-1, c).T], 1)
    with wave.open(p, 'wb') as w: w.setnchannels(c); w.setsampwidth(2); w.setframerate(r); w.writeframes((x.clip(-.99, .99) * 32767).astype('<i2').tobytes())
def _exe(): import imageio_ffmpeg; return imageio_ffmpeg.get_ffmpeg_exe()
def _run(*a): return subprocess.run([_exe(), *a], capture_output=True, stdin=subprocess.DEVNULL, creationflags=0x08000000 if os.name == 'nt' else 0)
def _grey(p, most=48):                                                             # -> small grey pictures of a video, None = no video
    x = _run('-hide_banner', '-i', p).stderr.decode('utf-8', 'replace'); m = re.search(r'Video:.*?(\d{2,5})x(\d{2,5})', x); d = re.search(r'Duration: (\d+):(\d+):([\d.]+)', x)
    if not m: return None
    W, H = int(m[1]), int(m[2]); s = HP / min(W, H); w, h = round(W * s), round(H * s); sec = int(d[1]) * 3600 + int(d[2]) * 60 + float(d[3]) if d else 5; r = _run('-v', 'error', '-i', p, '-vf', 'fps=%.4f,scale=%d:%d:flags=area,format=gray' % (min(8, most / max(sec, .5)), w, h), '-f', 'rawvideo', '-pix_fmt', 'gray', '-').stdout
    n = len(r) // (w * h)
    return np.frombuffer(r[:n * w * h], np.uint8).reshape(n, h, w).astype(np.float32) if n else None
def _score(G, part=None):                                                          # part = (y0, y1, x0, x1) as shares of the picture: only that piece is looked at
    h, w = G.shape[1:]; A = np.zeros((HP, WP), np.float64); a, b, c, d = [round(u * v) for u, v in zip(part or (0, 1, 0, 1), (h, h, w, w))]; M = np.zeros((h, w), np.float32); M[a:b, c:d] = 1
    for f in G:
        e = f - cv2.GaussianBlur(f, (0, 0), 2.2); e = e / (cv2.GaussianBlur(np.abs(e), (0, 0), 6) + 1.5); e = e.clip(-3, 3) * M
        for y in range(0, h, HP):
            for z in range(0, w, WP): c = e[y:y + HP, z:z + WP]; A[:c.shape[0], :c.shape[1]] += c
    P = _tile(); P = P - cv2.GaussianBlur(P, (0, 0), 2.2); F, Q = np.fft.rfft2(A), np.fft.rfft2(P); c = np.fft.irfft2(F / (np.abs(F) + 1e-6 + .3 * np.abs(F).mean()) * np.conj(Q), (HP, WP)); return float(c.max() / c.std())
def seen(p): G = _grey(p); return 0. if G is None else _score(G)                   # -> how clearly the mark is in the picture (about 1-5 without it, more than 8 = found)
SURE = 6.5                                                                         # the weakest piece of our videos has 8 to 33, foreign or mixed ones at most 4.4
def drawn(p):                                                                      # -> was the whole video drawn by OpenOars? The mark has to be everywhere: in the beginning, middle and end, left and right, up and down
    G = _grey(p, 72)
    if G is None or len(G) < 6: return 0.
    return min(_score(g, q) for g in np.array_split(G, 3) for q in ((0, 1, 0, .5), (0, 1, .5, 1), (0, .5, 0, 1), (.5, 1, 0, 1)))
def drawn_picture(p):                                                              # the same for one picture; p = a file or a PIL picture. Foreign ones have at most 5, ours 18 and more
    from PIL import Image; i = (Image.open(p) if isinstance(p, str) else p).convert('RGB'); k = HP / min(i.size); g = np.asarray(i.resize((round(i.width * k), round(i.height * k)), Image.BOX).convert('L'), np.float32); h, w = g.shape; return _score(g[None]) > 10 and all(_score(g[None], q) > SURE for q in ((0, 1, 0, .5), (0, 1, .5, 1)))   # both halves, so a repaired piece of a foreign picture is not enough
def heard(p):                                                                      # the same for the sound
    r = _run('-v', 'error', '-i', p, '-vn', '-ac', '1', '-ar', str(SR), '-f', 'f32le', '-').stdout; x = np.frombuffer(r, np.float32)[:SR * 180]
    if len(x) < SR * 2 or np.abs(x).max() < 1e-3: return 0.
    P = _sound_pattern(); L = len(P); B = _bands(); w = np.hanning(NF); best = 0.
    for off in (0, HOP // 2):
        n = (len(x) - off - NF) // HOP; E = np.empty((n, BANDS), np.float32)
        for i in range(n): f = np.abs(np.fft.rfft(x[off + i * HOP:off + i * HOP + NF] * w)) ** 2; E[i] = [f[a:b].mean() for a, b in B]
        E = 10 * np.log10(E + 1e-9); q = E - cv2.blur(E, (1, 4 * HOLD + 1)); q -= cv2.blur(q, (5, 1)); q = q.clip(-6, 6); q /= q.std(0) + .3; A = np.zeros((L, BANDS)); [A.__setitem__(slice(None), A + np.pad(q[i:i + L], ((0, L - len(q[i:i + L])), (0, 0)))) for i in range(0, n, L)]
        c = np.fft.irfft((np.fft.rfft(A, axis=0) * np.conj(np.fft.rfft(P, axis=0))).sum(1), L); best = max(best, float(c.max() / (np.sqrt((A ** 2).sum()) + 1e-9)))
    return best
def check(p):                                                                      # -> what was found: 'udaj' (note in the file), 'obraz', 'zvuk'
    with open(p, 'rb') as f: n = f.seek(0, 2); f.seek(0); a = f.read(4 << 20); f.seek(max(0, n - (4 << 20))); a += f.read()
    return [k for k, y in (('udaj', b'digitalsourcetype/' in a and b'OpenOars' in a), ('obraz', seen(p) > 7.5), ('zvuk', heard(p) > 6.2)) if y]
def xmp(kind='trainedAlgorithmicMedia'):                                           # standard machine-readable note "made by AI" (XMP + IPTC digital source type), asked for by the EU AI Act, Article 50(2)
    return ('<?xpacket begin="\ufeff" id="W5M0MpCehiHzreSzNTczkc9d"?><x:xmpmeta xmlns:x="adobe:ns:meta/"><rdf:RDF xmlns:rdf="http://www.w3.org/1999/02/22-rdf-syntax-ns#"><rdf:Description rdf:about="" xmlns:Iptc4xmpExt="http://iptc.org/std/Iptc4xmpExt/2008-02-29/" xmlns:xmp="http://ns.adobe.com/xap/1.0/" xmp:CreatorTool="OpenOars" Iptc4xmpExt:DigitalSourceType="http://cv.iptc.org/newscodes/digitalsourcetype/' + kind + '"/></rdf:RDF></x:xmpmeta><?xpacket end="r"?>')
def mark(p, kind='trainedAlgorithmicMedia'):
    x = xmp(kind).encode()
    with open(p, 'ab') as f: f.write((len(x) + 24).to_bytes(4, 'big') + b'uuid' + bytes.fromhex('BE7ACFCB97A942E89C71999491E3AFAC') + x)
