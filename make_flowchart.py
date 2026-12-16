"""Algorithm charts for the Bemidji LNAPL model, drawn with standard flowchart symbols
(ISO 5807): terminator (rounded ends) = start or end, parallelogram = input or output,
rectangle = process, double-sided rectangle = predefined process (a subroutine drawn
in its own chart), diamond = decision.

Three charts, written as fixed-color SVG and PNG for slides (figures/fig_algo_*.svg)
and as page-themed SVG for results.html (figures/inline_algo_*.svg):
  levels : which loop sits inside which (run > advance > coupled_iteration)
  run    : Chart A, one model run, steps (1)-(13), function run()
  step   : Chart B, one time step, steps (5)-(9), function advance()
Step numbers match the '# (n)' comments in bemidji_lnapl.py and solver_core.js.
Equation tags [s.u.n] follow docs.html section numbering."""
from html import escape

KINDS = ['term', 'io', 'proc', 'pre', 'dec', 'frame1', 'frame2', 'frame3']
LIGHT = {'term': ('#EFEFEF', '#5E5E5E', '#2C2C2C', '#444444'), 'io': ('#E6F1FB', '#185FA5', '#042C53', '#0C447C'),
         'proc': ('#EEEDFE', '#534AB7', '#26215C', '#3C3489'), 'pre': ('#EAF3DE', '#3B6D11', '#173404', '#27500A'),
         'dec': ('#FAEEDA', '#854F0B', '#412402', '#633806'),
         'frame1': ('#F6F5F0', '#5E5E5E', '#2C2C2C', '#444444'), 'frame2': ('#EAF3DE', '#3B6D11', '#173404', '#27500A'),
         'frame3': ('#EEEDFE', '#534AB7', '#26215C', '#3C3489')}
VARS = {k: tuple(f'var(--fc-{k}-{c})' for c in 'fstu') for k in KINDS}
CSS_VARS = {  # light, dark pairs for the page
 'term': [('#EFEFEF', '#2C2C2C'), ('#5E5E5E', '#B3B3B3'), ('#2C2C2C', '#EFEFEF'), ('#444444', '#D1D1D1')],
 'io': [('#E6F1FB', '#042C53'), ('#185FA5', '#85B7EB'), ('#042C53', '#E6F1FB'), ('#0C447C', '#B5D4F4')],
 'proc': [('#EEEDFE', '#26215C'), ('#534AB7', '#AFA9EC'), ('#26215C', '#EEEDFE'), ('#3C3489', '#CECBF6')],
 'pre': [('#EAF3DE', '#173404'), ('#3B6D11', '#97C459'), ('#173404', '#EAF3DE'), ('#27500A', '#C0DD97')],
 'dec': [('#FAEEDA', '#412402'), ('#854F0B', '#EF9F27'), ('#412402', '#FAEEDA'), ('#633806', '#FAC775')],
 'frame1': [('#F6F5F0', '#23221F'), ('#5E5E5E', '#B3B3B3'), ('#2C2C2C', '#EFEFEF'), ('#444444', '#D1D1D1')],
 'frame2': [('#EAF3DE', '#173404'), ('#3B6D11', '#97C459'), ('#173404', '#EAF3DE'), ('#27500A', '#C0DD97')],
 'frame3': [('#EEEDFE', '#26215C'), ('#534AB7', '#AFA9EC'), ('#26215C', '#EEEDFE'), ('#3C3489', '#CECBF6')]}

def css_block():
    out = []
    for k, cols in CSS_VARS.items():
        for c, (l, d) in zip('fstu', cols):
            out.append(f'--fc-{k}-{c}:light-dark({l},{d})')
    return ':root{' + ';'.join(out) + '}'

