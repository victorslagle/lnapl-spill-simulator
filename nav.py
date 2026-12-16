"""nav.py: the fixed tab bar shared by every page (tabs and the accessibility menu: zoom, color scheme).
build_pages.py calls add_nav(page_html, active) on each built page."""
TABS = [('index.html', 'Simulator'), ('docs.html', 'Documentation'), ('results.html', 'Case study'), ('memo.html', 'Memo'), ('improvements.html', 'Improvements')]
CSS = """
.tabbar{position:sticky;top:0;z-index:60;display:flex;align-items:flex-end;gap:4px;padding:8px 18px 0;margin:0 0 14px;background:var(--bg,#FAF9F6);border-bottom:1px solid var(--line,#D8D5C9);flex-wrap:nowrap}
.tabbar .brand{font-weight:700;font-size:15px;margin:0 14px 9px 0;white-space:nowrap;color:var(--ink,#2C2C2A)}
.tabbar a.tab{display:inline-block;padding:7px 16px 8px;border:1px solid var(--line,#D8D5C9);border-bottom:none;border-radius:7px 7px 0 0;background:var(--panel,#F0EEE6);color:var(--ink,#2C2C2A);text-decoration:none;font-size:15px;margin-bottom:-1px;white-space:nowrap}
.tabbar a.tab:hover{background:var(--bg,#FAF9F6)}
.tabbar a.tab.on{background:var(--bg,#FAF9F6);font-weight:600;border-color:var(--line,#D8D5C9);border-bottom:1px solid var(--bg,#FAF9F6);box-shadow:0 -2px 0 #0072B2 inset}
.tabbar .tctl{margin-left:auto;display:flex;gap:4px;align-items:center;padding-bottom:6px;flex:none}
.tabbar .tctl{position:relative}
.tabbar .tctl button{min-width:36px;min-height:30px;padding:3px 9px;font-size:14px;border:1px solid var(--inpb,#B4B2A9);border-radius:4px;background:var(--bg,#FAF9F6);color:var(--ink,#2C2C2A);cursor:pointer}
.tabbar #a11yBtn{display:flex;align-items:center;gap:6px;padding:3px 10px}.tabbar #a11yBtn svg{width:20px;height:20px}
.tabbar #a11yMenu{position:absolute;right:0;top:calc(100% + 2px);min-width:250px;background:var(--bg,#FAF9F6);border:1px solid var(--line,#D8D5C9);border-radius:6px;box-shadow:0 4px 14px rgba(0,0,0,.18);padding:12px 14px;font-size:14px;color:var(--ink,#2C2C2A);z-index:70}
.tabbar #a11yMenu[hidden]{display:none}
.tabbar #a11yMenu .arow{display:flex;align-items:center;gap:6px;margin:4px 0 10px}.tabbar #a11yMenu .alab{font-weight:600;margin:0}
.tabbar #zoomVal{min-width:52px;text-align:center;font-variant-numeric:tabular-nums}
.tabbar #a11yMenu .seg button[aria-pressed="true"]{background:#0072B2;color:#fff;border-color:#0072B2}
@media(max-width:760px){.tabbar{overflow-x:auto}.tabbar .brand{display:none}}
@media print{.tabbar{display:none}}
"""
ZOOM_JS = """<script>
// accessibility menu: page zoom (content and images scale together, the tab bar stays fixed) and color scheme, saved per browser
(function(){
  const pg = document.getElementById('page'), btn = document.getElementById('a11yBtn'), menu = document.getElementById('a11yMenu');
  const redraw = () => { if (typeof window.__redraw === 'function') window.__redraw(); };
  let z = 1; try { z = parseFloat(localStorage.getItem('lnapl_zoom')) || 1; } catch(e){}
  const setZ = v => { z = Math.round(Math.min(2.0, Math.max(0.5, v))*10)/10; pg.style.zoom = z === 1 ? '' : z;
    document.getElementById('zoomVal').textContent = Math.round(z*100) + '%'; try { localStorage.setItem('lnapl_zoom', z); } catch(e){} };
  document.getElementById('zoomOut').onclick = () => { setZ(z - 0.1); redraw(); };
  document.getElementById('zoomIn').onclick = () => { setZ(z + 0.1); redraw(); };
  document.getElementById('zoomReset').onclick = () => { setZ(1); redraw(); };
  let mode = 'auto'; try { mode = localStorage.getItem('lnapl_theme') || 'auto'; } catch(e){}
  const segs = menu.querySelectorAll('.seg button');
  const setT = m => { mode = m; if (m === 'auto') document.documentElement.removeAttribute('data-theme'); else document.documentElement.setAttribute('data-theme', m);
    segs.forEach(x => x.setAttribute('aria-pressed', x.dataset.theme === m ? 'true' : 'false')); try { localStorage.setItem('lnapl_theme', m); } catch(e){} };
  segs.forEach(x => x.onclick = () => { setT(x.dataset.theme); redraw(); });
  const show = on => { menu.hidden = !on; btn.setAttribute('aria-expanded', on ? 'true' : 'false'); };
  btn.onclick = e => { e.stopPropagation(); show(menu.hidden); };
  menu.onclick = e => e.stopPropagation();
  document.addEventListener('click', () => show(false));
  document.addEventListener('keydown', e => { if (e.key === 'Escape' && !menu.hidden) { show(false); btn.focus(); } });
  setZ(z); setT(mode);
})();
</script>"""


