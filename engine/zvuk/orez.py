# Makes downloaded models smaller on the disk without any change of what they compute: parts this program never uses go away, and numbers that are rounded to 16 bits at every loading anyway are kept in 16 bits.
# Done once, at the first use, in the place of the original file (the download looks only whether the file exists).
import os, json, struct, shutil
def small(path, drop=(), half=lambda name, shape: False):                          # safetensors; drop = beginnings of names; half(name, shape) = may this F32 tensor be stored as BF16? -> bytes saved
    import torch; from safetensors import safe_open; path = os.path.realpath(path); x = path + '.x'; was = os.path.getsize(path)
    try:
        with open(path, 'rb') as f: n = struct.unpack('<Q', f.read(8))[0]; h = json.loads(f.read(n))
        if (h.pop('__metadata__', None) or {}).get('openoars'): return 0
        H, at = {}, 0
        for k, v in sorted(h.items(), key=lambda i: i[1]['data_offsets'][0]):
            if k.startswith(tuple(drop)): continue
            s = v['data_offsets'][1] - v['data_offsets'][0]; b = v['dtype'] == 'F32' and half(k, v['shape']); s = s // 2 if b else s; H[k] = dict(dtype='BF16' if b else v['dtype'], shape=v['shape'], data_offsets=[at, at + s]); at += s
        if at > .97 * was or shutil.disk_usage(os.path.dirname(path)).free < at + 1e9: return 0
        j = json.dumps(dict(H, __metadata__=dict(openoars='orez', format='pt'))).encode(); j += b' ' * (-len(j) % 8)
        with open(path, 'rb') as f, open(x, 'wb') as o:
            o.write(struct.pack('<Q', len(j)) + j)
            for k, v in H.items():
                a, b = h[k]['data_offsets']; f.seek(8 + n + a)
                if v['dtype'] == h[k]['dtype']: shutil.copyfileobj(_Piece(f, b - a), o, 1 << 24)
                else: o.write(torch.frombuffer(bytearray(f.read(b - a)), dtype=torch.float32).to(torch.bfloat16).view(torch.uint8).numpy().tobytes())
        with safe_open(x, 'pt') as z: assert set(z.keys()) == set(H)
        os.replace(x, path); return was - os.path.getsize(path)
    except Exception as ex: print('  orez se nepovedl, model zustava cely:', repr(ex)[:200], flush=True); os.path.exists(x) and os.remove(x); return 0
class _Piece:                                                                      # the next n bytes of a file
    def __init__(s, f, n): s.f, s.n = f, n
    def read(s, k=-1): b = s.f.read(min(k, s.n) if k > 0 else s.n); s.n -= len(b); return b
def small_pth(path, drop):                                                         # the same for a file of torch with {'state_dict': ...}: only the unused parts go
    import torch; path = os.path.realpath(path); x = path + '.x'; was = os.path.getsize(path)
    try:
        w = torch.load(path, map_location='cpu', weights_only=True, mmap=True); s = w['state_dict']; keep = {k: v for k, v in s.items() if not k.startswith(tuple(drop))}
        if len(keep) == len(s) or shutil.disk_usage(os.path.dirname(path)).free < was + 1e9: return 0
        torch.save(dict(w, state_dict={k: v.clone() for k, v in keep.items()}), x); del w, s, keep; import gc; gc.collect(); os.replace(x, path); return was - os.path.getsize(path)
    except Exception as ex: print('  orez se nepovedl, model zustava cely:', repr(ex)[:200], flush=True); os.path.exists(x) and os.remove(x); return 0
def told(n): n and print('  model je na disku o %.1f GB mensi' % (n / 1e9), flush=True)
