"""cite.py: numbered references and superscript cross-references for the Bemidji pages.

One reference list (REFS) is shared by docs.html, results.html and index.html, so a
number means the same source on every page. add_citations() puts a superscript
number after the first mention of a source in each section (h2) of a page. The
number links to the entry in the docs References section, and hovering it shows the
full reference. Text inside equations, code, links, headings, scripts and SVG is
left alone. references_html() writes the numbered list.
"""
import html
import re

# (key, full reference, mention patterns). Order sets the numbers.
REFS = [
    ("L25", "CE173 Groundwater and Seepage, UC Berkeley, Fall 2026. Lecture 25, Movement of Separate Phase "
            "(multiphase flow equations, capillary pressure, spreading coefficient, residual saturation).",
     [r"Lecture 25"]),
    ("L26", "CE173 Groundwater and Seepage, UC Berkeley, Fall 2026. Lecture 26, Saturated-Unsaturated Groundwater "
            "Flow Modeling (unsaturated flow equation, characteristic curves, van Genuchten).",
     [r"Lecture 26"]),
    ("L22", "CE173 Groundwater and Seepage, UC Berkeley, Fall 2026. Lecture 22, Numerical Modeling "
            "(finite differences, five-point stencil, harmonic interblock K, MODFLOW).",
     [r"Lecture 22"]),
    ("USGS", "Herkelrath, W.N., Essaid, H.I., and Dillard, L.A. (1998). Estimating Multiphase Hydraulic Properties "
             "at a Crude-Oil Spill Site. USGS poster, Panels 1 to 4, web version.",
     [r"USGS posters?", r"USGS Panels?(?: \d)?",
      r"Herkelrath(?:,? (?:W\.N\.,? )?Essaid(?:,? H\.I\.)?,? and Dillard(?:,? L\.A\.)?)?"]),
    ("E93", "Essaid, H.I., Herkelrath, W.N., and Hess, K.M. (1993). Simulation of fluid distributions observed at a "
            "crude oil spill site incorporating hysteresis, oil entrapment, and spatial variability of hydraulic "
            "properties. Water Resources Research, 29(6), 1753-1770. https://doi.org/10.1029/93WR00370",
     [r"Essaid et al\.,? \(?1993\)?", r"Essaid"]),
    ("D97", "Dillard, L.A., Essaid, H.I., and Herkelrath, W.N. (1997). Multiphase flow modeling of a crude-oil spill "
            "site with a bimodal permeability distribution. Water Resources Research, 33(7), 1617-1632.",
     [r"Dillard"]),
    ("E11", "Essaid, H.I., Bekins, B.A., Herkelrath, W.N., and Delin, G.N. (2011). Crude oil at the Bemidji site: "
            "25 years of monitoring, modeling, and understanding. Ground Water, 49(5), 706-726.",
     [r"Essaid et al\.,? \(?2011\)?"]),
    ("NG15", "Ng, G.-H.C., Bekins, B.A., Cozzarelli, I.M., Baedecker, M.J., Bennett, P.C., Amos, R.T., and Herkelrath, W.N. (2015). "
             "Reactive transport modeling of geochemical controls on secondary water quality impacts at a crude oil spill site near "
             "Bemidji, MN. Water Resources Research, 51, 4156-4183. https://doi.org/10.1002/2015WR016964",
     [r"Ng et al\.,? \(?2015\)?"]),
    ("H94", "Huyakorn, P.S., Wu, Y.S., and Park, N.S. (1994). An improved sharp-interface model for assessing NAPL contamination "
            "and remediation of groundwater systems. Journal of Contaminant Hydrology, 16(3), 203-234. Table 6, Bemidji parameters.",
     [r"Huyakorn et al\.,? \(?1994\)?"]),
    ("P87", "Parker, J.C., Lenhard, R.J., and Kuppusamy, T. (1987). A parametric model for constitutive properties "
            "governing multiphase flow in porous media. Water Resources Research, 23(4), 618-624.",
     [r"Parker et al\.,? \(?1987\)?", r"Parker"]),
    ("LP88", "Lenhard, R.J., and Parker, J.C. (1988). Experimental validation of the theory of extending two-phase "
             "saturation-pressure relations to three-fluid phase systems for monotonic drainage paths. "
             "Water Resources Research, 24(3), 373-380.",
     [r"Lenhard and Parker"]),
    ("L68", "Land, C.S. (1968). Calculation of imbibition relative permeability for two- and three-phase flow from "
            "rock properties. SPE Journal, 8(2), 149-156.",
     [r"Land \(?1968\)?", r"Land(?:'s)? (?:trapping|entrapment|model)"]),
    ("C90", "Celia, M.A., Bouloutas, E.T., and Zarba, R.L. (1990). A general mass-conservative numerical solution "
            "for the unsaturated flow equation. Water Resources Research, 26(7), 1483-1496.",
     [r"Celia et al\.,? \(?1990\)?", r"Celia"]),
    ("M76", "Mualem, Y. (1976). A new model for predicting the hydraulic conductivity of unsaturated porous media. "
            "Water Resources Research, 12(3), 513-522.",
     [r"Mualem(?:'s)?(?: \(1976\))?"]),
    ("VG80", "van Genuchten, M.Th. (1980). A closed-form equation for predicting the hydraulic conductivity of "
             "unsaturated soils. Soil Science Society of America Journal, 44, 892-898.",
     [r"van Genuchten(?: \(?1980\)?)?"]),
    ("MPR14", "Gunderson, D. (2014, June 4). Bemidji oil spill site research. MPR News. "
              "https://www.mprnews.org/story/2014/06/03/bemidji-oil-spill-site-research",
     [r"MPR News"]),
    ("BL42", "Buckley, S.E., and Leverett, M.C. (1942). Mechanism of fluid displacement in sands. "
             "Transactions of the AIME, 146, 107-116.",
     [r"Buckley-Leverett"]),
]
NUM = {k: i + 1 for i, (k, _, _) in enumerate(REFS)}

