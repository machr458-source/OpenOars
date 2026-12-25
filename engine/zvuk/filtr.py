# Colour filters for the finished video: exact and at once, the video model does not take part.
import numpy as np, cv2
NAMES = ('cernobily', 'sepie', 'teply', 'studeny', 'film', 'snovy')
def curve(f): return np.clip([f(i / 255) * 255 for i in range(256)], 0, 255).round().astype(np.uint8)
def corners(x, much):                                                              # darker corners
    h, w = x.shape[:2]; y, z = np.ogrid[-1:1:h * 1j, -1:1:w * 1j]; m = np.clip(1 - much * (y * y + z * z) / 2, 0, 1); return cv2.multiply(x, cv2.merge([m.astype(np.float32)] * 3), dtype=cv2.CV_8U)
def tone(x, r, g, b): return cv2.merge([cv2.LUT(c, curve(f)) for c, f in zip(cv2.split(x), (r, g, b))])
def one(x, name):                                                                  # one RGB picture
    soft = lambda v: v + .10 * np.sin(2 * np.pi * (v - .5)) / 2                    # a little more contrast
    if name in ('cernobily', 'sepie'):
        x = cv2.cvtColor(cv2.LUT(cv2.cvtColor(x, cv2.COLOR_RGB2GRAY), curve(soft)), cv2.COLOR_GRAY2RGB)
        return x if name == 'cernobily' else corners(tone(x, lambda v: 1.02 * v + .05, lambda v: .88 * v + .03, lambda v: .68 * v + .02), .55)
    if name == 'teply': return tone(x, lambda v: v ** .88, lambda v: v ** .98, lambda v: .86 * v)
    if name == 'studeny': return tone(x, lambda v: .86 * v, lambda v: v ** .99, lambda v: v ** .86)
    if name == 'film': return corners(tone(x, lambda v: soft(v) * 1.03 - .01, soft, lambda v: .90 * soft(v) + .05), .45)   # warm lights, bluish shadows
    if name == 'snovy': s = cv2.GaussianBlur(cv2.resize(x, None, fx=.25, fy=.25, interpolation=cv2.INTER_AREA), (0, 0), max(1, x.shape[0] / 120)); return cv2.addWeighted(x, .72, 255 - cv2.multiply(255 - x, 255 - cv2.resize(s, x.shape[1::-1]), scale=1 / 255), .34, 0)
    return x
def use(f, name): return np.stack([one(np.ascontiguousarray(x), name) for x in f]) if name in NAMES else f
