import re
"""nav.py: the fixed tab bar shared by every page (tabs and the accessibility menu: zoom, color scheme).
build_pages.py calls add_nav(page_html, active) on each built page."""
TABS = [('index.html', 'Home'), ('docs.html', 'Documentation'), ('memo.html', 'Memo')]
CSS = """
.tabbar{position:sticky;top:0;z-index:60;display:flex;align-items:flex-end;gap:4px;padding:8px 18px 0;margin:0 0 14px;background:var(--bg,#FAF9F6);border-bottom:1px solid var(--line,#D8D5C9);flex-wrap:nowrap}
.tabbar .brand{font-weight:700;font-size:15px;margin:0 14px 9px 0;white-space:nowrap;color:var(--ink,#2C2C2A)}
.tabbar a.tab{display:inline-block;padding:7px 16px 8px;border:1px solid var(--line,#D8D5C9);border-bottom:none;border-radius:7px 7px 0 0;background:var(--panel,#F0EEE6);color:var(--ink,#2C2C2A);text-decoration:none;font-size:15px;margin-bottom:-1px;white-space:nowrap}
.tabbar a.tab:hover{background:var(--bg,#FAF9F6)}
.tabbar a.tab.on{background:var(--bg,#FAF9F6);font-weight:600;border-color:var(--line,#D8D5C9);border-bottom:1px solid var(--bg,#FAF9F6);box-shadow:0 -2px 0 #0072B2 inset}
.tabbar .tctl{margin-left:auto;display:flex;gap:4px;align-items:center;padding-bottom:6px;flex:none}
.tabbar .tctl{position:relative}
.tabbar .tsearch{position:relative;margin-left:auto;padding-bottom:6px;align-self:flex-end}.tabbar .tsearch+.tctl{margin-left:8px}
#siteSearch{width:clamp(120px,18vw,240px);min-height:30px;padding:3px 9px;font:14px inherit;font-family:inherit;border:1px solid var(--inpb,#B4B2A9);border-radius:4px;background:var(--bg,#FAF9F6);color:var(--ink,#2C2C2A)}
#searchRes{position:absolute;right:0;top:calc(100% - 2px);width:min(440px,90vw);max-height:70vh;overflow:auto;background:var(--bg,#FAF9F6);border:1px solid var(--line,#D8D5C9);border-radius:6px;box-shadow:0 4px 14px rgba(0,0,0,.18);z-index:70;font-size:14px}
#searchRes[hidden]{display:none}#searchRes a{display:block;padding:7px 12px;text-decoration:none;color:var(--ink,#2C2C2A);border-bottom:1px solid var(--line,#D8D5C9)}
#searchRes a:hover,#searchRes a.sel{background:var(--panel,#F0EEE6)}#searchRes .sp{font-size:12px;color:var(--muted,#5F5E5A)}#searchRes .sx{display:block;color:var(--muted,#5F5E5A);font-size:13px}#searchRes mark{background:#F0E442;color:inherit}
#searchRes .none{padding:8px 12px;color:var(--muted,#5F5E5A)}
@media(max-width:700px){.tabbar .tsearch{order:5;width:100%;margin:4px 0 0}#siteSearch{width:100%}}
.tabbar .tctl button{min-width:36px;min-height:30px;padding:3px 9px;font-size:14px;border:1px solid var(--inpb,#B4B2A9);border-radius:4px;background:var(--bg,#FAF9F6);color:var(--ink,#2C2C2A);cursor:pointer}
.tabbar #a11yBtn{display:flex;align-items:center;gap:6px;padding:3px 10px}.tabbar #a11yBtn svg{width:20px;height:20px}
.tabbar #a11yMenu{position:absolute;right:0;top:calc(100% + 2px);min-width:250px;background:var(--bg,#FAF9F6);border:1px solid var(--line,#D8D5C9);border-radius:6px;box-shadow:0 4px 14px rgba(0,0,0,.18);padding:12px 14px;font-size:14px;color:var(--ink,#2C2C2A);z-index:70}
.tabbar #a11yMenu[hidden]{display:none}
.tabbar #a11yMenu .arow{display:flex;align-items:center;gap:6px;margin:4px 0 10px}.tabbar #a11yMenu .alab{font-weight:600;margin:0}
.tabbar #zoomVal{min-width:52px;text-align:center;font-variant-numeric:tabular-nums}
.tabbar #a11yMenu .seg button[aria-pressed="true"]{background:#0072B2;color:#fff;border-color:#0072B2}
@media(max-width:760px){.tabbar{overflow-x:auto}.tabbar .brand{display:none}}
@media print{.tabbar,.toc,.fsbtn,#toTop,.hlink{display:none!important}.docgrid{display:block!important}}
.skip{position:absolute;left:-999px;top:4px;z-index:80;background:#0072B2;color:#fff;padding:6px 12px;border-radius:4px}.skip:focus{left:8px}
/* contents column on the left */
.toc{font-size:14.5px;border:1px solid var(--line,#D8D5C9);border-radius:6px;padding:10px 14px;background:var(--panel,#F0EEE6);margin:8px 0 16px}
.toc .toch{font-weight:700;font-size:15px;cursor:pointer;margin-bottom:6px}.toc ul{list-style:none;margin:0;padding:0}.toc ul ul{margin:2px 0 6px 12px;font-size:13.5px}
.toc li{margin:2px 0}.toc a{text-decoration:none;color:var(--ink,#2C2C2A);display:block;padding:1px 6px;border-left:3px solid transparent;border-radius:2px}
.toc a:hover{text-decoration:underline}.toc a.cur{border-left-color:#0072B2;background:var(--bg,#FAF9F6);font-weight:600}
@media(min-width:1100px){main:has(> .docgrid){max-width:none!important;margin:0!important;padding-left:14px!important;padding-right:clamp(12px,3vw,30px)!important}
 .docgrid{display:grid;grid-template-columns:240px minmax(0,1fr);gap:36px;align-items:start}
 .toc{position:sticky;top:60px;max-height:calc(100vh - 76px);overflow:auto;margin-top:0}}
/* full screen figures */
figure,[data-livefs]{position:relative}
figure:has(> .fsbtn) > h2,[data-livefs] > h2{padding-right:40px}
[data-livefs]:fullscreen,[data-livefs].fsfake{background:var(--bg,#FAF9F6);overflow:auto;padding:24px 28px;margin:0}
[data-livefs].fsfake{position:fixed;inset:0;z-index:150}
.fsbtn{position:absolute;top:6px;right:6px;z-index:3;width:30px;height:30px;padding:0;border:1px solid var(--line,#D8D5C9);border-radius:5px;background:var(--bg,#FAF9F6);color:var(--ink,#2C2C2A);opacity:.75;cursor:zoom-in;display:flex;align-items:center;justify-content:center}
.fsbtn:hover,.fsbtn:focus-visible{opacity:1}.fsbtn svg{width:16px;height:16px}
#fsView{position:fixed;inset:0;z-index:200;background:rgba(20,20,18,.92);display:flex;flex-direction:column;align-items:center;justify-content:center;padding:44px 20px 16px}
#fsView[hidden]{display:none}#fsView .fsbody{max-width:100%;max-height:calc(100vh - 110px);overflow:auto;background:var(--bg,#FAF9F6);border-radius:6px;padding:8px}
#fsView .fsbody img{display:block;height:calc(100vh - 130px);width:auto;max-width:calc(100vw - 60px);object-fit:contain;border:0;margin:0}
#fsView .fsbody svg{display:block;width:min(calc(100vw - 60px),1500px);height:auto;max-height:calc(100vh - 130px)}
#fsView .fscap{color:#eee;font-size:14px;max-width:900px;margin-top:8px;text-align:center}
#fsView .fsclose{position:absolute;top:10px;right:14px;font-size:15px;padding:5px 12px;border-radius:5px;border:1px solid #888;background:#2C2C2A;color:#fff;cursor:pointer}
/* back to top, heading links */
#toTop{position:fixed;right:18px;bottom:18px;z-index:55;width:40px;height:40px;border-radius:50%;border:1px solid var(--line,#D8D5C9);background:var(--bg,#FAF9F6);color:var(--ink,#2C2C2A);font-size:18px;cursor:pointer;box-shadow:0 2px 8px rgba(0,0,0,.15)}
#toTop[hidden]{display:none}
.hlink{margin-left:8px;font-size:.8em;text-decoration:none;color:var(--muted,#5F5E5A);opacity:0}h2:hover .hlink,h3:hover .hlink,.hlink:focus{opacity:1}
"""
ZOOM_JS = """<script src="search_index.js"></script>
<script>
// site search over headings and section text (search_index.js, written by build_pages.py)
(function(){
  const q = document.getElementById('siteSearch'), box = document.getElementById('searchRes'); if (!q) return;
  const IDX = window.SEARCH_INDEX || [], PAGE = {'index.html':'Home','docs.html':'Documentation','memo.html':'Memo'};
  const esc = t => t.replace(/[&<>"]/g, c => ({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c]));
  const hl = (t, terms) => { let h = esc(t); terms.forEach(w => { h = h.replace(new RegExp('(' + w.replace(/\\W/g, '\\\\$&') + ')', 'ig'), '<mark>$1</mark>'); }); return h; };
  let sel = -1;
  const run = () => { const terms = q.value.toLowerCase().split(/\\s+/).filter(w => w.length > 1); sel = -1;
    if (!terms.length) { box.hidden = true; return; }
    const hits = IDX.map(e => { const h = e.h.toLowerCase(), t = e.t.toLowerCase(); if (!terms.every(w => h.includes(w) || t.includes(w))) return null;
      return [terms.reduce((s, w) => s + (h.includes(w) ? 5 : 0) + (t.split(w).length - 1), 0), e]; }).filter(Boolean).sort((a, b) => b[0] - a[0]).slice(0, 8);
    box.innerHTML = hits.length ? hits.map(([, e]) => { const t = e.t.toLowerCase(), i = Math.max(0, t.indexOf(terms[0]) - 50);
      return `<a href="${e.p}#${e.id}" role="option"><span class="sp">${PAGE[e.p] || e.p}</span> ${hl(e.h, terms)}<span class="sx">${hl((i ? '…' : '') + e.t.slice(i, i + 150) + '…', terms)}</span></a>`; }).join('')
      : '<div class="none">No matches</div>';
    box.hidden = false; };
  q.addEventListener('input', run); q.addEventListener('focus', () => { if (q.value) run(); });
  q.addEventListener('keydown', e => { const a = [...box.querySelectorAll('a')];
    if (e.key === 'ArrowDown' || e.key === 'ArrowUp') { e.preventDefault(); if (!a.length) return; sel = (sel + (e.key === 'ArrowDown' ? 1 : a.length - 1)) % a.length; a.forEach((x, i) => x.classList.toggle('sel', i === sel)); a[sel].scrollIntoView({block:'nearest'}); }
    else if (e.key === 'Enter') { const t = a[sel >= 0 ? sel : 0]; if (t) { e.preventDefault(); location.href = t.href; box.hidden = true; } }
    else if (e.key === 'Escape') { box.hidden = true; q.blur(); } });
  document.addEventListener('click', e => { if (!e.target.closest('.tsearch')) box.hidden = true; });
})();
</script>
<script>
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
// full screen view for every figure image or chart, opened outside the zoomed page
(function(){
  const ICON = '<svg viewBox="0 0 16 16" fill="none" stroke="currentColor" stroke-width="1.6" aria-hidden="true"><path d="M1.5 6V1.5H6M10 1.5h4.5V6M14.5 10v4.5H10M6 14.5H1.5V10"/></svg>';
  const v = document.createElement('div'); v.id = 'fsView'; v.hidden = true; v.setAttribute('role','dialog'); v.setAttribute('aria-modal','true'); v.setAttribute('aria-label','Full screen figure');
  v.innerHTML = '<button type="button" class="fsclose">Close ✕</button><div class="fsbody"></div><div class="fscap"></div>'; document.body.appendChild(v);
  let back = null;
  const close = () => { v.hidden = true; v.querySelector('.fsbody').innerHTML = ''; document.body.style.overflow = ''; if (back) back.focus(); };
  v.querySelector('.fsclose').onclick = close; v.onclick = e => { if (e.target === v) close(); };
  document.addEventListener('keydown', e => { if (e.key === 'Escape' && !v.hidden) close(); });
  const open = (fig, btn) => {
    const media = fig.querySelector('img, svg:not(.fsbtn svg)'); if (!media) return;
    const c = media.cloneNode(true); c.removeAttribute('style'); c.removeAttribute('width'); c.removeAttribute('height');
    if (c.tagName.toLowerCase() === 'svg' && !c.getAttribute('viewBox')) { const r = media.getBoundingClientRect(); c.setAttribute('viewBox', `0 0 ${media.getAttribute('width')||r.width} ${media.getAttribute('height')||r.height}`); }
    v.querySelector('.fsbody').replaceChildren(c);
    const cap = fig.querySelector('figcaption'); v.querySelector('.fscap').textContent = cap ? cap.innerText.split(String.fromCharCode(10))[0] : '';
    back = btn; v.hidden = false; document.body.style.overflow = 'hidden'; v.querySelector('.fsclose').focus(); };
  const add = () => document.querySelectorAll('figure').forEach(fig => {
    if (fig.querySelector(':scope > .fsbtn') || fig.closest('[data-livefs]') || !fig.querySelector('img, svg')) return;
    const b = document.createElement('button'); b.type = 'button'; b.className = 'fsbtn'; b.title = 'View full screen'; b.setAttribute('aria-label','View figure full screen'); b.innerHTML = ICON;
    b.onclick = e => { e.stopPropagation(); open(fig, b); }; fig.prepend(b); });
  // live plots: the whole card goes full screen and keeps working (animation, hover, downloads)
  document.querySelectorAll('[data-livefs]').forEach(card => {
    const b = document.createElement('button'); b.type = 'button'; b.className = 'fsbtn'; b.title = 'View full screen'; b.setAttribute('aria-label','View plot full screen'); b.innerHTML = ICON;
    const redraw = () => setTimeout(() => { if (typeof window.__redraw === 'function') window.__redraw(); }, 60);
    const exit = () => { card.classList.remove('fsfake'); document.body.style.overflow = ''; b.title = 'View full screen'; redraw(); };
    b.onclick = e => { e.stopPropagation();
      if (document.fullscreenElement === card) { document.exitFullscreen(); return; }
      if (card.classList.contains('fsfake')) { exit(); return; }
      if (card.requestFullscreen) card.requestFullscreen().then(redraw).catch(() => { card.classList.add('fsfake'); document.body.style.overflow = 'hidden'; redraw(); });
      else { card.classList.add('fsfake'); document.body.style.overflow = 'hidden'; redraw(); }
      b.title = 'Exit full screen'; };
    document.addEventListener('fullscreenchange', () => { if (!document.fullscreenElement) { b.title = 'View full screen'; redraw(); } });
    document.addEventListener('keydown', e => { if (e.key === 'Escape' && card.classList.contains('fsfake')) exit(); });
    card.prepend(b); });
  add(); new MutationObserver(add).observe(document.getElementById('page'), {childList:true, subtree:true});
})();
// contents: highlight the section in view. Back to top button. Link icons on headings
(function(){
  const links = [...document.querySelectorAll('.toc a[href^="#"]')], map = new Map();
  links.forEach(a => { const el = document.getElementById(a.getAttribute('href').slice(1)); if (el) map.set(el, a); });
  if (map.size && 'IntersectionObserver' in window) {
    const seen = new Set();
    const io = new IntersectionObserver(es => { es.forEach(e => e.isIntersecting ? seen.add(e.target) : seen.delete(e.target));
      const top = [...map.keys()].filter(k => seen.has(k)).sort((a,b)=>a.getBoundingClientRect().top-b.getBoundingClientRect().top)[0];
      if (top) { links.forEach(l => l.classList.remove('cur')); map.get(top).classList.add('cur'); } }, {rootMargin:'-60px 0px -60% 0px'});
    map.forEach((a, el) => io.observe(el)); }
  if (window.matchMedia('(max-width:1099px)').matches) document.querySelectorAll('.toc details').forEach(d => d.open = false);
  const t = document.createElement('button'); t.id = 'toTop'; t.type = 'button'; t.hidden = true; t.title = 'Back to top'; t.setAttribute('aria-label','Back to top'); t.textContent = '↑';
  t.onclick = () => window.scrollTo({top:0, behavior: matchMedia('(prefers-reduced-motion:reduce)').matches ? 'auto' : 'smooth'}); document.body.appendChild(t);
  const tt = () => { t.hidden = scrollY < 250; }; addEventListener('scroll', tt, {passive:true}); tt();
  document.querySelectorAll('#page h2[id], #page h3[id]').forEach(h => { if (h.closest('details,.toc') || h.querySelector('.hlink')) return;
    const a = document.createElement('a'); a.className = 'hlink'; a.href = '#' + h.id; a.textContent = '#'; a.setAttribute('aria-label','Link to this section'); h.appendChild(a); });
})();
</script>"""


