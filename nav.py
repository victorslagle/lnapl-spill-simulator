"""nav.py: the fixed tab bar shared by every page (tabs, text size, color scheme).
build_pages.py calls add_nav(page_html, active) on each built page."""
TABS = [('index.html', 'Simulator'), ('docs.html', 'Documentation'), ('results.html', 'Case study'), ('improvements.html', 'Improvements')]
CSS = """
.tabbar{position:sticky;top:0;z-index:60;display:flex;align-items:flex-end;gap:4px;padding:8px 18px 0;margin:0 0 14px;background:var(--bg,#FAF9F6);border-bottom:1px solid var(--line,#D8D5C9);flex-wrap:nowrap}
.tabbar .brand{font-weight:700;font-size:15px;margin:0 14px 9px 0;white-space:nowrap;color:var(--ink,#2C2C2A)}
.tabbar a.tab{display:inline-block;padding:7px 16px 8px;border:1px solid var(--line,#D8D5C9);border-bottom:none;border-radius:7px 7px 0 0;background:var(--panel,#F0EEE6);color:var(--ink,#2C2C2A);text-decoration:none;font-size:15px;margin-bottom:-1px;white-space:nowrap}
.tabbar a.tab:hover{background:var(--bg,#FAF9F6)}
.tabbar a.tab.on{background:var(--bg,#FAF9F6);font-weight:600;border-color:var(--line,#D8D5C9);border-bottom:1px solid var(--bg,#FAF9F6);box-shadow:0 -2px 0 #0072B2 inset}
.tabbar .tctl{margin-left:auto;display:flex;gap:4px;align-items:center;padding-bottom:6px;flex:none}
.tabbar .tctl button{min-width:44px;min-height:30px;padding:3px 9px;font-size:14px;border:1px solid var(--inpb,#B4B2A9);border-radius:4px;background:var(--bg,#FAF9F6);color:var(--ink,#2C2C2A);cursor:pointer}
.tabbar .tctl #themeBtn{min-width:82px}
@media(max-width:760px){.tabbar{overflow-x:auto}.tabbar .brand{display:none}}
@media print{.tabbar{display:none}}
"""
ZOOM_JS = """<script>
// text size for the page content (the tab bar stays fixed), saved per browser
(function(){ const pg = document.getElementById('page'); let z = 1; try { z = parseFloat(localStorage.getItem('lnapl_zoom')) || 1; } catch(e){}
  const set = v => { z = Math.round(Math.min(2.0, Math.max(0.7, v))*10)/10; pg.style.zoom = z; try { localStorage.setItem('lnapl_zoom', z); } catch(e){}
    if (typeof window.__redraw === 'function') window.__redraw(); };
  const dn = document.getElementById('fontDn'), up = document.getElementById('fontUp');
  if (dn && !dn.onclick) dn.onclick = () => set(z - 0.1); if (up && !up.onclick) up.onclick = () => set(z + 0.1); if (z !== 1) pg.style.zoom = z; })();
</script>"""


def bar(active):
    tabs = ''.join(f'<a class="tab{" on" if href == active else ""}" href="{href}"{" aria-current=\"page\"" if href == active else ""}>{name}</a>' for href, name in TABS)
    return (f'<nav class="tabbar" aria-label="Pages"><span class="brand">LNAPL Spill Simulator</span>{tabs}'
            '<span class="tctl"><button type="button" id="fontDn" title="Smaller text" aria-label="Smaller text">A−</button>'
            '<button type="button" id="fontUp" title="Larger text" aria-label="Larger text">A+</button>'
            '<button type="button" id="themeBtn" title="Switch between automatic (follows your system), light and dark color schemes" aria-label="Color scheme: automatic">◐ Auto</button></span></nav>')


def add_nav(page, active):
    page = page.replace('</style>', CSS + '</style>', 1)
    i = page.index('<body>') + len('<body>')
    page = page[:i] + '\n' + bar(active) + '\n<div id="page">' + page[i:]
    j = page.rindex('</body>')
    return page[:j] + '</div>\n' + ZOOM_JS + '\n' + page[j:]
