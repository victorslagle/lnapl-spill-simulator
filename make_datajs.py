"""Writes .js copies of the JSON data files so the page also works when opened
straight from the folder (file://), where browsers block fetch() but allow <script>.
Each file sets window.LNAPL_DATA[key] = <the JSON>."""
import json, os
for key, src in [('sensitivity_cache', 'sensitivity_cache.json'), ('anim_core_fine', 'animations/anim_core_fine.json'), ('anim_c23', 'animations/anim_c23.json')]:
    data = open(src).read().replace('</', '<\\/')
    out = os.path.splitext(src)[0] + '.js'
    open(out, 'w').write(f'window.LNAPL_DATA = window.LNAPL_DATA || {{}};\nwindow.LNAPL_DATA[{json.dumps(key)}] = {data};\n')
    print(out, os.path.getsize(out) // 1024, 'KB')