class Chart:
    def __init__(self, mode, W, H, title, desc):
        self.C = LIGHT if mode == 'file' else VARS
        self.ink = '#2C2C2A' if mode == 'file' else 'var(--ink)'
        self.mut = '#5F5E5A' if mode == 'file' else 'var(--muted)'
        self.o = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="100%" role="img" font-family="Times New Roman, Georgia, serif" style="max-width:{W}px">',
                  f'<title>{escape(title)}</title><desc>{escape(desc)}</desc>',
                  f'<defs><marker id="fa{id(self)}" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse"><path d="M2 1L8 5L2 9" fill="none" stroke="{self.ink}" stroke-width="1.5"/></marker></defs>']
        if mode == 'file': self.o.append(f'<rect width="{W}" height="{H}" fill="#FAF9F6"/>')
        self.mk = f'url(#fa{id(self)})'
    def text(self, x, y, s, size=13, color=None, weight=None, anchor='start', mono=False):
        f = ' font-family="Consolas, Menlo, monospace"' if mono else ''
        w = f' font-weight="{weight}"' if weight else ''
        self.o.append(f'<text x="{x}" y="{y}" font-size="{size}" fill="{color or self.ink}" text-anchor="{anchor}"{w}{f}>{escape(s)}</text>')
    def shape(self, kind, cx, y, w, h, lines, center=None):
        """lines: list of (text, style) with style 'title', 'body' or 'code'."""
        f, s, t, u = self.C[kind]; x = cx - w / 2
        if kind == 'term': self.o.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{h/2}" fill="{f}" stroke="{s}" stroke-width="1.2"/>')
        elif kind == 'io':
            k = 14; self.o.append(f'<polygon points="{x+k},{y} {x+w},{y} {x+w-k},{y+h} {x},{y+h}" fill="{f}" stroke="{s}" stroke-width="1.2"/>')
        elif kind == 'proc': self.o.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="2" fill="{f}" stroke="{s}" stroke-width="1.2"/>')
        elif kind == 'pre':
            self.o.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="2" fill="{f}" stroke="{s}" stroke-width="1.6"/>')
            for xx in (x + 10, x + w - 10): self.o.append(f'<line x1="{xx}" y1="{y}" x2="{xx}" y2="{y+h}" stroke="{s}" stroke-width="1.2"/>')
        elif kind == 'dec': self.o.append(f'<polygon points="{cx},{y} {x+w},{y+h/2} {cx},{y+h} {x},{y+h/2}" fill="{f}" stroke="{s}" stroke-width="1.2"/>')
        centered = center if center is not None else kind in ('term', 'dec', 'io')
        n = len(lines); lh = [17 if st == 'title' else 16 for _, st in lines]; tot = sum(lh)
        yy = y + h / 2 - tot / 2 + 12
        tx = cx if centered else x + (20 if kind == 'pre' else 12)
        for (s_, st), l in zip(lines, lh):
            self.text(tx, yy, s_, 15 if st == 'title' else (12 if st == 'code' else 13), t if st == 'title' else u,
                      'bold' if st == 'title' else None, 'middle' if centered else 'start', st == 'code')
            yy += l
    def line(self, pts, arrow=True, dash=False):
        d = 'M' + ' L'.join(f'{a} {b}' for a, b in pts)
        self.o.append(f'<path d="{d}" fill="none" stroke="{self.ink}" stroke-width="1.1"{" stroke-dasharray=\"5 4\"" if dash else ""}{" marker-end=\"" + self.mk + "\"" if arrow else ""}/>')
    def svg(self): return '\n'.join(self.o + ['</svg>'])

def heading(c, title, subs, y=30):
    c.text(30, y, title, 19, None, 'bold'); y += 24
    for t in subs:
        c.text(30, y, t, 13.5, c.mut); y += 19
    return y + 14

