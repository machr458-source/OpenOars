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
# --- 8 bits: big tables are kept as whole numbers -127..127 and one scale for every 32 of them, so the file is about half. In the computer they are bf16 again, so nothing else changes. ---
def _opened(path):
    with open(path, 'rb') as f: n = struct.unpack('<Q', f.read(8))[0]; return n, json.loads(f.read(n))
def pack(w):                                                                       # a table -> (whole numbers, scales)
    import torch; r, c = w.shape; b = -(-c // 32); x = torch.nn.functional.pad(w.float(), (0, b * 32 - c)).view(r, b, 32); s = (x.abs().amax(-1) / 127).to(torch.bfloat16); y = s.float(); y[y == 0] = 1
    return (x / y[..., None]).round().clamp(-127, 127).to(torch.int8).view(r, -1)[:, :c].contiguous(), s
def unpack(q, s):
    import torch; r, c = q.shape; b = s.shape[1]; return (torch.nn.functional.pad(q, (0, b * 32 - c)).view(r, b, 32) * s.float()[..., None]).view(r, -1)[:, :c].to(torch.bfloat16)
def eight(path, out, drop=()):                                                     # safetensors -> a copy in 8 bits; the original stays -> size of the copy
    import torch; from safetensors import safe_open
    if os.path.exists(out): return os.path.getsize(out)
    n, h = _opened(path); h.pop('__metadata__', None); H, at, big = {}, 0, lambda v: v['dtype'] in ('F32', 'BF16', 'F16') and len(v['shape']) == 2 and v['shape'][1] >= 256 and v['shape'][0] >= 64; size = lambda t, z: z * dict(I8=1, BF16=2)[t]
    def add(k, t, shape): nonlocal at; z = 1; [z := z * d for d in shape]; H[k] = dict(dtype=t, shape=list(shape), data_offsets=[at, at + size(t, z)]); at += size(t, z)
    K = [k for k in sorted(h, key=lambda k: h[k]['data_offsets'][0]) if not (drop and k.startswith(tuple(drop)))]
    for k in K:
        v = h[k]; d = v['shape']
        if big(v): add(k, 'I8', d); add(k + '#s', 'BF16', (d[0], -(-d[1] // 32)))
        elif v['dtype'] in ('F32', 'BF16', 'F16'): add(k, 'BF16', d)
        else: s = v['data_offsets']; H[k] = dict(v, data_offsets=[at, at + s[1] - s[0]]); at += s[1] - s[0]
    if shutil.disk_usage(os.path.dirname(out)).free < at + 1e9: raise OSError('not enough room on the disk')
    j = json.dumps(dict(H, __metadata__=dict(openoars='q8', format='pt'))).encode(); j += b' ' * (-len(j) % 8); raw = lambda t: t.contiguous().view(-1).view(torch.uint8).numpy().tobytes()
    with safe_open(path, 'pt') as z, open(out + '.x', 'wb') as o:
        o.write(struct.pack('<Q', len(j)) + j)
        for k in K:
            w = z.get_tensor(k)
            for t in (pack(w) if big(h[k]) else (w.to(torch.bfloat16) if h[k]['dtype'] in ('F32', 'BF16', 'F16') else w,)): o.write(raw(t))
    os.replace(out + '.x', out); return os.path.getsize(out)
class Open:                                                                        # a safetensors file, packed or not, read by names one after another
    def __init__(s, path, q8=None):
        from safetensors import safe_open; q8 = os.environ.get('OO_Q8') if q8 is None else q8
        if q8 and not packed(path): eight(path, path + '.q8'); path += '.q8'                            # shortcut: a trial next to the original; after the owner says yes the packed file takes its place
        s.z = safe_open(path, 'pt'); s.names = set(s.z.keys())
    def __enter__(s): return s
    def __exit__(s, *x): s.z.__exit__(*x)
    def keys(s): return [k for k in s.names if not k.endswith('#s')]
    def get_tensor(s, k): t = s.z.get_tensor(k); return unpack(t, s.z.get_tensor(k + '#s')) if k + '#s' in s.names else t
def on(path): return bool(os.environ.get('OO_Q8')) or packed(path)
def packed(path): h = _opened(path)[1].get('__metadata__') or {}; return h.get('openoars') == 'q8'
def filled(make, files, dtype, q8=None):                                           # make() -> an empty model; its numbers come straight from the files, so the memory is not needed twice
    from accelerate import init_empty_weights; from accelerate.utils import set_module_tensor_to_device as put
    import torch; was = torch.get_default_dtype(); torch.set_default_dtype(dtype)    # the same as from_pretrained does, so that nothing stays in 32 bits
    try:
        with init_empty_weights(include_buffers=False): m = make()
    finally: torch.set_default_dtype(was)
    names = set(dict(m.named_parameters())) | set(m.state_dict()); left = set(m.state_dict())
    for f in files:
        with Open(f, q8) as z:
            for k in z.keys():
                n = k if k in names else k.split('.', 1)[-1]
                if n not in names and k.startswith('lm_head.'): continue             # the part that writes words is not needed
                assert n in names, k; t = z.get_tensor(k); put(m, n, 'cpu', value=t, dtype=dtype if t.is_floating_point() else None); left.discard(n)
    getattr(m, 'tie_weights', lambda: None)(); left = [k for k in left if dict(m.named_parameters()).get(k) is None or m.get_parameter(k).is_meta]; assert not left, left[:5]; return m.eval()
