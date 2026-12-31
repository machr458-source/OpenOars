# Sharper enlargement to Full HD and 4K: Real-ESRGAN realesr-general-x4v3 (Xintao Wang, BSD 3-Clause), a model of 5 MB downloaded once from its authors.
import os, hashlib, subprocess, urllib.request
import numpy as np, torch, torch.nn as nn, torch.nn.functional as F
URL = 'https://github.com/xinntao/Real-ESRGAN/releases/download/v0.2.5.0/realesr-general-x4v3.pth'; SHA = '8dc7edb9ac80ccdc30c3a5dca6616509367f05fbc184ad95b731f05bece96292'; _m = {}
class Net(nn.Module):
    def __init__(s, nf=64, n=32):
        super().__init__(); s.body = nn.ModuleList([nn.Conv2d(3, nf, 3, 1, 1), nn.PReLU(nf)])
        for _ in range(n): s.body += [nn.Conv2d(nf, nf, 3, 1, 1), nn.PReLU(nf)]
        s.body.append(nn.Conv2d(nf, 48, 3, 1, 1))
    def forward(s, x):
        o = x
        for m in s.body: o = m(o)
        return F.pixel_shuffle(o, 4) + F.interpolate(x, scale_factor=4, mode='nearest')
def load(folder):                                                                  # the file is used only when it is exactly the one of the authors
    if 'net' in _m: return _m['net']
    p = os.path.join(folder, 'realesr-general-x4v3.pth'); good = lambda: os.path.exists(p) and hashlib.sha256(open(p, 'rb').read()).hexdigest() == SHA
    if not good():
        os.makedirs(folder, exist_ok=True); d = urllib.request.urlopen(urllib.request.Request(URL, headers={'User-Agent': 'openoars'}), timeout=30).read(20 << 20); open(p + '.part', 'wb').write(d); os.replace(p + '.part', p)
        if not good(): os.remove(p); raise ValueError('damaged download')
    n = Net(); n.load_state_dict(torch.load(p, map_location='cpu', weights_only=True)['params']); _m['net'] = n.eval(); return _m['net']
def still(im, size, folder, dev):                                                  # one picture (PIL) to Full HD or 4K the same way as a video, without the grain
    from PIL import Image, ImageOps; net = load(folder).to(dev).float(); x = torch.from_numpy(np.asarray(im.convert('RGB')).copy()).to(dev).permute(2, 0, 1)[None].float() / 255
    with torch.inference_mode(): y = net(x).clamp(0, 1)
    net.to('cpu'); return ImageOps.fit(Image.fromarray((y[0].permute(1, 2, 0).cpu().numpy() * 255 + .5).astype(np.uint8)), size, Image.LANCZOS)
def codec(ff):                                                                     # the card saves the file much faster than the processor, when it can
    if 'nv' not in _m: _m['nv'] = subprocess.run([ff, '-v', 'error', '-f', 'lavfi', '-i', 'color=s=640x360:d=0.2', '-c:v', 'h264_nvenc', '-f', 'null', '-'], capture_output=True, stdin=subprocess.DEVNULL, creationflags=0x08000000 if os.name == 'nt' else 0).returncode == 0
    return ['-c:v', 'h264_nvenc', '-preset', 'p6', '-tune', 'hq', '-rc', 'vbr', '-cq', '17', '-b:v', '0', '-spatial-aq', '1'] if _m['nv'] else ['-c:v', 'libx264', '-preset', 'veryfast', '-crf', '16']
def crisp(x, much=.35):                                                            # sharpening from AMD FidelityFX FSR 1 (RCAS, MIT): never brighter or darker than the neighbours allow, so there are no halos around edges
    p = F.pad(x, (1, 1, 1, 1), mode='replicate'); a, b, c, d = p[:, :, :-2, 1:-1], p[:, :, 1:-1, :-2], p[:, :, 1:-1, 2:], p[:, :, 2:, 1:-1]; lo, hi = torch.minimum(torch.minimum(a, b), torch.minimum(c, d)), torch.maximum(torch.maximum(a, b), torch.maximum(c, d))
    w = torch.maximum(-torch.minimum(lo, x) / (4 * hi + 1e-4), (1 - torch.maximum(hi, x)) / (4 * lo - 4 - 1e-4)).amax(1, keepdim=True).clamp(-.1875, 0) * much; return ((a + b + c + d) * w + x) / (4 * w + 1)
def film(src, dst, size, folder, dev, sign, tell=lambda a: None):                  # src -> dst in the given size; sign = puts the invisible mark into a finished picture
    import imageio_ffmpeg; ff = imageio_ffmpeg.get_ffmpeg_exe(); net = load(folder).to(dev); half = dev == 'cuda'; net = net.half() if half else net.float()
    r = imageio_ffmpeg.read_frames(src); q = next(r); w, h = q['size']; W, H = size; k = max(W / w, H / h); a, b = round(w * k / 2) * 2, round(h * k / 2) * 2; total = max(1, int(q['duration'] * q['fps'])); g = torch.Generator(dev).manual_seed(1); n = 0
    o = subprocess.Popen([ff, '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', '%dx%d' % (W, H), '-r', '%.6g' % q['fps'], '-i', '-', *codec(ff), '-pix_fmt', 'yuv420p', dst], stdin=subprocess.PIPE, stderr=subprocess.PIPE, creationflags=0x08000000 if os.name == 'nt' else 0)
    try:
        with torch.inference_mode():
            for f in r:
                x = torch.from_numpy(np.frombuffer(f, np.uint8).reshape(1, h, w, 3).copy()).to(dev).permute(0, 3, 1, 2).float() / 255; same = k <= 1.01; s = x if same else F.interpolate(x, size=(h // 2, w // 2), mode='area'); y = net(s.half() if half else s).float()
                y = F.interpolate(y, size=(b, a), mode='area' if b <= y.shape[2] else 'bicubic'); y = .7 * y + .3 * F.interpolate(x, size=(b, a), mode='bicubic', align_corners=False)
                if same: y = crisp(y.clamp(0, 1))                                  # the size stays: four times larger and back again makes the edges smooth
                y = y + F.interpolate(torch.randn(1, 1, h, w, device=dev, generator=g), size=(b, a), mode='bilinear') * .012   # fine grain, otherwise plain places look like plastic
                y = y[:, :, (b - H) // 2:(b - H) // 2 + H, (a - W) // 2:(a - W) // 2 + W]; o.stdin.write(sign((y.clamp(0, 1) * 255 + .5).byte()[0].permute(1, 2, 0).cpu().numpy()).tobytes()); n += 1; n % 10 or tell(min(1, n / total))
        o.stdin.close(); e = o.stderr.read()
        if o.wait(): raise RuntimeError(e.decode('utf-8', 'replace')[-300:])
    except BaseException: o.kill(); raise
    finally: r.close(); net.to('cpu')