# ---------------- levels
def levels(mode):
    W, H = 920, 420
    c = Chart(mode, W, H, 'Three nested levels of the solver', 'run() loops over time steps. Each time step calls advance(), which loops over Picard passes. Each pass calls coupled_iteration() once to evaluate coefficients, assemble and solve one linear system.')
    def frame(kind, x, y, w, h, title, sub):
        f, s, t, u = c.C[kind]
        c.o.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="10" fill="{f}" stroke="{s}" stroke-width="1.2" stroke-dasharray="6 4"/>')
        c.text(x + 16, y + 24, title, 15, t, 'bold'); c.text(x + 16, y + 42, sub, 13, u)
    y0 = heading(c, 'How the loops nest', ['Each box runs entirely inside the one around it. Docs section 6 explains each level: 6.3 why the steps are implicit, 6.4 why they need Picard passes.']) - 20
    c.o.append(f'<g transform="translate(0,{y0})">')
    frame('frame1', 20, 20, 880, 290, 'Level 1: run()  ·  Chart A, steps (1) to (13)', 'Once per simulation. Time loop: 313 accepted steps plus 12 retries for the 10-year default run.')
    frame('frame2', 50, 80, 820, 200, 'Level 2: advance()  ·  Chart B, steps (5) to (9)', 'Once per time step. Picard loop: 1 to 15 passes until the heads stop changing, about 6 on average.')
    frame('frame3', 80, 140, 760, 115, 'Level 3: coupled_iteration()  ·  steps (6) to (8)', 'Once per Picard pass, 1,993 times in the default run.')
    for i, (lab, sub) in enumerate([('(6) Coefficients', 'S, C, kr at the guess'), ('(7) Assemble', '2N × 2N matrix'), ('(8) Solve', 'one linear system')]):
        c.shape('proc', 230 + i * 230, 192, 190, 50, [(lab, 'title'), (sub, 'body')], center=True)
        if i < 2: c.line([(325 + i * 230, 217), (365 + i * 230, 217)])
    c.o.append('</g>')
    return c.svg()

# ---------------- chart A: run()
def chart_run(mode):
    W = 920; cx = 280; w = 420
    c = Chart(mode, W, 1400, 'Chart A: one model run, function run()', 'Start, read inputs, set up, initial state, then the time loop: choose the time step, set boundary values, solve the time step (Chart B), check it, accept and record, repeat until the end time, then write output.')
    y = heading(c, 'Chart A. One model run: run() in bemidji_lnapl.py and solver_core.js', [
        'Time scheme: fully implicit (backward Euler). Every flux is evaluated at the new time t + Δt [3.2.1], so each',
        'step is a nonlinear system for the new heads, solved by Picard iteration in Chart B. Stable for any Δt (docs 4.3).']); nodes = {}
    def put(key, kind, h, lines, wd=w, gap=34, center=None):
        nonlocal y
        nodes[key] = (y, h, wd); c.shape(kind, cx, y, wd, h, lines, center); y += h + gap
    put('start', 'term', 44, [('Start: run(params, options)', 'title')], 320)
    put('in', 'io', 58, [('Input: parameters and options', 'title'), ('defaults.json or page settings, Panel 2 k field', 'body')])
    put('p1', 'proc', 74, [('(1) Set up grid and properties', 'title'), ('cells, faces, K [2.2.3], harmonic face K [3.1.1]', 'body'), ('py Model.__init__ · js buildModel · docs 3.1, 4.2', 'code')])
    put('p2', 'proc', 74, [('(2) Initial state', 'title'), ('hydrostatic water, no oil, ψo = ψo* [2.4.9]', 'body'), ('py Model.initial_state · js run · docs 2.3, 2.4', 'code')])
    put('p3', 'proc', 74, [('(3) Choose the time step Δt', 'title'), ('≤ 0.5 d during the spill, ≤ 30 d after, hit output times', 'body'), ('py run · js run · docs 3.3, 4.3', 'code')])
    put('p4', 'proc', 74, [('(4) Boundary values at t + Δt', 'title'), ('side heads [5.1.3], spill source, immobile oil', 'body'), ('py field_bc · js boundaryHead · docs 3.3, 4.2', 'code')])
    put('pre', 'pre', 74, [('(5)–(9) Solve the time step', 'title'), ('nonlinear implicit system, Picard loop in Chart B', 'body'), ('py advance · js advance · docs 4.4', 'code')])
    put('d10', 'dec', 116, [('(10) Converged and', 'title'), ('every ΔS ≤ 0.2?', 'title')], 300, 34)
    put('p11', 'proc', 74, [('(11) Accept the step', 'title'), ('update S, trap oil [5.1.2], t = t + Δt, adapt Δt', 'body'), ('py run · js run · docs 3.3, 5.1', 'code')])
    put('p12', 'proc', 74, [('(12) Record', 'title'), ('oil mass balance (V3), snapshots at output times', 'body'), ('py run, _snapshot · js run · case study page', 'code')])
    put('d12', 'dec', 100, [('t < t_end?', 'title')], 240, 34)
    put('out', 'io', 58, [('(13) Output', 'title'), ('fields, 015 profile, mass history, statistics', 'body')])
    put('end', 'term', 44, [('End', 'title')], 200, 20)
    H = y + 70
    keys = list(nodes)
    for a, b in zip(keys, keys[1:]):
        ya, ha, _ = nodes[a]; yb = nodes[b][0]; c.line([(cx, ya + ha), (cx, yb - 2)])
    yd, hd, wd = nodes['d10']; c.text(cx + 8, yd + hd + 20, 'Yes', 12, c.mut)
    yd2, hd2, wd2 = nodes['d12']; c.text(cx + 8, yd2 + hd2 + 20, 'No', 12, c.mut)
    # retry: d10 right vertex -> halve box -> up to p4 right side
    mid = yd + hd / 2; bx0 = 560
    c.text(cx + wd / 2 + 8, mid - 8, 'No', 12, c.mut)
    c.line([(cx + wd / 2, mid), (bx0 - 2, mid)])
    c.shape('proc', bx0 + 100, mid - 30, 200, 60, [('Halve Δt, retry', 'title'), ('counts a cut', 'body')], center=True)
    y4, h4, _ = nodes['p4']
    c.line([(bx0 + 100, mid - 30), (bx0 + 100, y4 + h4 / 2), (cx + w / 2 + 2, y4 + h4 / 2)])
    # time loop: d12 right vertex -> rail x=840 -> up to p3
    m2 = yd2 + hd2 / 2; y3, h3, _ = nodes['p3']
    c.text(cx + wd2 / 2 + 8, m2 - 8, 'Yes: next time step', 12, c.mut)
    c.line([(cx + wd2 / 2, m2), (850, m2), (850, y3 + h3 / 2), (cx + w / 2 + 2, y3 + h3 / 2)])
    # loop labels
    c.text(858, (y3 + m2) / 2, 'Time', 12, c.mut, 'bold'); c.text(858, (y3 + m2) / 2 + 15, 'loop', 12, c.mut, 'bold')
    c.text(bx0 + 108, (y4 + h4 / 2 + mid - 30) / 2, 'Retry', 12, c.mut, 'bold')
    legend(c, 40, H - 40)
    c.o = [x.replace('viewBox="0 0 920 1400"', f'viewBox="0 0 920 {H}"').replace('height="1400"', f'height="{H}"') for x in c.o]
    return c.svg()

