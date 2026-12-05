// Dessine les diagrammes du mémoire (cas d'utilisation, classes, MCD, MPD, MOT) en SVG et en PNG.
// Usage : node docs/memoire/sources/diagrammes.mjs [filtre]   (ex. « uc », « classes-c »)
// Sorties : docs/memoire/images/<nom>.svg et .png. Le schéma de la base vient de schema.json
// (generer_mld_mpd.py) ; le dessin se fait dans le Chromium de Playwright (frontend/node_modules).
import { createRequire } from "node:module";
import { mkdirSync, readFileSync, writeFileSync } from "node:fs";
import path from "node:path";
import { fileURLToPath } from "node:url";

import { diagrammes as uc } from "./specs-cas-utilisation.mjs";
import { diagrammes as classes } from "./specs-classes.mjs";
import { diagrammes as mcd } from "./specs-mcd.mjs";
import { diagrammes as mpd } from "./specs-mpd.mjs";
import { diagrammes as mot } from "./specs-mot.mjs";

const ICI = path.dirname(fileURLToPath(import.meta.url));
const RACINE = path.resolve(ICI, "..", "..", "..");
const SORTIE = path.resolve(ICI, "..", "images");
const require = createRequire(path.join(RACINE, "frontend", "package.json"));
const { chromium } = require("playwright");

const filtre = process.argv[2] || "";
const tous = [...uc, ...classes, ...mcd, ...mpd, ...mot].filter((d) => d.name.includes(filtre));
mkdirSync(SORTIE, { recursive: true });

const navigateur = await chromium.launch();
const mesure = await navigateur.newPage();
await mesure.setContent("<!doctype html><html><body></body></html>");
await mesure.addScriptTag({ content: readFileSync(path.join(ICI, "moteur.js"), "utf8") });
const rendu = await (await navigateur.newContext({ deviceScaleFactor: 2 })).newPage();

for (const d of tous) {
  const svg = await mesure.evaluate((s) => window.dessiner(s), d);
  writeFileSync(path.join(SORTIE, `${d.name}.svg`), svg, "utf8");
  await rendu.setContent(`<!doctype html><html><body style="margin:0;background:#fff">${svg}</body></html>`);
  await rendu.locator("svg").screenshot({ path: path.join(SORTIE, `${d.name}.png`) });
  console.log(`ok ${d.name}`);
}
await navigateur.close();
