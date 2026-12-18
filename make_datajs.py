"""Writes .js copies of the JSON data files so the page also works when opened
straight from the folder (file://), where browsers block fetch() but allow <script>.
Each file sets window.LNAPL_DATA[key] = <the JSON>."""
import json, os
files = [('sensitivity_cache', 'sensitivity_cache.json')] + [('anim_' + e['id'], f"animations/anim_{e['id']}.json") for e in json.load(open('animations/anim_list.json'))]
for key, src in files:
    data = open(src).read().replace('</', '<\\/')
    out = os.path.splitext(src)[0] + '.js'
    open(out, 'w').write(f'window.LNAPL_DATA = window.LNAPL_DATA || {{}};\nwindow.LNAPL_DATA[{json.dumps(key)}] = {data};\n')
    print(out, os.path.getsize(out) // 1024, 'KB')
