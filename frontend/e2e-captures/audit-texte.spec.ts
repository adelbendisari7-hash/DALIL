// Audit de la quantité de texte, écran par écran (format téléphone 360 x 780), sur les serveurs et la base des tests
// de bout en bout. Pour chaque écran : mots visibles en tout, mots sur le premier écran (sans défiler), nombre de
// paragraphes d'aide, plus long paragraphe, boutons ; et une capture pleine page. Pas un test du parcours.
//   E2E_API_PORT=8100 E2E_WEB_PORT=3100 npx playwright test -c playwright.captures.config.ts audit-texte
import { writeFileSync, mkdirSync } from "node:fs";
import { test, devices, type Page } from "@playwright/test";
import { sessionToken, communeOran } from "../e2e/helpers";

const OUT = process.env.AUDIT_OUT || "test-results/audit-texte";
const BASE = `http://localhost:${process.env.E2E_WEB_PORT || "3000"}`;
const uniq = String(Date.now()).slice(-6);
const rows: Record<string, unknown>[] = [];

const { defaultBrowserType: _ignored, ...pixel } = devices["Pixel 5"];
test.use({ ...pixel, viewport: { width: 360, height: 780 }, geolocation: { latitude: 35.6987, longitude: -0.6349 },
  permissions: ["geolocation"], actionTimeout: 20_000 });

async function measure(page: Page, name: string) {
  await page.waitForTimeout(900);
  const m = await page.evaluate(() => {
    const root = document.querySelector("main") || document.body;
    const words = (s: string) => s.trim().split(/\s+/).filter(Boolean).length;
    let total = 0, fold = 0;
    const w = document.createTreeWalker(root, NodeFilter.SHOW_TEXT);
    while (w.nextNode()) {
      const n = w.currentNode, el = n.parentElement;
      if (!el || !el.checkVisibility() || el.closest("nav, header, script, style, .bottom-nav, .tabbar")) continue;
      const k = words(n.textContent || "");
      if (!k) continue;
      total += k;
      const r = el.getBoundingClientRect();
      if (r.top < innerHeight && r.bottom > 0) fold += k;
    }
    const paras = [...root.querySelectorAll("p, li, .help, .lead")].filter((e) => (e as HTMLElement).checkVisibility());
    const helps = [...root.querySelectorAll(".help, .lead, .note, .meta")].filter((e) => (e as HTMLElement).checkVisibility());
    const longest = paras.map((e) => ({ n: words(e.textContent || ""), t: (e.textContent || "").trim().slice(0, 120) }))
      .sort((a, b) => b.n - a.n)[0] || { n: 0, t: "" };
    const buttons = [...root.querySelectorAll("button, a.btn")].filter((e) => (e as HTMLElement).checkVisibility()).length;
    return { total, fold, helps: helps.length, helpWords: helps.reduce((s, e) => s + words(e.textContent || ""), 0),
             longest: longest.n, longestText: longest.t, buttons, height: document.documentElement.scrollHeight };
  });
  rows.push({ ecran: name, ...m });
  await page.screenshot({ path: `${OUT}/${name}.png`, fullPage: true });
}

test.afterAll(() => {
  mkdirSync(OUT, { recursive: true });
  writeFileSync(`${OUT}/mesures.json`, JSON.stringify(rows, null, 1));
});

