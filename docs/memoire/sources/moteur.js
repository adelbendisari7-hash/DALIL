// Moteur de dessin des diagrammes du mémoire. Tourne dans Chromium (mesure exacte du texte) :
// window.dessiner(spec) renvoie le SVG du diagramme. Lancé par diagrammes.mjs.
(function () {
  const FONT = "Segoe UI, Arial, sans-serif";
  const C = {
    line: "#2b3a55", text: "#1d2433", muted: "#5b6475", head: "#dfe9f7", ent: "#fbefd0", table: "#d9ead3",
    enum: "#efe6f7", assoc: "#ffffff", uc: "#eef4fb", frame: "#fbfcfe", lane: "#eef1f6", op: "#ffffff",
    auto: "#e6f3e8", event: "#fff6d6", note: "#fffbea",
  };
  const ctx = document.createElement("canvas").getContext("2d");
  const tw = (t, size, w) => { ctx.font = `${w || 400} ${size}px ${FONT}`; return ctx.measureText(String(t)).width; };
  const esc = (s) => String(s).replace(/&/g, "&amp;").replace(/</g, "&lt;").replace(/>/g, "&gt;");

  // Ligne de texte : préfixe "!" = souligné (identifiant), "*" = gras, "/" = italique
  function parse(line) {
    let t = String(line), u = false, b = false, i = false;
    for (;;) {
      if (t.startsWith("!")) { u = true; t = t.slice(1); continue; }
      if (t.startsWith("*")) { b = true; t = t.slice(1); continue; }
      if (t.startsWith("/")) { i = true; t = t.slice(1); continue; }
      break;
    }
    return { t, u, b, i };
  }
  function text(x, y, line, size, opt = {}) {
    const p = typeof line === "string" ? parse(line) : line;
    const w = opt.weight || (p.b ? 600 : 400);
    const deco = p.u ? ' text-decoration="underline"' : "";
    const st = p.i || opt.italic ? ' font-style="italic"' : "";
    const anchor = opt.anchor || "start";
    const fill = opt.fill || C.text;
    return `<text x="${x.toFixed(1)}" y="${y.toFixed(1)}" font-size="${size}" font-weight="${w}"${st}${deco} text-anchor="${anchor}" fill="${fill}" dominant-baseline="middle">${esc(p.t)}</text>`;
  }
  const lineW = (line, size) => { const p = parse(line); return tw(p.t, size, p.b ? 600 : 400); };

  // ---------- Formes ----------
  function measure(n, fs) {
    const lh = Math.round(fs * 1.5), pad = 10;
    n.lh = lh;
    switch (n.kind) {
      case "class": case "entity": case "enum": {
        const headLines = [];
        if (n.stereo) headLines.push({ t: `«${n.stereo}»`, size: fs - 1, w: 400 });
        headLines.push({ t: n.name, size: fs + 1, w: 700 });
        n.headLines = headLines;
        const ws = headLines.map((h) => tw(h.t, h.size, h.w));
        (n.attrs || []).forEach((a) => ws.push(lineW(a, fs)));
        (n.ops || []).forEach((a) => ws.push(lineW(a, fs)));
        n.w = Math.max(n.minW || 110, Math.ceil(Math.max(...ws) + 2 * pad));
        n.hHead = headLines.length * lh + 6;
        n.hAttr = (n.attrs && n.attrs.length) ? n.attrs.length * lh + 8 : 12;
        n.hOps = n.ops ? (n.ops.length ? n.ops.length * lh + 8 : 12) : 0;
        n.h = n.hHead + n.hAttr + n.hOps;
        n.shape = "rect";
        break;
      }
      case "table": {
        const rows = n.cols;
        n.wKey = Math.max(...rows.map((r) => tw(r.key || "", fs - 2, 700)), tw("PK", fs - 2, 700));
        n.wName = Math.max(...rows.map((r) => tw(r.n, fs, r.pk ? 600 : 400)));
        n.wType = Math.max(...rows.map((r) => tw(r.t, fs - 1, 400)));
        const wHead = tw(n.name, fs + 1, 700);
        n.w = Math.ceil(Math.max(wHead + 2 * pad, n.wKey + n.wName + n.wType + 2 * pad + 26));
        n.hHead = lh + 8;
        n.h = n.hHead + rows.length * lh + 8;
        n.shape = "rect";
        break;
      }
      case "assoc": case "usecase": {
        const lines = n.kind === "assoc" ? [`${n.name}`, ...(n.attrs || [])] : String(n.text).split("\n");
        n.lines = lines;
        const ws = lines.map((l, k) => tw(parse(l).t, fs, n.kind === "assoc" && k === 0 ? 600 : 400));
        n.w = Math.ceil(Math.max(...ws) + (n.kind === "assoc" ? 42 : 46));
        n.h = Math.max(n.kind === "assoc" ? 34 : 44, lines.length * lh + 20);
        n.shape = "ellipse";
        break;
      }
      case "actor": {
        const lines = String(n.text).split("\n");
        n.lines = lines;
        n.w = Math.max(44, ...lines.map((l) => tw(l, fs, 600) + 8));
        n.h = 58 + lines.length * lh;
        n.shape = "rect";
        break;
      }
      case "op": case "event": case "note": {
        const lines = [...(n.title ? ["*" + n.title] : []), ...(n.lines || [])];
        n.lines2 = lines;
        const ws = lines.map((l) => lineW(l, fs));
        n.w = n.w || Math.ceil(Math.max(...ws) + 2 * pad + (n.kind === "event" ? 16 : 0));
        n.h = n.h || lines.length * lh + 14;
        n.shape = "rect";
        break;
      }
      case "frame": case "lane": case "label":
        n.shape = "none";
        break;
    }
  }

  function draw(n, fs) {
    const x = n.cx - n.w / 2, y = n.cy - n.h / 2, lh = n.lh;
    let s = "";
    switch (n.kind) {
      case "class": case "entity": case "enum": {
        const fill = n.fill || (n.kind === "entity" ? C.ent : n.kind === "enum" ? C.enum : C.head);
        s += `<rect x="${x}" y="${y}" width="${n.w}" height="${n.h}" rx="3" fill="#fff" stroke="${C.line}" stroke-width="1.3"/>`;
        s += `<path d="M${x + 0.65},${y + n.hHead} V${y + 3} q0,-2.35 2.35,-2.35 H${x + n.w - 3} q2.35,0 2.35,2.35 V${y + n.hHead} Z" fill="${fill}"/>`;
        let yy = y + 3 + lh / 2;
        n.headLines.forEach((h) => { s += text(n.cx, yy, { t: h.t, i: h.size < fs }, h.size, { anchor: "middle", weight: h.w }); yy += lh; });
        s += `<line x1="${x}" y1="${y + n.hHead}" x2="${x + n.w}" y2="${y + n.hHead}" stroke="${C.line}" stroke-width="1.1"/>`;
        yy = y + n.hHead + 4 + lh / 2;
        (n.attrs || []).forEach((a) => { s += text(x + 10, yy, a, fs); yy += lh; });
        if (n.ops) {
          const yo = y + n.hHead + n.hAttr;
          s += `<line x1="${x}" y1="${yo}" x2="${x + n.w}" y2="${yo}" stroke="${C.line}" stroke-width="1.1"/>`;
          yy = yo + 4 + lh / 2;
          n.ops.forEach((a) => { s += text(x + 10, yy, a, fs); yy += lh; });
        }
        break;
      }
      case "table": {
        s += `<rect x="${x}" y="${y}" width="${n.w}" height="${n.h}" rx="3" fill="#fff" stroke="${C.line}" stroke-width="1.3"/>`;
        s += `<path d="M${x + 0.65},${y + n.hHead} V${y + 3} q0,-2.35 2.35,-2.35 H${x + n.w - 3} q2.35,0 2.35,2.35 V${y + n.hHead} Z" fill="${n.fill || C.table}"/>`;
        s += text(n.cx, y + n.hHead / 2, n.name, fs + 1, { anchor: "middle", weight: 700 });
        s += `<line x1="${x}" y1="${y + n.hHead}" x2="${x + n.w}" y2="${y + n.hHead}" stroke="${C.line}" stroke-width="1.1"/>`;
        let yy = y + n.hHead + 4 + lh / 2;
        n.cols.forEach((r) => {
          if (r.key) s += text(x + 8, yy, r.key, fs - 2, { weight: 700, fill: r.pk ? "#8a5a00" : "#2f5d8a" });
          s += text(x + 14 + n.wKey, yy, { t: r.n, u: r.pk, b: r.pk }, fs);
          s += text(x + n.w - 8, yy, r.t, fs - 1, { anchor: "end", fill: C.muted });
          yy += lh;
        });
        break;
      }
      case "assoc": case "usecase": {
        const fill = n.fill || (n.kind === "assoc" ? C.assoc : C.uc);
        s += `<ellipse cx="${n.cx}" cy="${n.cy}" rx="${n.w / 2}" ry="${n.h / 2}" fill="${fill}" stroke="${C.line}" stroke-width="1.3"/>`;
        const top = n.cy - (n.lines.length * lh) / 2 + lh / 2;
        n.lines.forEach((l, k) => {
          s += text(n.cx, top + k * lh, l, fs, { anchor: "middle", weight: n.kind === "assoc" && k === 0 ? 600 : undefined });
        });
        if (n.kind === "assoc" && n.lines.length > 1) {
          const yl = top + lh / 2;
          const half = Math.sqrt(Math.max(0, 1 - ((yl - n.cy) ** 2) / ((n.h / 2) ** 2))) * (n.w / 2);
          s += `<line x1="${n.cx - half}" y1="${yl}" x2="${n.cx + half}" y2="${yl}" stroke="${C.line}" stroke-width="1"/>`;
        }
        break;
      }
      case "actor": {
        const hx = n.cx, hy = y + 10;
        s += `<g stroke="${C.line}" stroke-width="1.6" fill="none"><circle cx="${hx}" cy="${hy}" r="9" fill="#fff"/>`;
        s += `<line x1="${hx}" y1="${hy + 9}" x2="${hx}" y2="${hy + 30}"/><line x1="${hx - 14}" y1="${hy + 16}" x2="${hx + 14}" y2="${hy + 16}"/>`;
        s += `<line x1="${hx}" y1="${hy + 30}" x2="${hx - 12}" y2="${hy + 46}"/><line x1="${hx}" y1="${hy + 30}" x2="${hx + 12}" y2="${hy + 46}"/></g>`;
        n.lines.forEach((l, k) => { s += text(hx, y + 58 + lh / 2 + k * lh, l, fs, { anchor: "middle", weight: 600 }); });
        break;
      }
      case "op": case "event": case "note": {
        const fill = n.fill || (n.kind === "event" ? C.event : n.kind === "note" ? C.note : n.auto ? C.auto : C.op);
        const rx = n.kind === "event" ? n.h / 2 : 4;
        const dash = n.kind === "note" ? ' stroke-dasharray="4 3"' : "";
        s += `<rect x="${x}" y="${y}" width="${n.w}" height="${n.h}" rx="${rx}" fill="${fill}" stroke="${C.line}" stroke-width="1.3"${dash}/>`;
        const top = n.cy - (n.lines2.length * lh) / 2 + lh / 2;
        n.lines2.forEach((l, k) => { s += text(n.cx, top + k * lh, l, fs, { anchor: "middle" }); });
        break;
      }
      case "frame": {
        s += `<rect x="${n.x}" y="${n.y}" width="${n.w}" height="${n.h}" rx="6" fill="${n.fill || C.frame}" stroke="${C.line}" stroke-width="1.4"${n.dashed ? ' stroke-dasharray="7 4"' : ""}/>`;
        if (n.title) s += text(n.x + 12, n.y + 16, "*" + n.title, fs + 1);
        break;
      }
      case "lane": {
        s += `<rect x="${n.x}" y="${n.y}" width="${n.w}" height="${n.h}" fill="${n.fill || "#fff"}" stroke="${C.line}" stroke-width="1.2"/>`;
        s += `<rect x="${n.x}" y="${n.y}" width="${n.w}" height="34" fill="${C.lane}" stroke="${C.line}" stroke-width="1.2"/>`;
        String(n.title).split("\n").forEach((l, k, arr) => {
          s += text(n.x + n.w / 2, n.y + 17 + (k - (arr.length - 1) / 2) * 15, "*" + l, fs, { anchor: "middle" });
        });
        break;
      }
      case "label": {
        String(n.text).split("\n").forEach((l, k) => {
          s += text(n.x, n.y + k * lh, l, n.size || fs, { anchor: n.anchor || "start", fill: n.color || C.muted, italic: n.italic });
        });
        break;
      }
    }
    return s;
  }

  // ---------- Géométrie des liens ----------
  function exitRect(n, px, py, tx, ty) {
    const dx = tx - px, dy = ty - py, hw = n.w / 2, hh = n.h / 2;
    let s = Infinity;
    if (dx > 0) s = Math.min(s, (n.cx + hw - px) / dx);
    if (dx < 0) s = Math.min(s, (n.cx - hw - px) / dx);
    if (dy > 0) s = Math.min(s, (n.cy + hh - py) / dy);
    if (dy < 0) s = Math.min(s, (n.cy - hh - py) / dy);
    if (!isFinite(s)) return [px, py];
    return [px + dx * s, py + dy * s];
  }
  function exitEll(n, tx, ty) {
    const dx = tx - n.cx, dy = ty - n.cy, a = n.w / 2, b = n.h / 2;
    const s = 1 / Math.sqrt((dx * dx) / (a * a) + (dy * dy) / (b * b));
    return [n.cx + dx * s, n.cy + dy * s];
  }
  function exit(n, p, t) {
    if (n.shape === "ellipse") return exitEll(n, t[0], t[1]);
    return exitRect(n, p[0], p[1], t[0], t[1]);
  }
  function segHitsRect(a, b, r, m = 4) {
    // Liang-Barsky
    const x0 = r.cx - r.w / 2 - m, x1 = r.cx + r.w / 2 + m, y0 = r.cy - r.h / 2 - m, y1 = r.cy + r.h / 2 + m;
    let t0 = 0, t1 = 1;
    const dx = b[0] - a[0], dy = b[1] - a[1];
    const P = [-dx, dx, -dy, dy], Q = [a[0] - x0, x1 - a[0], a[1] - y0, y1 - a[1]];
    for (let i = 0; i < 4; i++) {
      if (P[i] === 0) { if (Q[i] < 0) return false; continue; }
      const t = Q[i] / P[i];
      if (P[i] < 0) { if (t > t1) return false; if (t > t0) t0 = t; } else { if (t < t0) return false; if (t < t1) t1 = t; }
    }
    return t1 - t0 > 0.02;
  }

  function markerSvg(type, p, u) {
    if (!type || type === "none") return "";
    const nx = -u[1], ny = u[0];
    const P = (a, b) => [p[0] + u[0] * a + nx * b, p[1] + u[1] * a + ny * b];
    const pts = (arr) => arr.map((q) => q.map((v) => v.toFixed(1)).join(",")).join(" ");
    const st = `stroke="${C.line}" stroke-width="1.4"`;
    switch (type) {
      case "arrow": return `<polyline points="${pts([P(12, 6), p, P(12, -6)])}" fill="none" ${st}/>`;
      case "arrowF": return `<polygon points="${pts([p, P(11, 5), P(11, -5)])}" fill="${C.line}" ${st}/>`;
      case "triangle": return `<polygon points="${pts([p, P(15, 8), P(15, -8)])}" fill="#fff" ${st}/>`;
      case "diamond": return `<polygon points="${pts([p, P(10, 6), P(20, 0), P(10, -6)])}" fill="#fff" ${st}/>`;
      case "diamondF": return `<polygon points="${pts([p, P(10, 6), P(20, 0), P(10, -6)])}" fill="${C.line}" ${st}/>`;
      case "one": return `<polyline points="${pts([P(8, 7), P(8, -7)])}" fill="none" ${st}/><polyline points="${pts([P(13, 7), P(13, -7)])}" fill="none" ${st}/>`;
      case "zeroOne": return `<polyline points="${pts([P(8, 7), P(8, -7)])}" fill="none" ${st}/><circle cx="${P(17, 0)[0]}" cy="${P(17, 0)[1]}" r="4" fill="#fff" ${st}/>`;
      case "many": return `<polyline points="${pts([P(0, 8), P(14, 0), P(0, -8)])}" fill="none" ${st}/><polyline points="${pts([p, P(14, 0)])}" fill="none" ${st}/><polyline points="${pts([P(17, 7), P(17, -7)])}" fill="none" ${st}/>`;
      case "zeroMany": return `<polyline points="${pts([P(0, 8), P(14, 0), P(0, -8)])}" fill="none" ${st}/><circle cx="${P(19, 0)[0]}" cy="${P(19, 0)[1]}" r="4" fill="#fff" ${st}/>`;
    }
    return "";
  }

  function halo(x, y, t, fs, opt = {}) {
    const anchor = opt.anchor || "middle";
    return `<text x="${x.toFixed(1)}" y="${y.toFixed(1)}" font-size="${fs}" text-anchor="${anchor}" dominant-baseline="middle" fill="${opt.fill || C.text}" font-weight="${opt.weight || 500}"${opt.italic ? ' font-style="italic"' : ""} stroke="#fff" stroke-width="4" paint-order="stroke" stroke-linejoin="round">${esc(t)}</text>`;
  }

  // ---------- Diagramme ----------
  window.dessiner = function (spec) {
    const fs = spec.font || 13;
    const nodes = spec.nodes.map((n) => ({ ...n }));
    const byId = Object.fromEntries(nodes.map((n) => [n.id, n]));
    nodes.forEach((n) => measure(n, fs));

    // Placement en colonnes (nœuds sans x/y) : colonnes de gauche à droite, nœuds empilés de haut en bas
    const cols = [];
    if (spec.columns) {
      let x = spec.x0 || 0;
      spec.columns.forEach((col, ci) => {
        const ids = col.ids || col;
        const w = Math.max(...ids.map((id) => byId[id].w));
        let y = (col.top || 0) + (spec.y0 || 0);
        const cx = x + w / 2 + (col.dx || 0);
        ids.forEach((id) => { const n = byId[id]; n.cx = cx + (n.dx || 0); n.cy = y + n.h / 2 + (n.dy || 0); y += n.h + (col.gap || spec.gapY || 40) + (n.after || 0); n.col = ci; });
        cols.push({ x0: x + (col.dx || 0), x1: x + w + (col.dx || 0) });
        x += w + (col.gapX || spec.gapX || 110);
      });
    }
    nodes.forEach((n) => {
      if (n.cx === undefined && n.x !== undefined && n.shape !== "none") { n.cx = n.x * (spec.scale || 1); n.cy = n.y * (spec.scale || 1); }
    });

    const boxes = nodes.filter((n) => n.shape !== "none" && n.cx !== undefined);
    const jit = {};
    const nextJit = (id, side) => {
      const k = `${id}:${side}`; const c = (jit[k] = (jit[k] || 0) + 1) - 1;
      return [0, 13, -13, 26, -26, 39, -39][c % 7];
    };
    const gapUse = {};

    let svgEdges = "", svgMarks = "", svgLabels = "";
    (spec.edges || []).forEach((e) => {
      const A = byId[e.from], B = byId[e.to];
      if (!A || !B) throw new Error(`lien inconnu ${e.from} -> ${e.to}`);
      let pts;
      if (e.from === e.to) {
        const r = A.cx + A.w / 2, t = A.cy - A.h / 2;
        const via = [[r + 28, A.cy - 14], [r + 28, t - 22], [A.cx + A.w / 4, t - 22]];
        const p0 = exit(A, [A.cx, A.cy - 14], via[0]);
        const p1 = exit(A, [A.cx + A.w / 4, A.cy], via[2]);
        pts = [p0, ...via, p1];
      } else if (e.via) {
        const a0 = [A.cx + (e.fromOff ? e.fromOff[0] : 0), A.cy + (e.fromOff ? e.fromOff[1] : 0)];
        const b0 = [B.cx + (e.toOff ? e.toOff[0] : 0), B.cy + (e.toOff ? e.toOff[1] : 0)];
        pts = [exit(A, a0, e.via[0]), ...e.via, exit(B, b0, e.via[e.via.length - 1])];
      } else {
        const a0 = [A.cx + (e.fromOff ? e.fromOff[0] : 0), A.cy + (e.fromOff ? e.fromOff[1] : 0)];
        const b0 = [B.cx + (e.toOff ? e.toOff[0] : 0), B.cy + (e.toOff ? e.toOff[1] : 0)];
        const straight = [exit(A, a0, b0), exit(B, b0, a0)];
        const hits = (pp) => boxes.some((o) => o !== A && o !== B && pp.slice(0, -1).some((q, i) => segHitsRect(q, pp[i + 1], o)));
        pts = straight;
        if (spec.route !== false && e.route !== false && hits(straight) && A.shape === "rect" && B.shape === "rect") {
          const cands = [];
          const dir = B.cx >= A.cx ? 1 : -1;
          if (A.col !== undefined && B.col !== undefined && A.col !== B.col) {
            const gaps = [];
            const ga = dir > 0 ? (cols[A.col].x1 + cols[A.col + 1].x0) / 2 : (cols[A.col - 1].x1 + cols[A.col].x0) / 2;
            const gb = dir > 0 ? (cols[B.col - 1].x1 + cols[B.col].x0) / 2 : (cols[B.col].x1 + cols[B.col + 1].x0) / 2;
            gaps.push(ga, gb);
            gaps.forEach((g) => {
              const ja = nextJit(A.id, dir), jb = nextJit(B.id, -dir);
              const used = (gapUse[g] = (gapUse[g] || 0) + 1) - 1;
              const gx = g + [0, 10, -10, 20, -20, 30, -30][used % 7];
              const ya = A.cy + ja, yb = B.cy + jb;
              const pa = [dir > 0 ? A.cx + A.w / 2 : A.cx - A.w / 2, ya];
              const pb = [dir > 0 ? B.cx - B.w / 2 : B.cx + B.w / 2, yb];
              cands.push([pa, [gx, ya], [gx, yb], pb]);
            });
          } else if (A.col !== undefined && A.col === B.col) {
            (A.col === 0 ? [-1, 1] : [1, -1]).forEach((side) => {
              const c = cols[A.col];
              const gx = side > 0 ? c.x1 + 22 + (gapUse[`c${A.col}r`] = (gapUse[`c${A.col}r`] || 0) + 1) * 8
                                  : c.x0 - 22 - (gapUse[`c${A.col}l`] = (gapUse[`c${A.col}l`] || 0) + 1) * 8;
              const ya = A.cy + nextJit(A.id, side), yb = B.cy + nextJit(B.id, side);
              cands.push([[side > 0 ? A.cx + A.w / 2 : A.cx - A.w / 2, ya], [gx, ya], [gx, yb], [side > 0 ? B.cx + B.w / 2 : B.cx - B.w / 2, yb]]);
            });
          }
          const ok = cands.find((c) => !hits(c));
          if (ok) pts = ok; else if (cands.length) pts = cands[0];
        }
      }
      const d = pts.map((q, i) => `${i ? "L" : "M"}${q[0].toFixed(1)},${q[1].toFixed(1)}`).join(" ");
      const dash = e.dashed ? ' stroke-dasharray="6 4"' : "";
      svgEdges += `<path d="${d}" fill="none" stroke="${C.line}" stroke-width="${e.width || 1.3}"${dash}/>`;
      const unit = (p, q) => { const dx = q[0] - p[0], dy = q[1] - p[1], l = Math.hypot(dx, dy) || 1; return [dx / l, dy / l]; };
      const p0 = pts[0], p1 = pts[1], pn = pts[pts.length - 1], pm = pts[pts.length - 2];
      const u0 = unit(p0, p1), un = unit(pn, pm);
      svgMarks += markerSvg(e.tail, p0, u0) + markerSvg(e.head, pn, un);
      const endLabel = (lab, p, u, side, along, off) => {
        if (!lab) return;
        if (Array.isArray(off)) { svgLabels += halo(p[0] + off[0], p[1] + off[1], lab, fs - 1, { weight: 600 }); return; }
        const s = side || 1, a = along || 20;
        const nx = -u[1] * s, ny = u[0] * s;
        const lw = tw(lab, fs - 1, 600);
        const o = 8 + Math.abs(nx) * (lw / 2) + Math.abs(ny) * 4;
        svgLabels += halo(p[0] + u[0] * a + nx * o, p[1] + u[1] * a + ny * o, lab, fs - 1, { weight: 600 });
      };
      endLabel(e.fromLabel, p0, u0, e.fromSide, e.fromAlong, e.fromPos);
      endLabel(e.toLabel, pn, un, e.toSide, e.toAlong, e.toPos);
      if (e.label) {
        let total = 0; const segs = [];
        for (let i = 0; i < pts.length - 1; i++) { const l = Math.hypot(pts[i + 1][0] - pts[i][0], pts[i + 1][1] - pts[i][1]); segs.push(l); total += l; }
        let k = total * (e.labelAt || 0.5), i = 0;
        while (i < segs.length - 1 && k > segs[i]) { k -= segs[i]; i++; }
        const f = segs[i] ? k / segs[i] : 0;
        const mx = pts[i][0] + (pts[i + 1][0] - pts[i][0]) * f + (e.labelOff ? e.labelOff[0] : 0);
        const my = pts[i][1] + (pts[i + 1][1] - pts[i][1]) * f + (e.labelOff ? e.labelOff[1] : 0);
        svgLabels += halo(mx, my, e.label, fs - 1, { italic: e.labelItalic !== false && e.dashed, fill: C.muted, weight: 500 });
      }
      e._pts = pts;
    });

    // Cadre englobant
    let x0 = Infinity, y0 = Infinity, x1 = -Infinity, y1 = -Infinity;
    const grow = (a, b, c, d) => { x0 = Math.min(x0, a); y0 = Math.min(y0, b); x1 = Math.max(x1, c); y1 = Math.max(y1, d); };
    nodes.forEach((n) => {
      if (n.kind === "frame" || n.kind === "lane") grow(n.x, n.y, n.x + n.w, n.y + n.h);
      else if (n.kind === "label") {
        const lines = String(n.text).split("\n");
        const lw = Math.max(...lines.map((l) => tw(l, n.size || fs)));
        const left = n.anchor === "middle" ? n.x - lw / 2 : n.anchor === "end" ? n.x - lw : n.x;
        grow(left, n.y - 10, left + lw, n.y + lines.length * (n.size || fs) * 1.5);
      }
      else if (n.cx !== undefined) grow(n.cx - n.w / 2, n.cy - n.h / 2, n.cx + n.w / 2, n.cy + n.h / 2);
    });
    (spec.edges || []).forEach((e) => e._pts.forEach((q) => grow(q[0] - 30, q[1] - 14, q[0] + 30, q[1] + 14)));
    const M = spec.margin || 24;
    x0 -= M; y0 -= M; x1 += M; y1 += M;
    let title = "";
    if (spec.title) { y0 -= 30; title = text(x0 + M, y0 + 24, "*" + spec.title, fs + 3); }
    const W = Math.ceil(x1 - x0), H = Math.ceil(y1 - y0);
    const frames = nodes.filter((n) => n.kind === "frame" || n.kind === "lane").map((n) => draw(n, fs)).join("");
    const rest = nodes.filter((n) => n.kind !== "frame" && n.kind !== "lane" && (n.cx !== undefined || n.kind === "label")).map((n) => draw(n, fs)).join("");
    return `<svg xmlns="http://www.w3.org/2000/svg" width="${W}" height="${H}" viewBox="${x0.toFixed(0)} ${y0.toFixed(0)} ${W} ${H}" font-family="${FONT}">` +
      `<rect x="${x0}" y="${y0}" width="${W}" height="${H}" fill="#ffffff"/>${title}${frames}${svgEdges}${rest}${svgMarks}${svgLabels}</svg>`;
  };
})();
