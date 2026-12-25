# A page for a person to mark pictures the model spoiled (five legs, melted faces). Only the bad ones are clicked, the rest of a seen page counts as good.
#   python oznac.py [--jen-obrazky] [--mobil]      --mobil = also from a phone on the same Wi-Fi, the address holds a secret code
# Marks go at once to data_rozhodci_13b/oznaceno.json: {picture: 1 = spoiled, 0 = good}. A check that knows a spoiled picture will be taught on them.
import os, sys, json, random, secrets, threading, webbrowser
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE); sys.path[:0] = [HERE, os.path.join(ROOT, 'engine')]
D = os.path.join(HERE, 'data_rozhodci_13b'); F = lambda n: os.path.join(D, n); OUT = 'oznaceno.json'; ON = 12
PAGE = '''<!doctype html><html lang="cs"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Označ zmetky</title><style>
body{margin:0;background:#0b111b;color:#e8eef6;font:17px system-ui}header,footer{padding:12px 16px;display:flex;gap:12px;align-items:center;flex-wrap:wrap}h1{font-size:20px;margin:0}small{color:#a9b6c8}
main{display:grid;gap:8px;padding:0 16px;grid-template-columns:repeat(auto-fill,minmax(min(100%,330px),1fr))}main button{padding:0;border:4px solid #0b111b;background:none;border-radius:8px;position:relative;cursor:pointer}main img{width:100%;display:block;border-radius:4px}
main button[aria-pressed=true]{border-color:#ff5d5d}main button[aria-pressed=true]::after{content:"✕ zmetek";position:absolute;left:8px;top:8px;background:#c62828;color:#fff;padding:4px 10px;border-radius:6px;font-size:16px}button:focus-visible{outline:3px solid #7fcdf5}
footer{position:sticky;bottom:0;background:#141d2c;margin-top:12px}footer button{font:inherit;padding:12px 22px;border:0;border-radius:8px;background:#24324a;color:#fff;cursor:pointer}#n{background:#37b6f6;color:#06121f;font-weight:700;margin-left:auto}</style>
<header><h1>Klikni jen na zmetky</h1><small>Divné nohy, dvě hlavy, rozteklé nebo nesmyslné věci. Dobré nech být. Uříznuté okrajem není zmetek.</small></header><main id="m"></main><footer><button id="b">Zpět</button><span id="s" role="status"></span><button id="n">Další</button></footer><script>
let L=[],R={},p=0,N=__N__;const m=document.getElementById('m'),s=document.getElementById('s');
function show(){m.replaceChildren(...L.slice(p*N,p*N+N).map(n=>{const b=document.createElement('button'),i=new Image();i.src='o/'+n;i.alt='obrázek';b.append(i);b.setAttribute('aria-pressed',R[n]===1);b.onclick=()=>{R[n]=R[n]===1?0:1;b.setAttribute('aria-pressed',R[n]===1);say()};return b}));say();scrollTo(0,0)}
function say(){
const P=Math.ceil(L.length/N);s.textContent=p<P?'Strana '+(p+1)+' z '+P+', označeno zmetků: '+Object.values(R).filter(x=>x).length:'Hotovo, díky! Okno můžeš zavřít.';document.getElementById('n').hidden=p>=P}
document.getElementById('n').onclick=async()=>{const o={};L.slice(p*N,p*N+N).forEach(n=>o[n]=R[n]=R[n]===1?1:0);try{const r=await fetch('uloz',{method:'POST',body:JSON.stringify(o)});if(!r.ok)throw 0;p++;show()}catch(e){s.textContent='Neuložilo se. Je okno programu ještě otevřené?'}};
document.getElementById('b').onclick=()=>{if(p)p--;show()};fetch('seznam').then(r=>r.json()).then(d=>{L=d.L;R=d.R;p=Math.floor(L.findIndex(n=>!(n in R))/N);if(p<0)p=Math.ceil(L.length/N);show()})</script></html>'''.replace('__N__', str(ON))
def names(ext): return [n for n in os.listdir(D) if n[0] == 'u' and n.endswith(ext)]
def pictures():                                                                    # what the test drew and nobody has made a picture of yet
    todo = sorted(n for n in names('.lat') if not os.path.exists(F(n + '.jpg')))
    if not todo: return
    import torch, numpy as np; from PIL import Image; from safetensors.torch import load_file; from diffusers import AutoencoderKLLTXVideo as VM, LTXConditionPipeline as Q; from zvuk.verze import at; import rozhodci as Z
    BIG = 'Lightricks/LTX-Video-0.9.8-13B-distilled'; print(' Delam obrazky:', len(todo)); V = VM.from_pretrained(BIG, subfolder='vae', torch_dtype=torch.bfloat16, **at(BIG)).eval().to('cuda' if torch.cuda.is_available() else 'cpu')
    for i, n in enumerate(todo):
        y = load_file(F(n))['x'].reshape(1, 1, Z.H // 32, Z.W // 32, 128).permute(0, 4, 1, 2, 3).to(V.device)
        with torch.no_grad(): y = Q._denormalize_latents(y, V.latents_mean, V.latents_std, V.config.scaling_factor).to(V.dtype); g = V.decode(y, torch.tensor([.05], device=V.device, dtype=V.dtype) if V.config.timestep_conditioning else None, return_dict=False)[0]
        Image.fromarray(((g[0, :, 0].float().cpu().permute(1, 2, 0).numpy() + 1) * 127.5).clip(0, 255).astype(np.uint8)).save(F(n) + '.x', 'JPEG', quality=88); os.replace(F(n) + '.x', F(n) + '.jpg'); i % 50 == 49 and print('  ', i + 1, 'z', len(todo), flush=True)
def read():
    try: return json.load(open(F(OUT), encoding='utf-8'))
    except (OSError, ValueError): return {}
def serve(phone=False, port=47832):
    from http.server import ThreadingHTTPServer, BaseHTTPRequestHandler; key = secrets.token_urlsafe(9); L = sorted(names('.lat.jpg')); random.Random(4).shuffle(L); S = set(L); lock = threading.Lock()   # mixed, so that even a part of them says something about all
    class H(BaseHTTPRequestHandler):
        def log_message(s, *a): pass
        def out(s, b, kind, code=200): s.send_response(code); s.send_header('Content-Type', kind); s.send_header('Content-Length', str(len(b))); s.send_header('X-Content-Type-Options', 'nosniff'); s.end_headers(); s.wfile.write(b)
        def what(s): return s.path[len(key) + 2:] if secrets.compare_digest(s.path[:len(key) + 2].encode(), ('/%s/' % key).encode()) else None
        def do_GET(s):
            w = s.what()
            if w == '': s.out(PAGE.encode(), 'text/html; charset=utf-8')
            elif w == 'seznam': s.out(json.dumps(dict(L=L, R=read())).encode(), 'application/json')
            elif w and w[:2] == 'o/' and w[2:] in S: s.out(open(F(w[2:]), 'rb').read(), 'image/jpeg')
            else: s.out(b'', 'text/plain', 404)
        def do_POST(s):
            try: n = int(s.headers.get('Content-Length') or 0); d = json.loads(s.rfile.read(n)) if s.what() == 'uloz' and 0 < n < 20000 else None; assert isinstance(d, dict) and all(k in S and v in (0, 1) for k, v in d.items())
            except Exception: return s.out(b'', 'text/plain', 400)
            with lock: R = {**read(), **d}; open(F(OUT) + '.x', 'w', encoding='utf-8').write(json.dumps(R)); os.replace(F(OUT) + '.x', F(OUT))
            s.out(b'ok', 'text/plain')
    W = ThreadingHTTPServer(('0.0.0.0' if phone else '127.0.0.1', port), H); W.url = 'http://127.0.0.1:%d/%s/' % (W.server_address[1], key); return W
def main():
    if not os.path.isdir(D): return print(' Nejdriv nech dobehnout test.')
    pictures()
    if '--jen-obrazky' in sys.argv: return
    phone = '--mobil' in sys.argv; W = serve(phone); print('\n Otevira se stranka na oznacovani. Tohle okno nech otevrene, zavri ho, az skoncis.\n')
    if phone:
        import socket; s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM); s.connect(('10.255.255.255', 1)); print(' V mobilu na stejne Wi-Fi otevri:\n\n   ' + W.url.replace('127.0.0.1', s.getsockname()[0]) + '\n')
    else: webbrowser.open(W.url)
    W.serve_forever()
if __name__ == '__main__': main()