def bar(active):
    tabs = ''.join(f'<a class="tab{" on" if href == active else ""}" href="{href}"{" aria-current=\"page\"" if href == active else ""}>{name}</a>' for href, name in TABS)
    return (f'<nav class="tabbar" aria-label="Pages"><span class="brand">LNAPL Spill Simulator</span>{tabs}'
            '<span class="tsearch"><input type="search" id="siteSearch" placeholder="Search" aria-label="Search the site" autocomplete="off" aria-controls="searchRes"><div id="searchRes" role="listbox" hidden></div></span>'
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
    head_extra = ('<link rel="icon" href="data:image/svg+xml,%3Csvg xmlns=%22http://www.w3.org/2000/svg%22 viewBox=%220 0 32 32%22%3E%3Crect width=%2232%22 height=%2232%22 rx=%226%22 fill=%22%23FAF9F6%22/%3E%3Crect y=%2218%22 width=%2232%22 height=%2214%22 fill=%22%2356B4E9%22/%3E%3Cellipse cx=%2216%22 cy=%2218%22 rx=%2211%22 ry=%223.5%22 fill=%22%23D55E00%22/%3E%3C/svg%3E">'
                  '<meta property="og:title" content="LNAPL Spill Simulator"><meta property="og:type" content="website">'
                  '<meta property="og:description" content="2D oil-water flow model of an LNAPL spill that runs in the browser, with documentation and the 1979 Bemidji, Minnesota crude oil spill as a case study.">'
                  '<meta name="author" content="Victor Slagle">')
    if 'rel="icon"' not in page: page = page.replace('</head>', head_extra + '\n</head>', 1)
    i = page.index('<body>') + len('<body>')
    page = page[:i] + '\n<a class="skip" href="#page">Skip to content</a>' + bar(active) + '\n<div id="page">' + page[i:]

    j = page.rindex('</body>')
    return page[:j] + '</div>\n' + ZOOM_JS + '\n' + page[j:]