SKIP = {"script", "style", "code", "pre", "a", "h1", "h2", "h3", "title", "svg", "button", "textarea",
        "select", "option", "summary", "sup", "label"}
VOID = {"br", "img", "input", "meta", "link", "hr", "source", "col", "area", "base", "wbr", "path",
        "rect", "circle", "line", "polyline", "polygon", "use", "stop"}

CSS = """
sup.cite{font-size:0.72em;line-height:0;vertical-align:super;margin-left:1px}
sup.cite a{text-decoration:none;color:#0072B2;font-weight:600;position:relative}
sup.cite a:hover,sup.cite a:focus{text-decoration:underline}
sup.cite a::after{content:attr(data-ref);position:absolute;left:50%;bottom:1.9em;transform:translateX(-50%);
 width:max-content;max-width:min(26em,80vw);white-space:normal;padding:6px 9px;border-radius:5px;
 background:#2C2C2A;color:#FAF9F6;font:400 12.5px/1.4 Georgia,'Times New Roman',serif;
 box-shadow:0 2px 8px rgba(0,0,0,.25);opacity:0;pointer-events:none;transition:opacity .12s;z-index:50;text-align:left}
sup.cite a:hover::after,sup.cite a:focus::after{opacity:1}
ol.refs li:target{background:rgba(0,114,178,.12);border-radius:3px}
@media print{sup.cite a::after{display:none}}
"""


def _sup(key, base):
    n = NUM[key]
    full = html.escape(REFS[n - 1][1], quote=True)
    return (f'<sup class="cite"><a href="{base}#ref-{n}" data-ref="[{n}] {full}" '
            f'aria-label="Reference {n}: {full}">{n}</a></sup>')


def _skipping(stack):
    for name, cls in stack:
        if name in SKIP:
            return True
        if name in ("span", "div") and (cls in ("m",) or cls.startswith("eq")):
            return True
        if name == "ol" and cls == "refs":
            return True
    return False


def add_citations(page, base=""):
    """Insert superscript citations into page HTML. base is '' on docs.html, 'docs.html' elsewhere."""
    pats = []
    for key, _, ps in REFS:
        for p in ps:
            pats.append((key, re.compile(r"(?<![\w-])(" + p + r")(?![\w-])")))
    toks = re.split(r"(<[^>]+>)", page)
    stack, cited = [], set()
    out = []
    for t in toks:
        if t.startswith("<"):
            m = re.match(r"<\s*(/)?\s*([a-zA-Z0-9]+)([^>]*)>", t)
            if m:
                closing, name = m.group(1), m.group(2).lower()
                if name == "h2" and not closing:
                    cited = set()
                if name == "a" and not closing:
                    rm = re.search(r'#ref-(\d+)"', t)
                    if rm and int(rm.group(1)) <= len(REFS):
                        cited.add(REFS[int(rm.group(1)) - 1][0])
                if closing:
                    for i in range(len(stack) - 1, -1, -1):
                        if stack[i][0] == name:
                            del stack[i:]
                            break
                elif name not in VOID and not t.rstrip().endswith("/>"):
                    cm = re.search(r'class\s*=\s*["\']([^"\']*)["\']', m.group(3))
                    stack.append((name, cm.group(1) if cm else ""))
            out.append(t)
            continue
        if not t.strip() or _skipping(stack):
            out.append(t)
            continue
        # find the earliest uncited match repeatedly
        res, pos = [], 0
        while True:
            best = None
            for key, rx in pats:
                mm = rx.search(t, pos)
                if mm and (best is None or mm.start() < best[1].start() or (mm.start() == best[1].start() and mm.end() > best[1].end())):
                    best = (key, mm)
            if not best:
                break
            key, mm = best
            end = mm.end()
            if key in cited:              # already cited in this section: consume the mention, no number
                res.append(t[pos:end])
                pos = end
                continue
            # place after a closing parenthesis or year that directly follows
            tail = re.match(r"(?:'s)?(?: \(\d{4}\))?\)?", t[end:])
            end += tail.end() if tail else 0
            res.append(t[pos:end] + _sup(key, base))
            cited.add(key)
            pos = end
        res.append(t[pos:])
        out.append("".join(res))
    return "".join(out)


def references_html():
    items = "\n".join(f'<li id="ref-{i + 1}">{html.escape(r[1])}</li>' for i, r in enumerate(REFS))
    return f'<ol class="refs" style="font-size:15px">\n{items}\n</ol>'


def explicit(page, base=""):
    """Replace [[cite:KEY]] or [[cite:K1,K2]] markers with superscript numbers."""
    def one(m):
        keys = [k.strip() for k in m.group(1).split(",")]
        return "".join(_sup(k, base) for k in keys).replace("</sup><sup class=\"cite\">", ",")
    return re.sub(r"\[\[cite:([A-Za-z0-9_, ]+)\]\]", one, page)


def apply(page, base=""):
    """Add the CSS, the citations and (on docs) the numbered list in place of __REFERENCES__."""
    page = page.replace("</style>", CSS + "</style>", 1)
    page = explicit(page, base)
    page = page.replace("__REFERENCES__", references_html())
    return add_citations(page, base)
