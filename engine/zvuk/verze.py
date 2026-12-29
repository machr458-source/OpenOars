# Exact versions of all models. Everybody downloads the same files we tried; a change or a mistake of their authors cannot break the program.
import os
PIN = {
    'city96/t5-v1_1-xxl-encoder-bf16': '1b9c856aadb864af93c1dcdc226c2774fa67bc86',
    'Lightricks/LTX-Video': '8984fa25007f376c1a299016d0957a37a2f797bb',
    'Lightricks/ltxv-spatial-upscaler-0.9.7': 'c96c168c2bd8bbc82c9fe8259e5f89f8b2ea293f',
    'Falconsai/nsfw_image_detection': '96cb0d0342c7afb80cab76ecc58b265fa44da256',
    'QuantStack/LTXV-13B-0.9.8-distilled-GGUF': '78b86e5a8fb04a3867296a35b83bf1d5c62927c4',
    'QuantStack/LTXV-13B-0.9.8-dev-GGUF': '7b0f558e220ac307d5e6ecae48b8529f32644d4e',
    'Lightricks/LTX-Video-0.9.8-13B-distilled': '7c64400e1861cc0d7b98d570a1926d5408ec60cd',
    'ACE-Step/acestep-v15-xl-turbo-diffusers': '200ba991ae448051e14b0183157e35c2d27c9fb0',
    'OpenMOSS-Team/MOSS-SoundEffect-v2.0': '517659da401f2702565ddafda9379efc7ccfc6ab',
    'OpenMOSS-Team/MOSS-TTS-Local-Transformer-v1.5': 'd6c6076c164060c822fbc6ef9fce409cb5f99cc6',
    'OpenMOSS-Team/MOSS-Audio-Tokenizer-v2': 'f6e20e543b33d2c252a7ef71bdf8aa71e5ff9169',
    'black-forest-labs/FLUX.2-klein-4B': 'e7b7dc27f91deacad38e78976d1f2b499d76a294',
    'unsloth/FLUX.2-klein-4B-GGUF': 'a09d5bb51ac4000ccd9643d10e9db3ed14200508',
    'Qwen/Qwen3-4B-GGUF': 'bc640142c66e1fdd12af0bd68f40445458f3869b',
    'Kijai/MMAudio_safetensors': '5984623e6b436818c6ff287ef6eec93e3e05aa3f',
    'openai/clip-vit-large-patch14': '32bd64288804d66eefd0ccbe215aa642df71cc41',
    'nvidia/bigvgan_v2_44khz_128band_512x': '95a9d1dcb12906c03edd938d77b9333d6ded7dfb',
    'hustvl/yolos-small': '3d8f7130d3ce4907cb206fe1c8485dc8fe8703de',
    'rhasspy/piper-voices': '6f75de497640247e030d7607ac2a5fe335b6f8e9',
    'Helsinki-NLP/opus-mt-cs-en': '8e6900031545fd8e7f80f5000da8a282bc93044a',
    'Helsinki-NLP/opus-mt-de-en': '6f6b23ef5ef8a586414ad9d2b7dda64ca5352935',
    'Helsinki-NLP/opus-mt-pl-en': '188c2f2da1065ae1a36ea08466652405fd56e186',
    'Helsinki-NLP/opus-mt-es-en': 'd7a4e7e03d08f8aa6ed2948f8f52d0285bed7cce',
    'Helsinki-NLP/opus-mt-fr-en': 'c4aed37b318c763fd177aa449b44e3b783cc6c02',
    'Helsinki-NLP/opus-mt-sk-en': '2a2c855e3df8443d863f046ab41b16d7221b918e',
    'Qwen/Qwen3.5-2B': '15852e8c16360a2fea060d615a32b45270f8a8fc',
    'CIDAS/clipseg-rd64-refined': '999e0328d9e10b484360c477313983f9afdd7050',
    'opencv/face_detection_yunet': '3cc26e7f1014a5ee5d74a42acee58bafc9d0a310',
    'opencv/face_recognition_sface': '3d7082438a6e4551e840c9b2bb60b71e8da4b524',
}
REC = [('OpenMOSS-Team/MOSS-TTS-Local-Transformer-v1.5', ['config.json', 'model.safetensors', 'tokenizer.json']), ('OpenMOSS-Team/MOSS-Audio-Tokenizer-v2', ['config.json', 'model-00002-of-00003.safetensors', 'model-00003-of-00003.safetensors'])]   # natural speech (hlas.py): only the files that speak
MIRROR = 'Machr458/openoars-modely'                                                # our own copy on Hugging Face ("name/repository", made by vyvoj/nastroje/zaloha_modelu.py); used only when the original is gone
def at(repo, ref='main'):                                                          # -> {'revision': ...} for every loading; what is already on the disk stays, even if it is another version
    f = os.path.join(os.environ.get('HF_HOME', ''), 'hub', 'models--' + repo.replace('/', '--'), 'refs', *ref.split('/'))
    try: s = open(f).read().strip()
    except OSError: s = ''
    return {'revision': s or PIN[repo]}
