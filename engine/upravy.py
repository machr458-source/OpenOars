# Edits a finished video by a short text instruction. Cuts, speed, text and sound only: ffmpeg does it, nothing is generated.
import re

def _num(s): return float(s.replace(',', '.'))

def parse(text):                                                       # -> list of operations the instruction asks for
    t = text.lower(); ops = []
    m = re.search(r'od\s+(\d+(?:[.,]\d+)?)\s*(?:s\b|sekund\w*)?\s+do\s+(\d+(?:[.,]\d+)?)\s*(?:s\b|sekund\w*)?', t)
    if m: ops.append(('trim', _num(m[1]), _num(m[2])))
    elif (m := re.search(r'(?:prvn\w*|první)\s+(\d+(?:[.,]\d+)?)\s*(?:s\b|sekund\w*)', t)): ops.append(('trim', 0.0, _num(m[1])))
    m = re.search(r'zrychli\w*\s+(?:(?:na|o)\s+)?(\d+(?:[.,]\d+)?)\s*(?:×|x|krát)', t)
    if m and _num(m[1]) > 0: ops.append(('speed', _num(m[1])))
    m = re.search(r'zpomal\w*\s+(?:(?:na|o)\s+)?(\d+(?:[.,]\d+)?)\s*(?:×|x|krát)', t)
    if m and _num(m[1]) > 0: ops.append(('speed', 1 / _num(m[1])))
    m = re.search(r'(?:titulek|text|napis)\w*\s*[:]?\s*["„“]([^"„“]+)["„“]', text, re.I)
    if m: ops.append(('title', m[1].strip()))
    if re.search(r'vypni\s+zvuk|bez\s+zvuku|ztlum', t): ops.append(('mute',))
    elif re.search(r'ztiš', t): ops.append(('volume', 0.4))
    return ops

def command(ops, src, dst, font=None):                                 # -> ffmpeg arguments for the operations, in the order they must run
    vf, af, pre, post = [], [], [], []
    for o in ops:
        if o[0] == 'trim': pre = ['-ss', '%.3f' % o[1], '-to', '%.3f' % o[2]]
        if o[0] == 'speed':
            vf.append('setpts=PTS/%.4f' % o[1]); r = o[1]
            while r > 2.0: af.append('atempo=2.0'); r /= 2.0
            while r < 0.5: af.append('atempo=0.5'); r /= 0.5
            af.append('atempo=%.4f' % r)
        if o[0] == 'title' and font: vf.append("drawtext=fontfile='%s':text='%s':fontsize=h/14:fontcolor=white:borderw=3:x=(w-text_w)/2:y=h-h/8" % (font, o[1].replace('\\', '\\\\').replace(':', '\\:').replace("'", "\\'")))
        if o[0] == 'mute': post = ['-an']
        if o[0] == 'volume': af.append('volume=%.2f' % o[1])
    args = ['-y', *pre, '-i', src]
    if vf: args += ['-vf', ','.join(vf)]
    if af and not post: args += ['-af', ','.join(af)]
    return args + post + ['-c:v', 'libx264', '-crf', '16', '-pix_fmt', 'yuv420p', '-c:a', 'aac', dst]
