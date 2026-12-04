// Icônes et écran de démarrage de l'application Android, tirés du logo de DALIL (rejouable) :
//   node scripts/icones-android.mjs
// - ic_launcher_foreground : symbole dans la zone sûre de l'icône adaptative (108 dp, fond bleu nuit à part) ;
// - ic_launcher / ic_launcher_round : anciennes icônes (avant Android 8) ;
// - splash.png : fond bleu nuit, symbole au centre, aux tailles déjà présentes.
import { readFileSync, readdirSync, existsSync, writeFileSync } from "node:fs";
import { createRequire } from "node:module";
import { resolve } from "node:path";

const require = createRequire(resolve(import.meta.dirname, "../../frontend/package.json"));
const sharp = require("sharp"); // déjà installé pour le site (frontend/node_modules)

const NAVY = "#1F3B5C";
const RES = resolve(import.meta.dirname, "../android/app/src/main/res");
const symbol = readFileSync(resolve(import.meta.dirname, "../../frontend/public/logo-symbole-blanc.svg"), "utf-8")
  .replace(/<title>.*?<\/title>/, "").replace(/^<svg[^>]*>/, "").replace(/<\/svg>\s*$/, "");
const BOX = "-90.60 -104.00 181.21 244.60";

/** Symbole centré à `ratio` de la hauteur, sur fond bleu nuit (ou transparent), coins en cercle si `round`. */
function svg(w, h, { ratio, bg = NAVY, round = false }) {
  const sh = Math.min(w, h) * ratio, sw = sh * (181.21 / 244.6);
  const back = !bg ? "" : round ? `<circle cx="${w / 2}" cy="${h / 2}" r="${w / 2}" fill="${bg}"/>` : `<rect width="${w}" height="${h}" fill="${bg}"/>`;
  return Buffer.from(`<svg xmlns="http://www.w3.org/2000/svg" width="${w}" height="${h}">${back}
    <svg x="${(w - sw) / 2}" y="${(h - sh) / 2 + sh * 0.03}" width="${sw}" height="${sh}" viewBox="${BOX}">${symbol}</svg></svg>`);
}
const png = (buf, out) => sharp(buf).png().toFile(out);

const DENSITIES = { mdpi: 1, hdpi: 1.5, xhdpi: 2, xxhdpi: 3, xxxhdpi: 4 };
for (const [d, k] of Object.entries(DENSITIES)) {
  const dir = resolve(RES, `mipmap-${d}`);
  const fg = Math.round(108 * k), leg = Math.round(48 * k);
  await png(svg(fg, fg, { ratio: 0.5, bg: null }), resolve(dir, "ic_launcher_foreground.png"));
  await png(svg(leg, leg, { ratio: 0.66 }), resolve(dir, "ic_launcher.png"));
  await png(svg(leg, leg, { ratio: 0.6, round: true }), resolve(dir, "ic_launcher_round.png"));
}

// Écrans de démarrage : on garde la taille de chaque image existante
for (const dir of readdirSync(RES).filter((n) => n.startsWith("drawable"))) {
  const file = resolve(RES, dir, "splash.png");
  if (!existsSync(file)) continue;
  const { width, height } = await sharp(file).metadata();
  await png(svg(width, height, { ratio: 0.28 }), file);
}

writeFileSync(resolve(RES, "values/ic_launcher_background.xml"),
  `<?xml version="1.0" encoding="utf-8"?>\n<resources>\n    <color name="ic_launcher_background">${NAVY}</color>\n</resources>\n`);
console.log("Icônes et écrans de démarrage Android produits.");