def bar(active):
    tabs = ''.join(f'<a class="tab{" on" if href == active else ""}" href="{href}"{" aria-current=\"page\"" if href == active else ""}>{name}</a>' for href, name in TABS)
    return (f'<nav class="tabbar" aria-label="Pages"><span class="brand">LNAPL Spill Simulator</span>{tabs}'
            '<span class="tctl"><button type="button" id="a11yBtn" aria-haspopup="true" aria-expanded="false" aria-controls="a11yMenu" title="Accessibility: zoom and color scheme"><svg viewBox="0 0 24 24" aria-hidden="true" fill="currentColor"><circle cx="12" cy="12" r="11" fill="none" stroke="currentColor" stroke-width="1.6"/><circle cx="12" cy="6.2" r="1.8"/><path d="M6.2 9.1c-.5-.1-.8.4-.7.8.1.4.4.6.7.7l3.6.9v2.9l-1.5 4.9c-.1.5.2 1 .7 1.1.4.1.9-.2 1-.6L11.5 15h1l1.5 4.8c.1.4.6.7 1 .6.5-.1.8-.6.7-1.1l-1.5-4.9v-2.9l3.6-.9c.3-.1.6-.3.7-.7.1-.4-.2-.9-.7-.8-1.8.4-3.7.7-5.8.7s-4-.3-5.8-.7z"/></svg><span>View</span></button>'
            '<div id="a11yMenu" role="group" aria-label="Accessibility" hidden>'
            '<p class="alab">Zoom</p><div class="arow"><button type="button" id="zoomOut" aria-label="Zoom out">−</button><span id="zoomVal" aria-live="polite">100%</span>'
            '<button type="button" id="zoomIn" aria-label="Zoom in">+</button><button type="button" id="zoomReset">Reset</button></div>'
            '<p class="alab">Color scheme</p><div class="arow seg"><button type="button" data-theme="auto">Auto</button><button type="button" data-theme="light">Light</button><button type="button" data-theme="dark">Dark</button></div>'
            '</div></span></nav>')


def revision():
    # version and date from the model page, e.g. "v1.32, 2026-12-15"
    import os, re, datetime
    t = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'model_template.html')).read()
    m = re.search(r"APP_VERSION = '(v[0-9.]+), (\d{4})-(\d{2})-(\d{2})'", t)
    d = datetime.date(int(m.group(2)), int(m.group(3)), int(m.group(4)))
    return f"Last revised {d.day} {d.strftime('%B %Y')}, {m.group(1)}"


def add_nav(page, active):
    page = page.replace('</style>', CSS + '.revdate{margin:-4px 0 10px;font-size:14px;color:var(--muted,#5F5E5A)}\n</style>', 1)
    h = page.find('</h1>')
    if h > 0:
        page = page[:h + 5] + f'\n<p class="revdate"><em>{revision()}</em></p>' + page[h + 5:]
    i = page.index('<body>') + len('<body>')
    page = page[:i] + '\n' + bar(active) + '\n<div id="page">' + page[i:]
    j = page.rindex('</body>')
    return page[:j] + '</div>\n' + ZOOM_JS + '\n' + page[j:]
