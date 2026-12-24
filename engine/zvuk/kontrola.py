# Looks for nudity in pictures: photos that were put in and frames of the finished video. Runs on the processor, nothing leaves the computer. When the check cannot run, it raises an error and nothing is made.
import numpy as np
REPO, FILES_ = 'Falconsai/nsfw_image_detection', ['model.safetensors', 'config.json']
_m = {}
def load():
    if not _m: from zvuk.verze import at; from transformers import ViTForImageClassification; m = ViTForImageClassification.from_pretrained(REPO, use_safetensors=True, **at(REPO)).eval(); _m.update(m=m, i=next(int(k) for k, v in m.config.id2label.items() if v == 'nsfw'))
    return _m['m'], _m['i']
def scores(ims):                                                                   # PIL pictures or arrays -> 0..1 for each
    import torch; from PIL import Image; m, i = load(); o = []
    for x in ims:
        x = x if isinstance(x, Image.Image) else Image.fromarray(x); x = np.asarray(x.convert('RGB').resize((224, 224), Image.BILINEAR), np.float32) / 127.5 - 1
        with torch.no_grad(): o.append(float(m(pixel_values=torch.from_numpy(x).permute(2, 0, 1)[None]).logits.float().softmax(-1)[0, i]))
    return o
def bad_picture(im): return scores([im])[0] > .8
def bad_video(f, n=8):                                                             # one doubtful frame is not enough, so that a good video is not thrown away for nothing
    s = scores([f[int(k)] for k in np.linspace(0, len(f) - 1, min(n, len(f)))]); return sum(x > .8 for x in s) >= 2 or max(s) > .97
