# Joins finished shots into one clip: hard cut, cross-fade, through black or a slide between them, and a song under it. ffmpeg does it on the processor, so it works while the card is computing something else.
import os, re, subprocess
KINDS = dict(cut=None, fade='fade', black='fadeblack', slide='smoothleft'); LONG = dict(fade=.7, black=1., slide=.6); FPS = 30
HIDE = dict(creationflags=0x08000000) if os.name == 'nt' else {}
def size(exe, p):                                                                  # -> width and height as they are shown
    x = subprocess.run([exe, '-hide_banner', '-i', p], capture_output=True, stdin=subprocess.DEVNULL, **HIDE).stderr.decode('utf-8', 'replace'); m = re.search(r'Video:.*?\b(\d{2,5})x(\d{2,5})', x)
    if not m: raise ValueError('no video: ' + os.path.basename(p))
    w, h = int(m[1]), int(m[2])
    return (h, w) if re.search(r'rotation of -?90', x) else (w, h)
def steps(secs, kinds):                                                            # -> length of every transition; it never takes more than a third of a neighbour
    return [0. if k == 'cut' else round(min(LONG[k], a / 3, b / 3), 3) for k, a, b in zip(kinds, secs, secs[1:])]
def total(secs, kinds): return sum(secs) - sum(steps(secs, kinds))
def tones(exe, files, secs):                                                       # -> how to multiply red, green and blue of every shot, so that neighbours do not differ in the tint; brightness stays, a night is a night
    import numpy as np; C = []
    for p, s in zip(files, secs):
        q = []
        for t in (.2, .5, .8):
            b = subprocess.run([exe, '-v', 'error', '-ss', '%.2f' % (s * t), '-i', p, '-frames:v', '1', '-vf', 'scale=32:18', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], capture_output=True, stdin=subprocess.DEVNULL, **HIDE).stdout
            if len(b) == 1728: q.append(np.frombuffer(b, np.uint8).reshape(-1, 3).mean(0) + 4)
        c = np.mean(q, 0) if q else np.full(3, 128.); C.append(np.log(c / c.mean()))
    C = np.stack(C); o = []
    for i in range(len(C)): d = (np.median(C[max(0, i - 2):i + 3], 0) - C[i]) * .6; o.append(tuple(np.exp(np.clip(d - d.mean(), -.1, .1)).round(4).tolist()))   # at most a tenth: a fire may stay orange
    return o
def graph(secs, sound, kinds, W, H, song, own, tone=None):                                    # -> filter for ffmpeg; the inputs are the shots and then the song
    F = []; n = len(secs); D = steps(secs, kinds)
    for i, s in enumerate(secs):
        F.append('[%d:v]scale=%d:%d:force_original_aspect_ratio=decrease:flags=lanczos,pad=%d:%d:-1:-1,setsar=1,%sfps=%d,format=yuv420p,tpad=stop_mode=clone:stop_duration=1,trim=duration=%.3f,setpts=PTS-STARTPTS,fps=%d,settb=AVTB[v%d]' % (i, W, H, W, H, 'format=rgb24,colorchannelmixer=rr=%.4f:gg=%.4f:bb=%.4f,' % tone[i] if tone else '', FPS, s, FPS, i))
        if own: F.append(('[%d:a]' % i if sound[i] else 'anullsrc=r=44100:cl=stereo,') + 'aresample=44100,aformat=channel_layouts=stereo,apad,atrim=duration=%.3f,asetpts=PTS-STARTPTS[a%d]' % (s, i))
    v, a, at = 'v0', 'a0', secs[0]
    for i, (k, d) in enumerate(zip(kinds, D), 1):
        at -= d; F.append('[%s][v%d]' % (v, i) + ('concat=n=2:v=1:a=0' if k == 'cut' else 'xfade=transition=%s:duration=%.3f:offset=%.3f' % (KINDS[k], d, at)) + ',fps=%d,settb=AVTB[x%d]' % (FPS, i)); v = 'x%d' % i
        if own: F.append('[%s][a%d]' % (a, i) + ('concat=n=2:v=0:a=1' if k == 'cut' else 'acrossfade=d=%.3f:c1=qsin:c2=qsin' % d) + '[y%d]' % i); a = 'y%d' % i
        at += secs[i]
    if song: F.append('[%d:a]aresample=44100,aformat=channel_layouts=stereo,atrim=duration=%.3f,afade=t=out:st=%.3f:d=2,apad,atrim=duration=%.3f[s]' % (n, at, max(0, at - 2), at))
    if song and own: F.append('[%s]volume=0.5[q];[s][q]amix=inputs=2:normalize=0,alimiter=limit=0.95[o]' % a); a = 'o'   # the song leads, the sound of the shots stays under it
    elif song: a = 's'
    return ';'.join(F), v, a if song or own else None, at
def join(exe, files, secs, sound, kinds, out, song='', own=True, tell=lambda pct: None, note='', comment='', tone=False):
    from collections import Counter; W, H = Counter(size(exe, p) for p in files).most_common(1)[0][0]; W, H = W // 2 * 2, H // 2 * 2; f, v, a, sec = graph(secs, sound, kinds, W, H, song, own, tones(exe, files, secs) if tone and len(files) > 1 else None)
    g = out + '.x.txt'; open(g, 'w', encoding='utf-8').write(f); x = out + '.x.mp4'                # a long filter does not fit into a command of Windows
    k = subprocess.Popen([exe, '-v', 'error', '-y', '-progress', 'pipe:1', '-nostats', *sum((['-i', p] for p in list(files) + ([song] if song else [])), []), '-filter_complex_script', g, '-map', '[%s]' % v, *(['-map', '[%s]' % a, '-c:a', 'aac', '-b:a', '192k'] if a else []), '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '15', '-pix_fmt', 'yuv420p', '-t', '%.3f' % sec, '-metadata', 'comment=' + comment, '-metadata', 'description=' + note, '-movflags', '+faststart', x], stdin=subprocess.DEVNULL, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, **HIDE); last = []
    try:
        for l in k.stdout:
            l = l.decode('utf-8', 'replace').strip(); m = re.match(r'out_time_(?:ms|us)=(\d+)', l)
            if m: tell(min(99, round(int(m[1]) / 1e4 / sec)))
            elif '=' not in l or ' ' in l: last = (last + [l])[-6:]
        k.wait()
        if k.returncode: raise RuntimeError(' '.join(last)[:600] or 'ffmpeg')
        os.replace(x, out); return sec
    finally:
        k.poll() is None and k.kill(); [os.remove(y) for y in (g, x) if os.path.exists(y)]
