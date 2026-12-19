"""digitize_panel4_sims.py: digitizes the two heterogeneous USGS simulations in Panel 4 (borehole 015 profiles):
heterogeneity without hysteresis (panel 2) and heterogeneity with hysteresis (panel 3), and adds them to
data/panel4_profiles_digitized.json as essaid_het_015 and essaid_het_hyst_015.
Scale: the rightmost magenta pixel of each image row, x = x0 + 150 S, with x0 from each panel's left axis.
The uniform panel fitted against its earlier digitization gives x0 = 13.6, width 149.9 px.
Elevation: 430 m at row 14, 420 m at row 422 (40.8 px per m)."""
import json, os
import numpy as np
from PIL import Image

H = os.path.dirname(os.path.abspath(__file__))
im = np.array(Image.open(os.path.join(H, 'assets', 'usgs_panel4_profiles.jpg')).convert('RGB')).astype(int)
r, g, b = im[..., 0], im[..., 1], im[..., 2]
mag = (r > 150) & (g < 140) & (b > 120) & (r - g > 60)
PANELS = {'essaid_het_015': (182.5, 178, 340), 'essaid_het_hyst_015': (351.0, 347, 508)}   # x0 of S = 0, search from, to
f = os.path.join(H, 'data', 'panel4_profiles_digitized.json'); d = json.load(open(f))
for key, (x0, a, c) in PANELS.items():
    prof = []
    for y in range(14, 423):
        z = 430 - (y - 14) / 40.8
        xs = np.where(mag[y, a:c])[0]
        s = 0.0 if len(xs) == 0 else max(0.0, min(1.0, (a + xs.max() + 0.5 - x0) / 150.0))
        prof.append([round(z, 3), round(s, 3)])
    s = np.array([p[1] for p in prof])
    for i in range(1, len(s) - 1):                       # single-row gaps inside a filled bar (outline pixels)
        if s[i] == 0 and s[i - 1] > 0.05 and s[i + 1] > 0.05: s[i] = (s[i - 1] + s[i + 1]) / 2
    d[key] = [[p[0], round(float(v), 3)] for p, v in zip(prof, s)]
    zz = np.array([p[0] for p in prof])
    print(key, 'column', round(float(np.sum(s) / 40.8), 3), 'peak', s.max(), 'at', zz[s.argmax()])
json.dump(d, open(f, 'w'))