test("audit du texte : visiteur, automobiliste, magasin", async ({ page, request }) => {
  test.setTimeout(600_000);
  // --- Visiteur
  await page.goto(`${BASE}/`);
  await measure(page, "01-accueil-premiere-visite");
  await page.locator(".geo-ask").getByRole("button", { name: "Pas maintenant" }).click({ timeout: 2000 }).catch(() => undefined);
  await measure(page, "02-accueil");
  await page.getByLabel("Décrivez le problème").fill("ça grince quand je freine et le volant vibre");
  await page.getByRole("button", { name: "Trouver la panne" }).click();
  await page.getByRole("heading", { name: "Causes probables" }).waitFor({ timeout: 120_000 });
  await measure(page, "03-resultat-diagnostic");
  await page.getByRole("link", { name: "Voir les magasins" }).first().click();
  await page.locator(".shop").first().waitFor({ timeout: 60_000 });
  await measure(page, "04-magasins-piece");
  await page.locator(".shop").first().getByRole("heading").getByRole("link").click();
  await page.waitForLoadState("networkidle");
  await measure(page, "05-fiche-magasin");
  await page.goto(`${BASE}/garages`);
  await page.waitForLoadState("networkidle");
  await measure(page, "06-mecaniciens");
  await page.goto(`${BASE}/panne`);
  await page.waitForLoadState("networkidle");
  await measure(page, "07-en-panne");
  await page.goto(`${BASE}/pieces`);
  await measure(page, "08-pieces");
  await page.goto(`${BASE}/demandes`);
  await measure(page, "09-mes-demandes");
  await page.goto(`${BASE}/connexion`);
  await measure(page, "10-connexion");
  await page.goto(`${BASE}/connexion?inscription=1`);
  await measure(page, "11-inscription");

  // --- Automobiliste avec une voiture
  await page.getByLabel("Prénom").fill("Amina");
  await page.getByLabel("Nom", { exact: true }).fill("Benali");
  await page.getByLabel("Numéro de mobile").fill(`0556${uniq}`);
  await page.getByLabel("Mot de passe (8 caractères au moins)").fill("audit-1234");
  await page.getByRole("checkbox").check();
  await page.getByRole("button", { name: "Créer mon compte" }).click();
  await page.getByRole("heading", { name: "Bienvenue sur DALIL" }).waitFor();
  await measure(page, "12-bienvenue");
  const token = await sessionToken(page);
  await page.request.post(`${BASE}/api/v1/me/vehicles`, { headers: { Authorization: `Bearer ${token}` }, data: {
    plate: `${uniq}-112-31`, label: "Renault Clio 4", year: 2016, mileage_km: 92000 } });
  await page.goto(`${BASE}/compte`);
  await page.locator(".car-dash").first().waitFor();
  await measure(page, "13-compte");
  const gauges = page.locator(".car-dash .gauge");
  for (let i = 0; i < await gauges.count(); i++) {
    const label = (await gauges.nth(i).locator(".gauge-label").textContent())?.trim() || String(i);
    await gauges.nth(i).click();
    await measure(page, `14-compte-${i + 1}-${label.toLowerCase().replace(/[^a-z]+/g, "-")}`);
    await gauges.nth(i).click();
  }
  for (const [name, file] of [["Dépenses", "15-depenses"], ["Son du moteur", "16-son-du-moteur"], ["Vendre", "17-vendre"]] as const) {
    const b = page.locator(".car-dash-foot").getByRole("button", { name: new RegExp(name, "i") });
    if (await b.count()) {
      await b.first().click();
      await measure(page, file);
      await b.first().click();
    }
  }
  await page.goto(`${BASE}/`);
  await measure(page, "18-accueil-connecte");

  // --- Magasin
  const r = await request.post(`${BASE}/api/v1/auth/register`, { data: { first_name: "Rachid", last_name: "Kaci",
    phone: `0558${uniq}`, password: "audit-1234", consent: true, commune_id: await communeOran(request, BASE) } });
  const { token: tk, user } = await r.json();
  await page.evaluate(([a, u]) => { localStorage.setItem("dalil.token", a); localStorage.setItem("dalil.user", u); },
    [tk, JSON.stringify(user)]);
  await page.goto(`${BASE}/espace-magasin`);
  await page.getByLabel("Nom du magasin").waitFor();
  await measure(page, "20-magasin-etape1");
  await page.getByLabel("Nom du magasin").fill("Pièces Auto El Bahia");
  await page.getByRole("button", { name: "Continuer" }).click();
  await measure(page, "21-magasin-etape2");
  await page.getByRole("button", { name: "Je suis au magasin : prendre ma position" }).click();
  await page.locator(".pin").waitFor();
  await page.getByRole("button", { name: "Continuer" }).click();
  const notMine = page.getByRole("button", { name: "Non, c'est un autre magasin" });
  await page.getByRole("button", { name: "Dacia", exact: true }).or(notMine).waitFor();
  if (await notMine.isVisible()) {
    await measure(page, "22-magasin-fiches-proches");
    await notMine.click();
  }
  await measure(page, "23-magasin-ce-qu-il-vend");
  await page.getByRole("button", { name: "+ Marques françaises" }).click();
  await page.getByRole("button", { name: "Freinage", exact: true }).click();
  await page.getByRole("button", { name: "Continuer" }).click();
  await measure(page, "24-magasin-recap");
  await page.getByRole("button", { name: "Inscrire mon magasin" }).click();
  await page.getByText("En attente de vérification", { exact: false }).waitFor();
  await measure(page, "25-magasin-statut");
  const tabs = page.getByRole("tab");
  for (let i = 0; i < await tabs.count(); i++) {
    const label = ((await tabs.nth(i).textContent()) || String(i)).trim().toLowerCase().replace(/[^a-z]+/g, "-");
    await tabs.nth(i).click();
    await measure(page, `26-magasin-onglet-${i + 1}-${label}`);
  }
});
