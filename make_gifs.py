"""make_gifs.py: makes the Memo GIFs with the page's own Make GIF, one per precomputed animation.

Usage: python make_gifs.py            (needs playwright: pip install playwright, then playwright install chromium)
Opens index.html, loads each animation in animations/anim_list.json, presses Make GIF and saves the result as
animations/bemidji_<id>.gif. GIFs of runs with different frame times are resampled onto the longest timeline
(nearest frame in log time) so the Memo animations stay in step.
"""
import base64, json, os
import numpy as np
from PIL import Image, ImageSequence
from playwright.sync_api import sync_playwright

H = os.path.dirname(os.path.abspath(__file__))
NAMES = {'cal_base': 'bemidji_calibrated', 'cal_het': 'bemidji_calibrated_het', 'cal_ef': 'bemidji_calibrated_ef', 'cal_all': 'bemidji_calibrated_all'}


def times(aid):
    return np.array([s['t_yr'] for s in json.load(open(os.path.join(H, 'animations', f'anim_{aid}.json')))['snapshots']])


def main():
    ids = [e['id'] for e in json.load(open(os.path.join(H, 'animations', 'anim_list.json')))]
    with sync_playwright() as pw:
        b = pw.chromium.launch(); pg = b.new_page(viewport={'width': 1300, 'height': 1000})
        pg.goto('file://' + os.path.join(H, 'index.html')); pg.wait_for_timeout(5000); pg.uncheck('#autoRun')
        for aid in ids:
            pg.click(f'button[data-a={aid}]'); pg.wait_for_timeout(2500); pg.click('#gifBtn')
            pg.wait_for_function("!document.getElementById('gifBtn').disabled && document.querySelector('#gifPreview img')", timeout=600000)
            data = pg.evaluate("async()=>{const r=await fetch(document.querySelector('#gifPreview img').src);const a=new Uint8Array(await r.arrayBuffer());"
                               "let s='';for(let i=0;i<a.length;i+=8192)s+=String.fromCharCode(...a.subarray(i,i+8192));return btoa(s)}")
            open(os.path.join(H, 'animations', NAMES.get(aid, 'bemidji_' + aid) + '.gif'), 'wb').write(base64.b64decode(data))
            pg.click('#gifClose'); print(aid)
        b.close()
    tgt = max((times(a) for a in ids), key=len)
    for aid in ids:
        src = times(aid)
        if len(src) == len(tgt): continue
        f = os.path.join(H, 'animations', NAMES.get(aid, 'bemidji_' + aid) + '.gif')
        fr = [x.convert('RGB') for x in ImageSequence.Iterator(Image.open(f))]
        idx = [int(np.argmin(np.abs(np.log(src) - np.log(t)))) for t in tgt]
        out = []
        for k, i in enumerate(idx):   # a corner pixel alternates between two near-identical colors so repeated frames are not merged
            q = fr[i].quantize(colors=254, method=Image.Quantize.MEDIANCUT)
            q.putpalette(q.getpalette()[:254 * 3] + [250, 249, 246, 250, 249, 245]); q.putpixel((0, 0), 254 + k % 2); out.append(q)
        out[0].save(f, save_all=True, append_images=out[1:], duration=[160] * (len(out) - 1) + [2500], loop=0, disposal=1)


if __name__ == '__main__':
    main()
