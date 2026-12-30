# Do the descriptions of the dictionary help FLUX? Every shot twice with the same start: 1 = the shot alone, 2 = with the looks from the dictionary. Pictures only, about 10 s each.
#   python slovnik_flux.py       hotovo/slovnik/NN_1.png, NN_2.png, prehled_K.jpg (left 1, right 2); log slovnik_flux.txt
import os, sys, time
sys.argv = sys.argv[:1]; import night as G
from zvuk import slovnik as L, postavy
from PIL import Image
v = G.v; HERE = os.path.dirname(os.path.abspath(__file__)); D = os.path.join(v.OUT, 'slovnik'); os.makedirs(D, exist_ok=True); P = lambda n: os.path.join(D, n)
SHOTS = ['A blacksmith hits glowing iron on an anvil with a hammer.', 'An old lathe stands in a dark workshop.', 'A man plays the hurdy-gurdy on a square.', 'A carpenter works with a hand plane on a wooden board.', 'A snow groomer drives on a white slope at night.', 'A woman sits at a spinning wheel in a cottage.', 'A man holds a pipe wrench.', 'A hay baler works on a field.', 'A surveyor looks through a theodolite.', 'A kingfisher sits on a branch above a river.', 'A knight holds a halberd.', 'A weaving loom stands in a wooden room.', 'A blast furnace pours glowing iron.', 'A musician plays the hammered dulcimer.', 'A road roller presses fresh asphalt.', 'A potter shapes a bowl on a potter\'s wheel.', 'A railway handcar stands on a track.', 'A man measures a beam with a spirit level.', 'A red tractor stands on a field.', 'An old windmill stands on a hill.']
def say(*x): s = time.strftime('%H:%M:%S ') + ' '.join(map(str, x)); print(s, flush=True); open(os.path.join(HERE, 'slovnik_flux.txt'), 'a', encoding='utf-8').write(s + '\n')
if __name__ == '__main__':
    v.halt_all(); J = []
    for i, x in enumerate(SHOTS):
        for k in (1, 2): J.append(dict(popis=' '.join((x + ' ' + (L.looks(x) if k == 2 else '')).split()) + postavy.LOOK, seed=900 + i, w=1344, h=768, out=P('%02d_%d.png' % (i, k))))
    T = [j for j in J if not os.path.exists(j['out'])]; T and postavy.draw(T); [say(os.path.basename(j['out']), j['popis']) for j in J]
    for a in range(0, len(SHOTS), 5):
        S = Image.new('RGB', (1344, 5 * 384))
        for n in range(5):
            for k in (1, 2):
                if os.path.exists(P('%02d_%d.png' % (a + n, k))): S.paste(Image.open(P('%02d_%d.png' % (a + n, k))).convert('RGB').resize((672, 384)), (672 * (k - 1), 384 * n))
        S.save(P('prehled_%d.jpg' % (a // 5)), quality=88)
    v.halt_all(); say('DONE')
