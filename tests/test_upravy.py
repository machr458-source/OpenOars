import os, sys, subprocess, tempfile
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'engine'))
import upravy, imageio_ffmpeg
def check(c, want): print('ok  ' if c == want else 'FAIL', c, '' if c == want else 'want %s' % (want,)); return c == want
ok = True
ok &= check(upravy.parse('ořízni na prvních 5 sekund'), [('trim', 0.0, 5.0)])
ok &= check(upravy.parse('ořízni od 2,5 s do 9 s'), [('trim', 2.5, 9.0)])
ok &= check(upravy.parse('zrychli 2×'), [('speed', 2.0)])
ok &= check(upravy.parse('zpomal 2 krát'), [('speed', 0.5)])
ok &= check(upravy.parse('přidej titulek "Ahoj světe"'), [('title', 'Ahoj světe')])
ok &= check(upravy.parse('vypni zvuk'), [('mute',)])
ok &= check(upravy.parse('udělej to hezčí'), [])
d = tempfile.mkdtemp(); src = os.path.join(d, 'a.mp4'); ff = imageio_ffmpeg.get_ffmpeg_exe()
subprocess.run([ff, '-v', 'error', '-f', 'lavfi', '-i', 'testsrc=size=320x240:rate=24:duration=10', '-f', 'lavfi', '-i', 'sine=duration=10', '-c:v', 'libx264', '-c:a', 'aac', '-shortest', '-y', src], check=True)
for txt in ('ořízni na prvních 3 sekund', 'zrychli 2× a vypni zvuk', 'zrychli 4×'):
    dst = os.path.join(d, 'o.mp4'); args = upravy.command(upravy.parse(txt), src, dst, font=None)
    r = subprocess.run([ff, *args], capture_output=True, text=True); ok &= check(r.returncode == 0, True)
    p = subprocess.run([ff, '-hide_banner', '-i', dst], capture_output=True, text=True).stderr
    import re; dur = re.search(r'Duration: (\d+):(\d+):([\d.]+)', p); sec = int(dur[1]) * 3600 + int(dur[2]) * 60 + float(dur[3])
    print('    %-28s vystup %.2f s, zvuk: %s' % (txt, sec, 'Audio' in p))
print('HOTOVO' if ok else 'CHYBY')
