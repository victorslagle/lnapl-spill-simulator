// Site location maps for the Bemidji LNAPL model. Census boundaries from us-atlas (TopoJSON, 1:10m).
// mode 'file': fixed colors for slides. mode 'inline': CSS variables for the themed page.
const fs = require('fs'), topo = require('topojson-client'), d3 = require('d3-geo');
const states = JSON.parse(fs.readFileSync('node_modules/us-atlas/states-albers-10m.json'));
const counties = JSON.parse(fs.readFileSync('node_modules/us-atlas/counties-10m.json'));
const SITE = [-95.091, 47.574], BEMIDJI = [-94.880, 47.474];   // site: center of the USGS data-release bounding box
const MSP = [-93.265, 44.978], DULUTH = [-92.100, 46.787];
const pal = mode => mode === 'file'
  ? {bg:'#FAF9F6', land:'#E9E7E1', line:'#9A9890', hl:'#BBD4EE', hls:'#185FA5', hl2:'#F2C3A8', hl2s:'#B5470A', ink:'#2C2C2A', mut:'#5F5E5A', site:'#B5470A'}
  : {bg:'none', land:'var(--map-land)', line:'var(--map-line)', hl:'var(--map-hl)', hls:'var(--map-hls)', hl2:'var(--map-hl2)', hl2s:'var(--map-hl2s)', ink:'var(--ink)', mut:'var(--muted)', site:'var(--map-site)'};
const font = 'font-family="Times New Roman, Georgia, serif"';
const HALO = c => ` paint-order="stroke" stroke="${c.bg==='none'?'var(--bg)':c.bg}" stroke-width="3" stroke-linejoin="round"`;
const star = (x, y, r, fill, stroke) => { const p = []; for (let i = 0; i < 10; i++) { const a = -Math.PI/2 + i*Math.PI/5, rr = i%2 ? r*0.45 : r; p.push((x+rr*Math.cos(a)).toFixed(1)+','+(y+rr*Math.sin(a)).toFixed(1)); } return `<polygon points="${p.join(' ')}" fill="${fill}" stroke="${stroke}" stroke-width="1"/>`; };

function usMap(mode){
  const c = pal(mode), W = 975, H = 704, T = 66;
  // states-albers is pre-projected to 975 x 610 (geoAlbersUsa, scale 1300)
  const path = d3.geoPath(), proj = d3.geoAlbersUsa().scale(1300).translate([487.5, 305]);
  const st = topo.feature(states, states.objects.states).features;
  const mn = st.find(f => f.id === '27'), mesh = topo.mesh(states, states.objects.states, (a,b)=>a!==b), outline = topo.mesh(states, states.objects.states, (a,b)=>a===b);
  const [sx, sy] = proj(SITE), b = path.bounds(mn);
  const o = [`<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 ${W} ${H}" width="100%" role="img" ${font}><title>United States with Minnesota highlighted</title><desc>Map of the 48 contiguous states, Alaska and Hawaii, with Minnesota shaded and the Bemidji research site marked in its north-central part.</desc>`];
  if (c.bg !== 'none') o.push(`<rect width="${W}" height="${H}" fill="${c.bg}"/>`);
  o.push(`<g transform="translate(0,${T})">`);
  for (const f of st) o.push(`<path d="${path(f)}" fill="${f.id==='27'?c.hl:c.land}" stroke="${f.id==='27'?c.hls:'none'}" stroke-width="${f.id==='27'?1.6:0}"/>`);
  o.push(`<path d="${path(mesh)}" fill="none" stroke="${c.line}" stroke-width="0.7"/>`);
  o.push(`<path d="${path(outline)}" fill="none" stroke="${c.ink}" stroke-width="1.4" stroke-linejoin="round"/>`);   // national perimeter and coastline
  o.push(`<rect x="${(b[0][0]-6).toFixed(1)}" y="${(b[0][1]-6).toFixed(1)}" width="${(b[1][0]-b[0][0]+12).toFixed(1)}" height="${(b[1][1]-b[0][1]+12).toFixed(1)}" fill="none" stroke="${c.hls}" stroke-width="1.2" stroke-dasharray="5 3"/>`);
  o.push(star(sx, sy, 8, c.site, c.bg==='none'?'var(--bg)':c.bg));
  o.push(`<text${HALO(c)} x="${(b[1][0]+52).toFixed(1)}" y="${(b[0][1]+4).toFixed(1)}" font-size="30" font-weight="bold" fill="${c.hls}">Minnesota</text>`);
  o.push(star(b[1][0]+60, b[0][1]+25, 8, c.site, 'none') + `<text${HALO(c)} x="${(b[1][0]+72).toFixed(1)}" y="${(b[0][1]+32).toFixed(1)}" font-size="22" fill="${c.ink}">Bemidji research site</text>`);
  o.push('</g>');
  o.push(`<text${HALO(c)} x="20" y="34" font-size="30" font-weight="bold" fill="${c.ink}">United States</text><text${HALO(c)} x="20" y="66" font-size="22" fill="${c.mut}">Minnesota shaded, box shows the next map</text>`);
  o.push(`<text${HALO(c)} x="20" y="${H-10}" font-size="17" fill="${c.mut}">Albers equal-area (U.S.). Boundaries: U.S. Census Bureau cartographic files via us-atlas.</text></svg>`);
  return o.join('\n');
}