# ---------------- chart B: advance()
def chart_step(mode):
    W = 920; cx = 280; w = 420
    c = Chart(mode, W, 1200, 'Chart B: one time step, function advance()', 'Called by step 5 to 9 of Chart A. First guess, then repeated Picard passes: coefficients, assemble, solve, limit the change, test convergence. Returns converged, or not converged after 15 passes.')
    y = heading(c, 'Chart B. One time step: advance() and coupled_iteration()', [
        'Solves the backward Euler equations of one step [3.2.1]. K kr and C depend on the unknown heads, so they are',
        'frozen at a guess, the linear system is solved, and the guess is updated until it stops changing (docs 4.4).']); nodes = {}
    def put(key, kind, h, lines, wd=w, gap=34):
        nonlocal y
        nodes[key] = (y, h, wd); c.shape(kind, cx, y, wd, h, lines); y += h + gap
    put('start', 'term', 44, [('Enter advance(), called by Chart A (5)–(9)', 'title')], 400)
    put('p5', 'proc', 74, [('(5) First guess, pass m = 1', 'title'), ('old heads plus last step change, scaled by Δt', 'body'), ('py advance · js advance · docs 3.3', 'code')])
    put('p6', 'proc', 74, [('(6) Coefficients at the guess', 'title'), ('S [2.4.4], [2.4.5], C [3.2.2], kr [2.5.1] [2.5.2], immobile oil', 'body'), ('py sat_jacobian · js satJac · docs 2.4, 3.2, 5.1', 'code')])
    put('p7', 'proc', 74, [('(7) Assemble the 2N × 2N system', 'title'), ('storage [3.2.1], face fluxes [4.2.1], upstream kr [3.2.3]', 'body'), ('py coupled_iteration · js coupledIteration · docs 4.2', 'code')])
    put('p8', 'proc', 74, [('(8) Solve the linear system', 'title'), ('Python sparse direct, browser BiCGSTAB + ILU(0)', 'body'), ('py spsolve · js bicgstab · docs 3.4, 4.4', 'code')])
    put('p9', 'proc', 74, [('(9) Limit the change', 'title'), ('cap |Δψ| at 1 m, enforce ψo ≥ ψo*', 'body'), ('py advance · js advance · docs 3.3', 'code')])
    put('d9', 'dec', 130, [('(9) Converged?', 'title'), ('|Δψ| < 0.0001 m or', 'body'), ('|ΔS| < 0.00001', 'body')], 300)
    put('ret1', 'term', 50, [('Return: converged', 'title'), ('to Chart A (10)', 'body')], 260, 20)
    H = y + 70
    keys = list(nodes)
    for a, b in zip(keys, keys[1:]):
        ya, ha, _ = nodes[a]; yb = nodes[b][0]; c.line([(cx, ya + ha), (cx, yb - 2)])
    yd, hd, wd = nodes['d9']; c.text(cx + 8, yd + hd + 18, 'Yes', 12, c.mut)
    mid = yd + hd / 2; cx2 = 700
    c.text(cx + wd / 2 + 8, mid - 8, 'No', 12, c.mut)
    c.line([(cx + wd / 2, mid), (cx2 - 110 - 2, mid)])
    c.shape('dec', cx2, mid - 55, 220, 110, [('m < 15?', 'title')])
    y6, h6, _ = nodes['p6']
    c.text(cx2 + 8, mid - 62, 'Yes: m = m + 1', 12, c.mut)
    c.line([(cx2, mid - 55), (cx2, y6 + h6 / 2), (cx + w / 2 + 2, y6 + h6 / 2)])
    c.text(cx2 - 92, (y6 + h6 / 2 + mid) / 2, 'Picard loop', 12, c.mut, 'bold')
    c.text(cx2 + 8, mid + 72, 'No', 12, c.mut)
    yr = nodes['ret1'][0]
    c.line([(cx2, mid + 55), (cx2, yr - 2)])
    c.shape('term', cx2, yr, 260, 50, [('Return: not converged', 'title'), ('Chart A (10) halves Δt', 'body')])
    legend(c, 40, H - 40)
    c.o = [x.replace('viewBox="0 0 920 1200"', f'viewBox="0 0 920 {H}"').replace('height="1200"', f'height="{H}"') for x in c.o]
    return c.svg()

