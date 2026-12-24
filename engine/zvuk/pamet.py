# The big video model on cards where it does not fit whole: as many of its blocks as possible stay on the card, the rest waits in the memory of the computer and each block visits the card only for its own work.
# The result is the same picture; only the copying takes some time.
import os, json
FULL, LEAST, RAM = 10.5, 7., 15.                                                   # GB of the card: the big model always / when the user wants it; GB of the computer it needs
extra = [0.]; busy = [False]                                                       # more room to leave free after a lack of memory; True while the video model is the one on the card
def limited(gb): x = float(os.environ.get('OO_KARTA') or 0); return min(gb, x) if x else gb   # for trying out how the program behaves on a smaller card: OO_KARTA=8
def choice(gb):                                                                    # can this computer choose between the small and the big model?
    if not LEAST < gb <= FULL: return False
    try: import psutil; return psutil.virtual_memory().total / 1e9 >= RAM
    except Exception: return False
def large(gb):                                                                     # which model this card gets; one rule for the window and for the computing
    if gb > FULL: return True
    try: want = json.load(open(os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'nastaveni.json'), encoding='utf-8')).get('velky')
    except (OSError, ValueError): want = False
    return bool(want) and choice(gb)
def size(m): return sum(x.numel() * x.element_size() for x in [*m.parameters(), *m.buffers()])
def release(T):                                                                    # everything that was only visiting goes back, also after a failure in the middle
    H, B = T.__dict__.pop('_host', ([], [])); [h.remove() for h in H]
    for L in B:
        for t, c in L: t.data = c
def place(T, dev, room, bring=None):                                               # room = bytes of the card the model may take -> how many blocks do not live there
    release(T); B = T.transformer_blocks; S = [size(b) for b in B]; rest = size(T) - sum(S); bring = bring or (lambda c: c.to(dev)); n = len(B)
    if rest + sum(S) > room:                                                       # one place is always needed for the block that is just visiting
        n = 0; left = room - rest - max(S)
        while n < len(B) and S[n] <= left: left -= S[n]; n += 1
    if n == len(B): T.to(dev); return 0
    for k, m in T.named_children():
        if m is not B: m.to(dev)
    for t in [*T._parameters.values(), *T._buffers.values()]:
        if t is not None: t.data = t.data.to(dev)
    for b in B[:n]: b.to(dev)
    H, L = T.__dict__.setdefault('_host', ([], []))
    for b in B[n:]:
        b.to('cpu'); P = [(t, t.data) for t in [*b.parameters(), *b.buffers()]]; L.append(P)
        def come(m, a, P=P):
            for t, c in P: t.data = bring(c)
        def leave(m, a, o, P=P):
            for t, c in P: t.data = c
        H += [b.register_forward_pre_hook(come), b.register_forward_hook(leave)]
    return len(B) - n
def need(tokens): return .7e9 + 1.4e5 * tokens + extra[0]                          # what the computing itself takes; an estimate, a wrong one is repaired by more()
def more():                                                                        # after a lack of memory: True = try the same size again with fewer blocks on the card
    if not busy[0] or extra[0] >= 4e9: return False
    extra[0] += 2e9; return True
