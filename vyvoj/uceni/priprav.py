# Step 1 of teaching: videos from the folder "videa" are checked, cut into short clips and listed in popisy.csv, where you correct the descriptions.
import os, sys, csv, json, subprocess
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(HERE)), 'engine')); import vlastni as v
IN, OUT, LIST = os.path.join(HERE, 'videa'), os.path.join(HERE, 'klipy'), os.path.join(HERE, 'popisy.csv'); FPS, N = 15, 73; SEC = N / FPS   # 73 frames = 4.9 s, the speed the program makes videos in
def main():
    import imageio_ffmpeg; from PIL import Image; from zvuk import kontrola; FF = imageio_ffmpeg.get_ffmpeg_exe(); os.makedirs(IN, exist_ok=True); os.makedirs(OUT, exist_ok=True)
    F = sorted(f for f in os.listdir(IN) if f.lower().endswith(('.mp4', '.mov', '.mkv', '.webm', '.avi', '.m4v')))
    if not F: print('\n Do slozky "%s" dej svoje videa a spust to znovu.' % IN); return
    old = {}
    if os.path.exists(LIST): old = {r['soubor']: r['popis'] for r in csv.DictReader(open(LIST, encoding='utf-8-sig'), delimiter=';')}   # corrected descriptions are never lost
    R = []; bad = 0
    for f in F:
        p = os.path.join(IN, f)
        try: sec = v.probe(p)[0]
        except Exception: print(' ', f, '- nejde precist, vynechavam'); bad += 1; continue
        if sec < 1.8: print(' ', f, '- je kratsi nez 2 vteriny, vynechavam'); bad += 1; continue
        n = min(4, max(1, int(sec // SEC))); why = ''
        for i in range(n):
            t0 = i * SEC if sec >= SEC else 0; ims = [v.frame(p, min(sec - .1, t0 + k * min(sec, SEC) / 4 + .05), (960, 960)) for k in range(5)]
            if any(v.has_person(x) for x in ims): why = 'je na nem clovek'; continue
            if any(kontrola.bad_picture(x) for x in ims): why = 'neproslo kontrolou obsahu'; continue
            w, h = (640, 384) if ims[0].width >= ims[0].height else (384, 640); c = '%s_%d.mp4' % (''.join(x if x.isalnum() else '_' for x in os.path.splitext(f)[0])[:40], i + 1); q = os.path.join(OUT, c)
            # a shorter video keeps its speed, the last picture is held
            subprocess.run([FF, '-v', 'error', '-y', '-ss', '%.3f' % t0, '-i', p, '-an', '-vf', 'fps=%d,scale=%d:%d:force_original_aspect_ratio=increase:flags=lanczos,crop=%d:%d,tpad=stop_mode=clone:stop_duration=6' % (FPS, w, h, w, h), '-frames:v', str(N), '-c:v', 'libx264', '-crf', '12', '-pix_fmt', 'yuv420p', q], check=True)
            R.append((c, old.get(c, '')))
        if why: print(' ', f, '- cast vynechana:', why); bad += 1
        else: print(' ', f, '- v poradku,', n, 'x klip')
    with open(LIST, 'w', newline='', encoding='utf-8-sig') as g: w = csv.writer(g, delimiter=';'); w.writerow(('soubor', 'popis')); w.writerows(R)
    print('\n Hotovo: %d klipu, %d videi s vynechanou casti.\n Ted otevri popisy.csv a ke kazdemu klipu napis, co se na nem deje,\n treba: "Seda screenova roleta sjizdi po pergole dolu, kamera stoji." Pak spust 2_UCENI.' % (len(R), bad))
if __name__ == '__main__': main()
