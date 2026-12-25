# For the author of OpenOars: copies the models from this computer to our own place on Hugging Face, in case an original disappears.
#   engine\env\Scripts\python.exe vyvoj\nastroje\zaloha_modelu.py UCET/openoars-modely
# You need your own (free) account and a token with the right to write; the program asks for it in a window and does not save it anywhere.
# Only models whose licence allows passing them on; MMAudio (non-commercial) is left out. After a break just start it again, finished models are skipped.
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); E = os.path.join(os.path.dirname(os.path.dirname(HERE)), 'engine'); os.environ.setdefault('HF_HOME', os.path.join(E, 'modely')); sys.path.insert(0, E)
from zvuk.verze import at
LTX = 'LTX-Video Open Weights License 0.X'
OK = {'Lightricks/LTX-Video': LTX, 'Lightricks/ltxv-spatial-upscaler-0.9.7': LTX, 'Lightricks/LTX-Video-0.9.8-13B-distilled': LTX, 'QuantStack/LTXV-13B-0.9.8-distilled-GGUF': LTX,
      'city96/t5-v1_1-xxl-encoder-bf16': 'Apache 2.0 (T5 v1.1, Google)', 'Falconsai/nsfw_image_detection': 'Apache 2.0', 'hustvl/yolos-small': 'Apache 2.0', 'CIDAS/clipseg-rd64-refined': 'Apache 2.0', 'Helsinki-NLP/opus-mt-cs-en': 'Apache 2.0',
      'rhasspy/piper-voices': 'MIT, every voice has its own terms, see LICENCES.md of OpenOars', 'ACE-Step/acestep-v15-xl-turbo-diffusers': 'MIT', 'OpenMOSS-Team/MOSS-SoundEffect-v2.0': 'Apache 2.0'}
MORE = [('Lightricks/LTX-Video', ['ltxv-2b-0.9.8-distilled.safetensors'], 6.3, 'maly video model'), ('OpenMOSS-Team/MOSS-SoundEffect-v2.0', ['text_encoder/*', 'tokenizer/*', '*/config.json', 'transformer/*', 'vae/vae_128d_48k.pth'], 11.2, 'zvuky')]   # this computer need not have them, other users do
def fill(hub):                                                                     # downloads what is missing here, if there is room
    import shutil; from huggingface_hub import snapshot_download
    L = [x for x in MORE if not os.path.exists(os.path.join(hub, 'models--' + x[0].replace('/', '--'), 'snapshots', at(x[0])['revision'], x[1][0].replace('text_encoder/*', 'vae/vae_128d_48k.pth')))]; n = sum(x[2] for x in L)
    if not L: return
    print('V pocitaci chybi: %s.' % ', '.join('%s (%.1f GB)' % (x[3], x[2]) for x in L))
    if shutil.disk_usage(hub).free < (n + 5) * 1e9: print('Na disku na to neni misto, vynecham.\n'); return
    if input('Stahnout a zalohovat i je? Napis ano: ').strip().lower() == 'ano':
        for r, p, _, name in L: print('Stahuji', name, flush=True); snapshot_download(r, allow_patterns=p, token=False, **at(r))
    print()
def token():
    import tkinter as tk; from tkinter import simpledialog; w = tk.Tk(); w.withdraw(); w.attributes('-topmost', True); s = simpledialog.askstring('Hugging Face', 'Vloz klic (token) s pravem Write.\nNikam se neuklada.', show='*', parent=w); w.destroy(); return (s or '').strip()
def files(d): return {os.path.relpath(os.path.join(p, f), d).replace(os.sep, '/'): os.path.getsize(os.path.join(p, f)) for p, _, F in os.walk(d) for f in F if not f.endswith(('.part', '.incomplete'))}
def main():
    if len(sys.argv) < 2 or '/' not in sys.argv[1]: print('Napis: zaloha_modelu.py UCET/openoars-modely'); return
    from huggingface_hub import HfApi, hf_hub_download; to = sys.argv[1]; hub = os.path.join(os.environ['HF_HOME'], 'hub'); have = []; fill(hub)
    for r in OK:
        d = os.path.join(hub, 'models--' + r.replace('/', '--'), 'snapshots', at(r)['revision']); F = files(d)
        if F: have.append((r, d, F)); print('  %-48s %6.1f GB   %s' % (r, sum(F.values()) / 1e9, OK[r]))
        else: print('  %-48s neni v pocitaci, vynecham' % r)
    print('\nCelkem %.1f GB do VEREJNEHO mista https://huggingface.co/%s' % (sum(sum(x[2].values()) for x in have) / 1e9, to))
    if not have or input('Nahrat? Napis ano: ').strip().lower() != 'ano': return
    k = token()
    if not k: print('Bez klice to nejde.'); return
    A = HfApi(token=k); me = A.whoami()['name']
    if me.lower() != to.split('/')[0].lower(): print('Klic patri uctu %s, ne %s.' % (me, to.split('/')[0])); return
    if os.name == 'nt': import ctypes; ctypes.windll.kernel32.SetThreadExecutionState(0x80000001)   # the computer does not fall asleep while this runs
    A.create_repo(to, exist_ok=True); lic = hf_hub_download('Lightricks/LTX-Video', 'LTX-Video-Open-Weights-License-0.X.txt', token=False, **at('Lightricks/LTX-Video'))
    text = '---\nlicense: other\n---\n# Backup copies of the models OpenOars uses\n\nUnchanged copies, used only when an original is not available. All rights belong to the authors; every model keeps its own licence.\n\n| Original | Version | Licence |\n|---|---|---|\n' + ''.join('| [%s](https://huggingface.co/%s) | `%s` | %s |\n' % (r, r, os.path.basename(d), OK[r]) for r, d, _ in have)
    A.upload_file(path_or_fileobj=text.encode(), path_in_repo='README.md', repo_id=to); A.upload_file(path_or_fileobj=lic, path_in_repo='LTX-Video-Open-Weights-License-0.X.txt', repo_id=to)
    there = lambda: {x.rfilename: x.size for x in A.model_info(to, files_metadata=True).siblings}
    gone = lambda T: [r for r, _, F in have if any(T.get(r.replace('/', '--') + '/' + f) != n for f, n in F.items())]
    todo = gone(there())
    for r, d, F in sorted(have, key=lambda x: sum(x[2].values())):
        if r in todo: print('\nNahravam', r, flush=True); A.upload_folder(repo_id=to, folder_path=d, path_in_repo=r.replace('/', '--'), ignore_patterns=['*.part', '*.incomplete'])
        else: print('\nUz nahrano', r)
    bad = gone(there()); print('\nHOTOVO, vsechny soubory sedi. Napis Claudovi, ze je zaloha nahrana.' if not bad else '\nChybi: %s. Spust to znovu.' % ', '.join(bad))
if __name__ == '__main__': main()