def legend(c, x, y):
    c.text(x, y - 16, 'Symbols (ISO 5807)', 12, c.mut, 'bold')
    items = [('term', 'Start or end'), ('io', 'Input or output'), ('proc', 'Process'), ('pre', 'Subroutine, own chart'), ('dec', 'Decision')]
    for kind, name in items:
        f, s, t, u = c.C[kind]
        if kind == 'term': c.o.append(f'<rect x="{x}" y="{y-6}" width="34" height="18" rx="9" fill="{f}" stroke="{s}"/>')
        elif kind == 'io': c.o.append(f'<polygon points="{x+6},{y-6} {x+34},{y-6} {x+28},{y+12} {x},{y+12}" fill="{f}" stroke="{s}"/>')
        elif kind == 'proc': c.o.append(f'<rect x="{x}" y="{y-6}" width="34" height="18" rx="2" fill="{f}" stroke="{s}"/>')
        elif kind == 'pre': c.o.append(f'<rect x="{x}" y="{y-6}" width="34" height="18" rx="2" fill="{f}" stroke="{s}"/><line x1="{x+5}" y1="{y-6}" x2="{x+5}" y2="{y+12}" stroke="{s}"/><line x1="{x+29}" y1="{y-6}" x2="{x+29}" y2="{y+12}" stroke="{s}"/>')
        else: c.o.append(f'<polygon points="{x+17},{y-8} {x+34},{y+3} {x+17},{y+14} {x},{y+3}" fill="{f}" stroke="{s}"/>')
        c.text(x + 42, y + 7, name, 12, c.mut)
        x += 42 + len(name) * 6.5 + 24

if __name__ == '__main__':
    for name, fn in [('levels', levels), ('run', chart_run), ('step', chart_step)]:
        open(f'figures/fig_algo_{name}.svg', 'w').write(fn('file'))
        open(f'figures/inline_algo_{name}.svg', 'w').write(fn('inline'))
    open('figures/flowchart_vars.css', 'w').write(css_block())
    print('ok')
