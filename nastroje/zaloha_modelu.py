# For the author of OpenOars: copies the models from this computer to our own place on Hugging Face, in case an original disappears.
#   engine\env\Scripts\python.exe nastroje\zaloha_modelu.py UCET/openoars-modely
# You need your own (free) account and a token with the right to write; the program asks for it, it is not saved in this folder.
# Only models whose licence allows passing them on. MMAudio (non-commercial) and the voices with their own terms are left out.
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); E = os.path.join(os.path.dirname(HERE), 'engine'); os.environ.setdefault('HF_HOME', os.path.join(E, 'modely')); sys.path.insert(0, E)
from zvuk.verze import at
OK = {'Lightricks/LTX-Video': 'LTX-Video Open Weights License 0.X', 'Lightricks/ltxv-spatial-upscaler-0.9.7': 'LTX-Video Open Weights License 0.X', 'Lightricks/LTX-Video-0.9.8-13B-distilled': 'LTX-Video Open Weights License 0.X', 'QuantStack/LTXV-13B-0.9.8-distilled-GGUF': 'LTX-Video Open Weights License 0.X',
      'city96/t5-v1_1-xxl-encoder-bf16': 'Apache 2.0 (T5 v1.1, Google)', 'Falconsai/nsfw_image_detection': 'Apache 2.0', 'ACE-Step/acestep-v15-xl-turbo-diffusers': 'MIT', 'OpenMOSS-Team/MOSS-SoundEffect-v2.0': 'Apache 2.0'}
def main():
    if len(sys.argv) < 2 or '/' not in sys.argv[1]: print('Napis: zaloha_modelu.py UCET/openoars-modely'); return
    from huggingface_hub import HfApi, login, hf_hub_download; to = sys.argv[1]; hub = os.path.join(os.environ['HF_HOME'], 'hub'); have = []
    for r in OK:
        d = os.path.join(hub, 'models--' + r.replace('/', '--'), 'snapshots', at(r)['revision'])
        if os.path.isdir(d): n = sum(os.path.getsize(os.path.join(p, f)) for p, _, F in os.walk(d) for f in F); have.append((r, d, n)); print('  %-48s %6.1f GB   %s' % (r, n / 1e9, OK[r]))
        else: print('  %-48s neni v pocitaci, vynecham' % r)
    print('\nCelkem %.1f GB do VEREJNEHO mista %s.' % (sum(x[2] for x in have) / 1e9, to))
    if not have or input('Nahrat? Napis ano: ').strip().lower() != 'ano': return
    login(); A = HfApi(); A.create_repo(to, exist_ok=True); lic = hf_hub_download('Lightricks/LTX-Video', 'LTX-Video-Open-Weights-License-0.X.txt', **at('Lightricks/LTX-Video'))
    text = '# Backup copies of the models OpenOars uses\n\nUnchanged copies, used only when an original is not available. All rights belong to the authors.\n\n| Original | Version | Licence |\n|---|---|---|\n' + ''.join('| [%s](https://huggingface.co/%s) | `%s` | %s |\n' % (r, r, os.path.basename(d), OK[r]) for r, d, _ in have)
    A.upload_file(path_or_fileobj=text.encode(), path_in_repo='README.md', repo_id=to); A.upload_file(path_or_fileobj=lic, path_in_repo='LTX-Video-Open-Weights-License-0.X.txt', repo_id=to)
    for r, d, n in have: print('Nahravam', r); A.upload_folder(repo_id=to, folder_path=d, path_in_repo=r.replace('/', '--'), ignore_patterns=['*.part', '*.incomplete'])
    print('\nHotovo. Ted napis "%s" do engine/zvuk/verze.py k MIRROR.' % to)
if __name__ == '__main__': main()
