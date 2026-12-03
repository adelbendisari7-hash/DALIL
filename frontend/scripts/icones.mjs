// Déclinaisons du logo DALIL, produites à partir des SVG de public/ (rejouable) :
//   node scripts/icones.mjs
// Rend chaque image avec le Chromium de Playwright (déjà installé pour les tests e2e) :
// - icon-192.png, icon-512.png : icône carrée à coins arrondis (navigateurs, « any ») ;
// - icon-maskable-192.png, icon-maskable-512.png : fond plein, symbole dans la zone sûre (80 %), pour Android ;
// - apple-touch-icon.png (180) : fond plein, l'iPhone arrondit lui-même ;
// - favicon.ico (16, 32, 48) : onglet des anciens navigateurs et favoris ;
// - badge-96.png : symbole blanc sur fond transparent, petite icône des notifications Android ;
// - og.png (1200 x 630) : aperçu des liens partagés (WhatsApp, Facebook, Messenger, SMS).
import { readFileSync, writeFileSync } from "node:fs";
import { resolve } from "node:path";
import { chromium } from "@playwright/test";

const PUB = resolve(import.meta.dirname, "../public");
const NAVY = "#1F3B5C";
const YELLOW = "#F2B705";
const svg = (name) => readFileSync(resolve(PUB, name), "utf-8").replace(/<title>.*?<\/title>/, "");
// Le symbole seul (sans son cadre) : trois hexagones, repris de logo-symbole.svg
const symbolInner = svg("logo-symbole.svg").replace(/^<svg[^>]*>/, "").replace(/<\/svg>\s*$/, "");
const SYMBOL_BOX = "-90.60 -104.00 181.21 244.60";

/** Symbole centré dans un carré, à `ratio` de la hauteur, couleurs remplacées si besoin. */
function square(size, { bg = NAVY, radius = 0, ratio = 0.62, outer = "#FFFFFF", ring = YELLOW, core = NAVY } = {}) {
  const inner = symbolInner.replace(/fill="#1F3B5C"/, `fill="${outer}"`).replace(/fill="#F2B705"/, `fill="${ring}"`)
    .replace(/(fill="#1F3B5C")(?![\s\S]*fill="#1F3B5C")/, `fill="${core}"`);
  const h = size * ratio;
  const w = h * (181.21 / 244.6);
  return `<svg xmlns="http://www.w3.org/2000/svg" width="${size}" height="${size}" viewBox="0 0 ${size} ${size}">
    ${bg ? `<rect width="${size}" height="${size}" rx="${radius}" fill="${bg}"/>` : ""}
    <svg x="${(size - w) / 2}" y="${(size - h) / 2 + h * 0.03}" width="${w}" height="${h}" viewBox="${SYMBOL_BOX}">${inner}</svg>
  </svg>`;
}

// Badge des notifications : silhouette blanche, anneau jaune découpé (Android n'en garde que la transparence)
const OUTER = "M0 -100 L86.6 -50 L86.6 50 L0 136.6 L-86.6 50 L-86.6 -50 Z";
const RING = "M0 -60 L51.96 -30 L51.96 30 L0 60 L-51.96 30 L-51.96 -30 Z";
const CORE = "M0 -34 L29.44 -17 L29.44 17 L0 34 L-29.44 17 L-29.44 -17 Z";
const BADGE = `<svg xmlns="http://www.w3.org/2000/svg" width="96" height="96" viewBox="-125 -112 250 250">
  <path fill="#fff" fill-rule="evenodd" d="${OUTER} ${RING}"/><path fill="#fff" d="${CORE}"/></svg>`;

const OG = `<!DOCTYPE html><html><head><meta charset="utf-8"><style>
  body { margin: 0; width: 1200px; height: 630px; background: ${NAVY}; display: flex; flex-direction: column;
         align-items: center; justify-content: center; gap: 36px; font-family: "Segoe UI", system-ui, sans-serif; }
  .logo { width: 760px; }
  p { margin: 0; color: #fff; font-size: 40px; font-weight: 600; text-align: center; line-height: 1.3; }
  p.ar { font-size: 38px; direction: rtl; opacity: 0.92; }
  .bar { position: absolute; bottom: 0; left: 0; right: 0; height: 18px; background: ${YELLOW}; }
</style></head><body>
  <div class="logo">${svg("logo-bilingue-negatif.svg").replace("<svg ", '<svg width="760" ')}</div>
  <div><p>Diagnostic auto et pièces détachées à Oran</p><p class="ar">تشخيص أعطال السيارات وقطع الغيار في وهران</p></div>
  <div class="bar"></div>
</body></html>`;

/** Fichier .ico qui contient des PNG (accepté par tous les navigateurs actuels). */
function ico(pngs) {
  const head = Buffer.alloc(6 + 16 * pngs.length);
  head.writeUInt16LE(0, 0);
  head.writeUInt16LE(1, 2);
  head.writeUInt16LE(pngs.length, 4);
  let offset = head.length;
  pngs.forEach(({ size, data }, i) => {
    const e = 6 + 16 * i;
    head.writeUInt8(size >= 256 ? 0 : size, e);
    head.writeUInt8(size >= 256 ? 0 : size, e + 1);
    head.writeUInt16LE(1, e + 4);
    head.writeUInt16LE(32, e + 6);
    head.writeUInt32LE(data.length, e + 8);
    head.writeUInt32LE(offset, e + 12);
    offset += data.length;
  });
  return Buffer.concat([head, ...pngs.map((p) => p.data)]);
}

const browser = await chromium.launch();
const page = await browser.newPage({ deviceScaleFactor: 1 });

async function render(markup, w, h, transparent = false) {
  await page.setViewportSize({ width: w, height: h });
  await page.setContent(`<html><body style="margin:0;background:transparent">${markup}</body></html>`);
  return page.screenshot({ omitBackground: transparent, clip: { x: 0, y: 0, width: w, height: h } });
}

const out = {
  "icon-192.png": await render(square(192, { radius: 42 }), 192, 192, true),
  "icon-512.png": await render(square(512, { radius: 112 }), 512, 512, true),
  "icon-maskable-192.png": await render(square(192, { ratio: 0.5 }), 192, 192),
  "icon-maskable-512.png": await render(square(512, { ratio: 0.5 }), 512, 512),
  "apple-touch-icon.png": await render(square(180, { ratio: 0.6 }), 180, 180),
  "badge-96.png": await render(BADGE, 96, 96, true),
};
const favicons = [];
for (const size of [16, 32, 48]) {
  favicons.push({ size, data: await render(square(size, { radius: size * 0.22, ratio: 0.74 }), size, size, true) });
}
out["favicon.ico"] = ico(favicons);
await page.setViewportSize({ width: 1200, height: 630 });
await page.setContent(OG);
out["og.png"] = await page.screenshot({ clip: { x: 0, y: 0, width: 1200, height: 630 } });
await browser.close();

for (const [name, data] of Object.entries(out)) {
  writeFileSync(resolve(PUB, name), data);
  console.log(`public/${name} (${Math.round(data.length / 1024)} Ko)`);
}
