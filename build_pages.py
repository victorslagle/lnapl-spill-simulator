"""Assemble self-contained HTML pages from templates, solver_core.js, data and images."""
import re, json, base64, os, re
H = os.path.dirname(os.path.abspath(__file__))
def b64(name):
    with open(os.path.join(H, 'assets', name), 'rb') as f:
        return 'data:image/jpeg;base64,' + base64.b64encode(f.read()).decode()
def b64png(path):
    with open(os.path.join(H, path), 'rb') as f:
        return 'data:image/png;base64,' + base64.b64encode(f.read()).decode()
def jload(p):
    with open(os.path.join(H, p)) as f: return json.load(f)

def slim_run(r):
    r = dict(r)
    r.pop('verification', None)
    for s in r['snapshots']:
        for k in ('So', 'Sw', 'S_tr'):
            s[k] = [[round(v, 3) for v in row] for row in s[k]]
    return r

def build_model():
    t = open(os.path.join(H, 'model_template.html')).read()
    solver = open(os.path.join(H, 'solver_core.js')).read()
    ref = slim_run(jload('reference_run.json'))
    obs = jload('data/panel4_profiles_digitized.json')
    for k in obs:
        obs[k] = [[round(a, 3), round(b, 3)] for a, b in obs[k]]
    rep = {'/*__SOLVER__*/': solver,
           '__DEFAULTS__': json.dumps(jload('defaults.json')),
           '__SAVED_LISTS__': json.dumps(list(jload('data/saved/index.json'))),
           '__CACHE_DEFAULTS__': json.dumps(jload('sensitivity/cache_defaults.json')),
           '__KFIELD__': json.dumps(jload('data/panel2_logk_grid.json'), separators=(',', ':')),
           '__REFRUN__': json.dumps(ref, separators=(',', ':')),
           '__PROFILES__': json.dumps(obs, separators=(',', ':')),
           '__IMG_P1__': b64('usgs_panel1_oil_section.jpg'),
           '__IMG_P4__': b64('usgs_panel4_profiles.jpg'), '__IMG_SITE__': b64('site_1979_aerial.jpg'),
           '__MAP_US__': open(os.path.join(H, 'figures', 'inline_map_us.svg')).read(),
           '__ANIM_BUTTONS__': ' '.join(f'<button data-a="{e["id"]}" title="{e["title"]}">{e["label"]}</button>' for e in jload('animations/anim_list.json')),
           '__MAP_MN__': open(os.path.join(H, 'figures', 'inline_map_mn.svg')).read()}
    for k, v in rep.items():
        assert k in t, k
        t = t.replace(k, v)
    assert '</script' not in solver
    import cite, nav; t = nav.add_nav(cite.apply(t, 'docs.html'), 'index.html')
    open(os.path.join(H, 'index.html'), 'w').write(t)
    print('index.html', len(t) // 1024, 'KB')

def v4_text():
    p = os.path.join(H, 'data', 'v4_check.json')
    if not os.path.exists(p): return 'Not yet run'
    v = jload('data/v4_check.json')
    return (f"Maximum oil saturation difference {v['field']:.1e} over the final field and {v['profile']:.1e} on the 015 profile "
            f"(tolerance 0.01). Python {v['py_steps']} steps, browser {v['js_steps']} steps.")

def revisions():
    # version history from the model page's REVISIONS list: (version, date, notes)
    t = open(os.path.join(H, 'model_template.html')).read()
    a = t.index('const REVISIONS = ['); b = t.index('\n];', a)
    return [(v, d, n.replace("\\'", "'")) for v, d, n in re.findall(r"\['(v[\d.]+)',\s*'(\d{4}-\d{2}-\d{2})',\s*'((?:[^'\\]|\\.)*)'", t[a:b])]


def semver(v):
    p = v.lstrip('v').split('.'); p += ['0'] * (3 - len(p)); return 'v' + '.'.join(p[:3])


def write_changelog():
    L = ['# Changelog', '', 'All notable changes to the LNAPL Spill Simulator. Versions follow semantic versioning (MAJOR.MINOR.PATCH): '
         'MINOR for new features and model changes, PATCH for fixes. Each version from v1.29.0 on has a git tag and a GitHub release.', '']
    for v, d, n in revisions():
        L += [f'## {semver(v)} ({d})', '', n, '']
    open(os.path.join(H, 'CHANGELOG.md'), 'w').write('\n'.join(L))


def changelog_html():
    import html as h
    rows = ''.join(f'<tr><td>{semver(v)}</td><td>{d}</td><td>{h.escape(n)}</td></tr>' for v, d, n in revisions())
    return ('<h2 id="changelog">10 Changelog</h2>\n<p>Versions follow semantic versioning (MAJOR.MINOR.PATCH). Releases from v1.29.0 on are tagged on '
            '<a href="https://github.com/victorslagle/lnapl-spill-simulator/releases" target="_blank" rel="noopener">GitHub</a>, with the same notes in CHANGELOG.md.</p>\n'
            '<div class="scroll"><table class="stack"><thead><tr><th>Version</th><th>Date</th><th>Changes</th></tr></thead><tbody>' + rows + '</tbody></table></div>\n')


def build_docs():
    p = os.path.join(H, 'docs_template.html')
    if not os.path.exists(p): return
    t = open(p).read()
    ref = jload('reference_run.json')
    rep = {'__IMG_P2__': b64('usgs_panel2_k_map.jpg'), '__IMG_P3__': b64('usgs_panel3_capillary.jpg'),
           '__FIG_V2__': b64png('figures/fig_V2_buckley_leverett.png'),
           '__FIG_FIT__': b64png('figures/fig_panel3_fit.png'),
           '__VERIF__': json.dumps(ref['verification']),
           '__V4__': v4_text(),
           '__DEFAULTS__': json.dumps(jload('defaults.json'))}
    sp = os.path.join(H, 'sensitivity', 'sens_section.html')
    sens = open(sp).read() if os.path.exists(sp) else '<p>Sensitivity runs in progress.</p>'
    t = t.replace('__SENS_HTML__', sens)
    if os.path.exists(os.path.join(H, 'figures', 'fig_sensitivity_tornado.png')):
        rep['__FIG_TORNADO__'] = b64png('figures/fig_sensitivity_tornado.png')
    for k, v in rep.items():
        if k in t: t = t.replace(k, v)
    for k in ['levels', 'run', 'step']:
        t = t.replace('__FLOW_%s__' % k.upper(), open(os.path.join(H, 'figures', 'inline_algo_%s.svg' % k)).read())
    sp = os.path.join(H, 'sensitivity', 'sens_section.html')
    t = t.replace('__SENS_HTML__', open(sp).read() if os.path.exists(sp) else '')
    rep = {'__IMG_P2__': b64('usgs_panel2_k_map.jpg'), '__IMG_P3__': b64('usgs_panel3_capillary.jpg'),
           '__FIG_V2__': b64png('figures/fig_V2_buckley_leverett.png'), '__FIG_FIT__': b64png('figures/fig_panel3_fit.png'),
           '__FIG_TORNADO__': b64png('figures/fig_sensitivity_tornado.png'), '__V4__': v4_text(), '__PANEL1_TABLE__': panel1_table()}
    for k, v in rep.items(): t = t.replace(k, v)
    t = number_figures(t)
    t = make_toc(t)
    import cite, nav; t = nav.add_nav(cite.apply(t, ''), 'docs.html')
    t = collapse_sections(t)
    open(os.path.join(H, 'docs.html'), 'w').write(t)
    print('docs.html', len(t) // 1024, 'KB')

def collapse_sections(t):
    # each h2 section of the Documentation becomes a closed dropdown; a link to anything inside opens it
    import re
    a = t.index('<h2 ', t.index('class="docgrid"')); e = t.index('</div></div></main>')
    body = t[a:e]; parts = re.split(r'(?=<h2 )', body)
    out = []
    for p in parts:
        if not p.strip(): continue
        m = re.match(r'(<h2 [^>]*>.*?</h2>)(.*)', p, re.S)
        out.append(f'<details class="dsec"><summary>{m.group(1)}</summary>\n<div class="dsecb">{m.group(2)}</div></details>\n')
    css = ('<style>.dsec{border-top:1px solid var(--line,#D8D5C9)}.dsec>summary{list-style:none;cursor:pointer}.dsec>summary::-webkit-details-marker{display:none}'
           '.dsec>summary h2{display:inline-block;margin:14px 0;border:0}.dsec>summary h2::before{content:"\\25B8  ";color:var(--muted,#5F5E5A);font-size:.8em}'
           '.dsec[open]>summary h2::before{content:"\\25BE  "}.dsec>summary:hover h2{color:#0072B2}.secbtns{display:flex;gap:8px;margin:10px 0 4px}'
           '.secbtns button{font:inherit;font-size:14px;padding:3px 10px;border:1px solid var(--line,#D8D5C9);border-radius:4px;background:var(--bg,#FAF9F6);color:inherit;cursor:pointer}'
           '@media print{.dsec>.dsecb{display:block!important}.secbtns{display:none}}</style>')
    js = ('<script>(function(){const op=el=>{for(let d=el&&el.closest("details.dsec");d;d=d.parentElement&&d.parentElement.closest("details.dsec"))d.open=true;};'
          'const go=()=>{const id=decodeURIComponent(location.hash.slice(1));const el=id&&document.getElementById(id);if(el){op(el);setTimeout(()=>el.scrollIntoView(),0);}};'
          'addEventListener("hashchange",go);go();'
          'document.addEventListener("click",e=>{const a=e.target.closest("a[href^=\\"#\\"]");if(!a)return;const el=document.getElementById(decodeURIComponent(a.getAttribute("href").slice(1)));if(el)op(el);});'
          'addEventListener("beforeprint",()=>document.querySelectorAll("details.dsec").forEach(d=>d.open=true));'
          'document.getElementById("secOpen").onclick=()=>document.querySelectorAll("details.dsec").forEach(d=>d.open=true);'
          'document.getElementById("secClose").onclick=()=>document.querySelectorAll("details.dsec").forEach(d=>d.open=false);})();</script>')
    btns = '<div class="secbtns"><button type="button" id="secOpen">Open all sections</button><button type="button" id="secClose">Close all sections</button></div>\n'
    return t[:a] + css + btns + ''.join(out) + js + t[e:]


def make_toc(t, sub=True):
    # vertical table of contents in a sticky left column, built from the h2 (and numbered h3) headings
    a = t.find('<nav class="scroll"')
    if a >= 0: t = t[:a] + t[t.find('</nav>', a) + 6:]
    m0 = t.index('<main'); m0 = t.index('>', m0) + 1; m1 = t.rindex('</main>')
    used = set(re.findall(r'id="([^"]+)"', t)); items = []
    def slug(x):
        s0 = re.sub(r'[^a-z0-9]+', '-', re.sub(r'<[^>]+>', '', x).lower()).strip('-') or 'sec'
        s1 = s0
        while s1 in used: s1 += '-x'
        used.add(s1); return s1
    def h(m):
        tag, attrs, inner = m.group(1), m.group(2), m.group(3)
        idm = re.search(r'id="([^"]+)"', attrs)
        hid = idm.group(1) if idm else slug(inner)
        if not idm: attrs += f' id="{hid}"'
        txt = re.sub(r'<[^>]+>', '', inner).strip()
        if tag == 'h2' or (sub and re.match(r'\d+\.\d+', txt)): items.append((tag, hid, txt))
        return f'<{tag}{attrs}>{inner}</{tag}>'
    body = re.sub(r'<(h2|h3)([^>]*)>(.*?)</\1>', h, t[m0:m1], flags=re.S)
    lis, open3 = [], False
    for tag, hid, txt in items:
        if tag == 'h2':
            if open3: lis.append('</ul></li>')
            lis.append(f'<li><a href="#{hid}">{txt}</a><ul>'); open3 = True
        else:
            lis.append(f'<li><a href="#{hid}">{txt}</a></li>')
    if open3: lis.append('</ul></li>')
    toc = ('<aside class="toc" aria-label="Contents"><details open><summary class="toch">Contents</summary><ul>'
           + ''.join(lis).replace('<ul></ul>', '') + '</ul></details></aside>')
    return t[:m0] + '<div class="docgrid">' + toc + '<div class="doccontent">' + body + '</div></div>' + t[m1:]


def number_figures(t):
    # number the figure captions in page order: <em>Figure N: Name.</em>
    import re
    n = [0]
    def f(m):
        n[0] += 1
        return '<em>Figure %d:' % n[0]
    return re.sub(r'<em>Figure \d+:', f, t)


def panel1_table():
    # six-well table, one row per run, from make_saved_results.py
    j = jload('data/panel1_comparison.json'); W = j['wells']; oc = j['observed_column_m']
    xs = {'018': 11, '017': 22, '016': 33, '015': 47, '014': 65, '013': 74}
    best = min(r['rmse_015'] for r in j['rows'])
    h = ['<div class="scroll"><table class="stack symhead p1t"><thead><tr><th>Run</th>' + ''.join(f'<th>{w}<br><small>x = {xs[w]} m</small></th>' for w in W)
         + '<th>Wells with oil</th><th>Mean column error (m)</th><th>Borehole 015 RMS error<br><small>calibration standard</small></th></tr></thead><tbody>',
         '<tr class="obs"><td>Observed (Panel 1 band estimate)</td>' + ''.join(f'<td>{oc[w]:.2f}</td>' for w in W) + '<td>6 of 6</td><td></td><td></td></tr>']
    grp = None
    for r in j['rows']:
        if r['group'] != grp:
            grp = r['group']; h.append(f'<tr class="grp"><td colspan="{len(W) + 4}">{grp}</td></tr>')
        cls = ' class="best"' if r['rmse_015'] == best else ''
        h.append(f'<tr{cls}><td>{r["label"]}</td>' + ''.join(f'<td>{r["well_columns"][w]:.2f}</td>' for w in W)
                 + f'<td>{r["wells_with_oil"]}</td><td>{r["mean_column_error"]:.2f}</td><td>{r["rmse_015"]:.3f}</td></tr>')
    h.append('</tbody></table></div>')
    return '\n'.join(h)


def redirect(old, new, anchor):
    # former pages: forward old links (with their #section) to where that content now lives
    open(os.path.join(H, old), 'w').write(f'''<!DOCTYPE html><html lang="en"><head><meta charset="utf-8"><title>Moved</title>
<meta http-equiv="refresh" content="0; url={new}#{anchor}"><link rel="canonical" href="{new}">
<script>location.replace('{new}' + (location.hash || '#{anchor}'))</script></head>
<body><p>This page moved to <a href="{new}#{anchor}">{new}</a>.</p></body></html>''')


def build_memo():
    import nav, cite
    t = open(os.path.join(H, 'memo_template.html')).read()
    t = nav.add_nav(cite.apply(make_toc(t, sub=False), 'docs.html'), 'memo.html')
    open(os.path.join(H, 'memo.html'), 'w').write(t)
    print('memo.html', len(t) // 1024, 'KB')


def build_search():
    # one entry per h2/h3 section of each page: page, id, heading, plain text
    import html as h
    out = []
    for p in ['index.html', 'docs.html', 'memo.html']:
        t = open(os.path.join(H, p)).read()
        t = re.sub(r'<(script|style|svg|nav|aside|pre)[^>]*>.*?</\1>', ' ', t, flags=re.S)
        t = re.sub(r'<span class="m">.*?</span>|<div class="mb?">.*?</div>|\\\(.*?\\\)|\$\$.*?\$\$', ' ', t, flags=re.S)
        parts = re.split(r'(<h[23][^>]*\bid="[^"]+"[^>]*>.*?</h[23]>)', t, flags=re.S)
        for i in range(1, len(parts), 2):
            hid = re.search(r'id="([^"]+)"', parts[i]).group(1)
            head = h.unescape(re.sub(r'<[^>]+>', '', parts[i])).replace('#', '').strip()
            body = h.unescape(re.sub(r'\s+', ' ', re.sub(r'<[^>]+>', ' ', parts[i + 1] if i + 1 < len(parts) else ''))).strip()
            out.append({'p': p, 'id': hid, 'h': head, 't': body[:1500]})
    open(os.path.join(H, 'search_index.js'), 'w').write('window.SEARCH_INDEX=' + json.dumps(out, ensure_ascii=False) + ';')
    print('search_index.js', len(out), 'sections')


if __name__ == '__main__':
    build_model(); build_docs()
    redirect('results.html', 'docs.html', 'calibration-validation')
    redirect('improvements.html', 'memo.html', 'discussion')
    write_changelog()
    build_memo()
    build_search()