function mnMap(mode){
  const c = pal(mode), W = 760, H = 820;
  const all = topo.feature(counties, counties.objects.counties).features;
  const mnC = all.filter(f => f.id.startsWith('27'));
  const mnS = topo.feature(counties, counties.objects.states).features.find(f => f.id === '27');
  const proj = d3.geoConicEqualArea().parallels([45, 48]).rotate([94.3, 0]).fitExtent([[30, 70], [470, 790]], mnS);
  const path = d3.geoPath(proj);
  const belt = mnC.find(f => f.id === '27007');
  const P = ll => proj(ll).map(v => +v.toFixed(1));
  const [sx, sy] = P(SITE), [bx, by] = P(BEMIDJI), [mx, my] = P(MSP), [dx, dy] = P(DULUTH);
  const o = [`<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 ${W} ${H}" width="100%" role="img" ${font}><title>Minnesota counties with Beltrami County highlighted</title><desc>Map of Minnesota counties with Beltrami County shaded, the city of Bemidji and the research site marked, and an inset zoomed on the site area.</desc>`];
  if (c.bg !== 'none') o.push(`<rect width="${W}" height="${H}" fill="${c.bg}"/>`);
  o.push(`<text${HALO(c)} x="30" y="40" font-size="30" font-weight="bold" fill="${c.ink}">Minnesota</text><text${HALO(c)} x="30" y="70" font-size="21" fill="${c.mut}">Beltrami County shaded, box shows the inset</text>`);
  for (const f of mnC) o.push(`<path d="${path(f)}" fill="${f.id==='27007'?c.hl2:c.hl}" stroke="${c.line}" stroke-width="0.5"/>`);
  o.push(`<path d="${path(mnS)}" fill="none" stroke="${c.hls}" stroke-width="1.4"/>`);
  o.push(`<path d="${path(belt)}" fill="none" stroke="${c.hl2s}" stroke-width="1.6"/>`);
  // inset box around the site, about 30 km wide
  const box = [[-95.45, 47.73], [-94.70, 47.36]].map(P);
  o.push(`<rect x="${box[0][0]}" y="${box[0][1]}" width="${(box[1][0]-box[0][0]).toFixed(1)}" height="${(box[1][1]-box[0][1]).toFixed(1)}" fill="none" stroke="${c.ink}" stroke-width="1.2"/>`);
  for (const [x,y,lab,dxl] of [[mx,my,'Minneapolis–St. Paul',8],[dx,dy,'Duluth',8]]) o.push(`<circle cx="${x}" cy="${y}" r="3.5" fill="${c.ink}"/><text${HALO(c)} x="${x+dxl}" y="${y+5}" font-size="18" fill="${c.ink}">${lab}</text>`);
  o.push(`<text${HALO(c)} x="${P([-95.5,48.25])[0]}" y="${P([-95.5,48.25])[1]}" font-size="18" font-weight="bold" fill="${c.hl2s}" text-anchor="middle">Beltrami</text>`);
  // inset: site area zoom
  const ix = 490, iy = 125, iw = 250, ih = 250;
  const ip = d3.geoConicEqualArea().parallels([45, 48]).rotate([94.3, 0]).fitExtent([[ix, iy], [ix+iw, iy+ih]], {type:'Feature', geometry:{type:'Polygon', coordinates:[[[-95.45,47.73],[-94.70,47.73],[-94.70,47.36],[-95.45,47.36],[-95.45,47.73]]]}});
  const ipath = d3.geoPath(ip);
  o.push(`<defs><clipPath id="ic${mode}"><rect x="${ix}" y="${iy}" width="${iw}" height="${ih}"/></clipPath></defs>`);
  o.push(`<rect x="${ix}" y="${iy}" width="${iw}" height="${ih}" fill="${c.hl}" stroke="${c.ink}" stroke-width="1.2"/>`);
  o.push(`<g clip-path="url(#ic${mode})">` + mnC.filter(f=>['27007','27029','27057','27021','27061','27077','27135'].includes(f.id)).map(f=>`<path d="${ipath(f)}" fill="${f.id==='27007'?c.hl2:c.hl}" stroke="${c.line}" stroke-width="0.8"/>`).join('') + '</g>');
  const [isx, isy] = ip(SITE), [ibx, iby] = ip(BEMIDJI);
  o.push(`<circle cx="${ibx.toFixed(1)}" cy="${iby.toFixed(1)}" r="4.5" fill="${c.ink}"/><text${HALO(c)} x="${(ibx-8).toFixed(1)}" y="${(iby+20).toFixed(1)}" font-size="18" fill="${c.ink}" text-anchor="end">Bemidji</text>`);
  o.push(star(isx, isy, 10, c.site, c.bg==='none'?'var(--bg)':c.bg));
  o.push(`<text${HALO(c)} x="${(isx-6).toFixed(1)}" y="${(isy-14).toFixed(1)}" font-size="18" font-weight="bold" fill="${c.site}" text-anchor="middle">Spill site</text>`);
  // 10 km scale bar in the inset
  const k0 = ip([-95.40, 47.385]), k1 = ip([-95.40 + 10/(111.32*Math.cos(47.385*Math.PI/180)), 47.385]);
  o.push(`<line x1="${k0[0].toFixed(1)}" y1="${k0[1].toFixed(1)}" x2="${k1[0].toFixed(1)}" y2="${k0[1].toFixed(1)}" stroke="${c.ink}" stroke-width="2"/><text${HALO(c)} x="${k0[0].toFixed(1)}" y="${(k0[1]-6).toFixed(1)}" font-size="16" fill="${c.ink}">10 km</text>`);
  o.push(`<text${HALO(c)} x="${ix}" y="${iy-10}" font-size="18" font-weight="bold" fill="${c.ink}">Inset: site area</text>`);
  o.push(`<text${HALO(c)} x="${ix}" y="${iy+ih+26}" font-size="17" fill="${c.ink}">Site about 19 km northwest</text><text${HALO(c)} x="${ix}" y="${iy+ih+48}" font-size="17" fill="${c.ink}">of downtown Bemidji,</text><text${HALO(c)} x="${ix}" y="${iy+ih+70}" font-size="17" fill="${c.ink}">47.57° N, 95.09° W.</text>`);
  // connector from box to inset
  o.push(`<line x1="${box[1][0]}" y1="${box[0][1]}" x2="${ix}" y2="${iy+ih}" stroke="${c.ink}" stroke-width="0.8" stroke-dasharray="4 3"/>`);
  // 100 km scale bar on main map + north arrow
  const s0 = P([-96.9, 43.62]), s1 = P([-96.9 + 100/(111.32*Math.cos(43.62*Math.PI/180)), 43.62]);
  o.push(`<line x1="${s0[0]}" y1="${s0[1]+30}" x2="${s1[0]}" y2="${s0[1]+30}" stroke="${c.ink}" stroke-width="2"/><text${HALO(c)} x="${s0[0]}" y="${s0[1]+22}" font-size="17" fill="${c.ink}">100 km</text>`);
  o.push(`<g transform="translate(700,470)"><polygon points="0,-26 8,0 0,-6 -8,0" fill="${c.ink}"/><text${HALO(c)} x="0" y="16" font-size="14" text-anchor="middle" fill="${c.ink}">N</text></g>`);
  o.push(`<text${HALO(c)} x="30" y="${H-8}" font-size="16" fill="${c.mut}">Albers equal-area conic. Boundaries: U.S. Census Bureau via us-atlas.</text></svg>`);
  return o.join('\n');
}
const out = process.argv[2];
for (const mode of ['file','inline']) {
  fs.writeFileSync(`${out}/${mode==='file'?'fig':'inline'}_map_us.svg`, usMap(mode));
  fs.writeFileSync(`${out}/${mode==='file'?'fig':'inline'}_map_mn.svg`, mnMap(mode));
}
console.log('ok');
