// Écrans de la vidéo de présentation : le parcours de Karim dans la vraie application (téléphone, thème clair),
// sur les serveurs et la base des tests (données fictives). Pas un test du parcours : une étape qui échoue est notée
// et la suite continue. Sortie : test-results/video/ (vue du téléphone + page entière pour les défilements).
//   E2E_API_PORT=8100 E2E_WEB_PORT=3100 npx playwright test -c playwright.captures.config.ts video
import { execFileSync } from "node:child_process";
import { resolve } from "node:path";
import { test, devices, type Page } from "@playwright/test";
import { PY_PATH, sessionToken, choisirCommune } from "../e2e/helpers";

const LANG = process.env.VIDEO_LANG || "fr";
const OUT = process.env.VIDEO_OUT || (LANG === "fr" ? "test-results/video" : `test-results/video-${LANG}`);
const BASE = process.env.CAP_URL || `http://localhost:${process.env.E2E_WEB_PORT || "3000"}`;
const uniq = String(Date.now()).slice(-6);
const DB = resolve(__dirname, "../../backend/e2e.db");

/** Capture de l'écran. En arabe : la page est rechargée en arabe pour la capture (`apres` refait un clic perdu au
 * rechargement), puis remise en français pour que la suite du parcours retrouve ses libellés. */
async function shot(page: Page, name: string, full = true, apres?: (p: Page) => Promise<void>) {
  const langue = async (l: string) => { await page.context().addCookies([{ name: "dalil_lang", value: l, url: BASE }]); await page.reload(); };
  if (LANG !== "fr") { await langue(LANG); if (apres) await apres(page); }
  await page.waitForTimeout(900);
  await page.screenshot({ path: `${OUT}/${name}.png` });
  if (full) await page.screenshot({ path: `${OUT}/${name}-page.png`, fullPage: true });
  if (LANG !== "fr") await langue("fr");
}

async function etape(nom: string, f: () => Promise<void>) {
  try { await f(); } catch (e) { console.log(`ÉTAPE MANQUÉE ${nom}: ${String(e).split("\n")[0]}`); }
}

async function inscrire(page: Page, prenom: string, tel: string, role?: string) {
  await page.goto(`${BASE}/connexion?inscription=1`);
  if (role) await page.getByRole("button", { name: role }).click();
  await page.getByLabel("Prénom").fill(prenom);
  await page.getByLabel("Nom", { exact: true }).fill("B.");
  await page.getByLabel("Numéro de mobile").fill(tel);
  await page.getByLabel("Mot de passe (8 caractères au moins)").fill("video-dalil-1");
  await choisirCommune(page);
  await page.getByRole("checkbox").check();
  await page.getByRole("button", { name: "Créer mon compte" }).click();
}

const { defaultBrowserType: _ignored, ...pixel } = devices["Pixel 5"];
test.use({ ...pixel, viewport: { width: 360, height: 780 }, deviceScaleFactor: 3, colorScheme: "light",
  geolocation: { latitude: 35.6987, longitude: -0.6349 }, permissions: ["geolocation"], actionTimeout: 15_000 });

test("écrans de la vidéo", async ({ page, browser }) => {
  test.setTimeout(600_000);

  // Magasin vérifié et géré, près de Karim, avec des pièces d'allumage en stock (base des tests seulement)
  const gerantCtx = await browser.newContext({ ...pixel, viewport: { width: 360, height: 780 }, deviceScaleFactor: 3 });
  const gerant = await gerantCtx.newPage();
  await inscrire(gerant, "Rachid", `0556${uniq}`);
  await gerant.getByRole("heading", { name: "Bienvenue sur DALIL" }).waitFor();
  const gTok = await sessionToken(gerant);
  const me = await (await gerant.request.get(`${BASE}/api/v1/auth/me`, { headers: { Authorization: `Bearer ${gTok}` } })).json();
  const shopId = execFileSync(PY_PATH, ["-c", `
import sqlite3, sys
from datetime import datetime, timezone
c = sqlite3.connect(sys.argv[1])
now = datetime.now(timezone.utc).isoformat()
cat = lambda s: c.execute("select id from part_categories where slug=?", (s,)).fetchone()[0]
cur = c.execute("insert into shops (name, phone, status, owner_user_id, verified_at, shop_type, parts_origin, source, is_demo, lat, lng, created_at, updated_at) values (?,?,?,?,?,?,?,?,?,?,?,?,?)",
                ("[DÉMO] Pièces Auto El Bahia", "+213557000111", "verified", int(sys.argv[2]), now, "pieces", "[]", "terrain", 1, 35.7012, -0.6301, now, now))
sid = cur.lastrowid
for slug, titre, prix in (("bougies-allumage", "[DÉMO] Bougies d'allumage (jeu de 4)", 2800), ("bobine-allumage", "[DÉMO] Bobine d'allumage", 6500),
                          ("plaquettes-avant", "[DÉMO] Plaquettes de frein avant", 4500)):
    c.execute("insert into products (shop_id, category_id, title, condition, price, in_stock, updated_at, price_confirmed_at) values (?,?,?,?,?,?,?,?)",
              (sid, cat(slug), titre, "neuf", prix, 1, now, now))
for i, (nom, spec, lat, lng) in enumerate((("[DÉMO] Garage Moteur Plus Hai Sabah", '["electricite", "diagnostic-electronique", "moteur-distribution"]', 35.7031, -0.6280),
                             ("[DÉMO] Garage Benali Mécanique générale", '["mecanique-generale", "freinage-suspension"]', 35.6950, -0.6402),
                             ("[DÉMO] Dépannage El Bahia 24h/24", '["depannage", "mecanique-generale"]', 35.7055, -0.6390))):
    c.execute("insert into shops (name, phone, status, verified_at, shop_type, specialties, parts_origin, source, is_demo, lat, lng, hours, created_at, updated_at) values (?,?,?,?,?,?,?,?,?,?,?,?,?,?)",
              (nom, f"+21355700022{i}", "verified", now, "garage", spec, "[]", "terrain", 1, lat, lng, "Sam-Jeu 8h-18h", now, now))
c.commit()
print(sid)
`, DB, String(me.id)]).toString().trim();

  // Karim : compte client et sa voiture
  await page.goto(`${BASE}/`);
  await shot(page, "01-accueil-visiteur");
  await inscrire(page, "Karim", `0557${uniq}`);
  await page.getByRole("heading", { name: "Bienvenue sur DALIL" }).waitFor();
  const token = await sessionToken(page);
  const headers = { Authorization: `Bearer ${token}` };
  const car = await (await page.request.post(`${BASE}/api/v1/me/vehicles`, { headers, data: {
    plate: `${uniq}-116-31`, label: "Renault Clio 4", year: 2016, mileage_km: 92000 } })).json();

  await etape("accueil", async () => { await page.goto(`${BASE}/`); await shot(page, "02-accueil"); });

  // Diagnostic
  await etape("diagnostic", async () => {
    await page.getByLabel("Décrivez le problème").fill("Le moteur a des ratés et tremble au ralenti, il manque de puissance");
    await shot(page, "03-saisie", false, async (p) => {
      await p.getByLabel("صف المشكل").fill("Le moteur a des ratés et tremble au ralenti, il manque de puissance");
    });
    if (LANG !== "fr") await page.getByLabel("Décrivez le problème").fill("Le moteur a des ratés et tremble au ralenti, il manque de puissance");
    await page.getByRole("button", { name: "Trouver la panne" }).click();
    await page.getByRole("heading", { name: "Causes probables" }).waitFor({ timeout: 120_000 });
    await shot(page, "04-resultat");
  });
  const resultatUrl = page.url();

  // Magasins proches, puis triés par prix
  await etape("magasins", async () => {
    await page.getByRole("link", { name: "Voir les magasins" }).first().click();
    await page.locator(".shop").first().waitFor({ timeout: 60_000 });
    await shot(page, "05-magasins");
    await page.getByRole("button", { name: "Prix", exact: true }).click();
    await page.waitForTimeout(1500);
    await shot(page, "06-magasins-prix");
  });

  // Mécaniciens conseillés après le diagnostic
  await etape("garages", async () => {
    await page.goto(resultatUrl);
    const lien = page.getByRole("link", { name: /garage|mécanicien/i }).first();
    if (await lien.count()) await lien.click(); else await page.goto(`${BASE}/garages`);
    await page.waitForLoadState("networkidle");
    await shot(page, "07-garages");
  });

  // Fiche du magasin, avis, mise de côté
  await etape("fiche", async () => { await page.goto(`${BASE}/magasins/${shopId}`); await shot(page, "08-fiche-magasin"); });
  await etape("avis", async () => {
    const card = page.locator(".ratings");
    await card.getByRole("button", { name: "Donner mon avis" }).click();
    await card.getByRole("group", { name: "Votre note" }).getByRole("radio", { name: "5 étoiles" }).check();
    await card.getByRole("group", { name: "Accueil du vendeur" }).getByRole("radio", { name: "5 étoiles" }).check();
    await card.getByLabel("Votre avis").fill("Pièce trouvée tout de suite, bon prix et vendeur très accueillant.");
    await card.scrollIntoViewIfNeeded();
    await card.screenshot({ path: `${OUT}/09-avis-saisie.png` });
    await card.getByRole("button", { name: "Publier mon avis" }).click();
    await card.getByRole("status").waitFor();
    if (LANG !== "fr") { await page.context().addCookies([{ name: "dalil_lang", value: LANG, url: BASE }]); await page.reload(); }
    await card.scrollIntoViewIfNeeded();
    await page.waitForTimeout(700);
    await card.screenshot({ path: `${OUT}/09b-avis.png` });
    if (LANG !== "fr") { await page.context().addCookies([{ name: "dalil_lang", value: "fr", url: BASE }]); await page.reload(); }
  });
  let code = "";
  await etape("mise de côté", async () => {
    await page.goto(`${BASE}/magasins/${shopId}`);
    await page.getByRole("button", { name: "Mettre de côté" }).first().click();
    await page.getByRole("button", { name: "4 heures" }).click();
    if (LANG === "fr") await shot(page, "10-mise-de-cote-choix", false);   // en arabe, le rechargement viderait le formulaire
    await page.getByRole("button", { name: "Demander au magasin" }).click();
    const sent = page.locator(".hold-done");
    await sent.waitFor();
    await sent.scrollIntoViewIfNeeded();
    await shot(page, "11-mise-de-cote-envoyee", false);
    code = ((await sent.textContent()) || "").match(/retrait (\d{4})/)?.[1] || "";
  });

  // Côté magasin : la demande arrive, il la garde ; puis Karim le voit
  await etape("espace magasin", async () => {
    await gerant.goto(`${BASE}/espace-magasin`);
    const holds = gerant.locator(".shop-holds");
    await holds.waitFor();
    await shot(gerant, "20-magasin-demande");
    await holds.getByRole("button", { name: "Je la garde" }).click();
    await holds.locator(".hold-pill").waitFor();
    await shot(gerant, "21-magasin-gardee");
    for (const tab of ["Statistiques", "Catalogue"]) {
      const t = gerant.getByRole("tab", { name: new RegExp(tab) });
      const ar = tab === "Statistiques" ? "الإحصائيات" : "الكتالوج";
      if (await t.count()) { await t.click(); await shot(gerant, `22-magasin-${tab.toLowerCase()}`, true, async (p) => { await p.getByRole("tab", { name: new RegExp(ar) }).click(); }); }
    }
  });
  await etape("demandes", async () => { await page.goto(`${BASE}/demandes`); await shot(page, "12-mes-demandes"); });

  // Panne sur la route
  await etape("panne", async () => { await page.goto(`${BASE}/panne`); await shot(page, "13-panne"); });

  // Carnet de la voiture : entretien, papiers, pleins
  await etape("carnet", async () => {
    await page.request.post(`${BASE}/api/v1/me/vehicles/${car.id}/maintenance`, { headers, data: {
      items: ["vidange", "filtre-air"], km: 91500, price: 18500, place: "Garage du quartier", note: "Huile 5W40" } });
    const iso = (d: number) => new Date(Date.now() + 3_600_000 + d * 86_400_000).toISOString().slice(0, 10);
    await page.request.post(`${BASE}/api/v1/me/vehicles/${car.id}/papers`, { headers, data: {
      kind: "assurance", done_on: iso(-360), valid_until: iso(5), provider: "Assureur" } });
    await page.request.post(`${BASE}/api/v1/me/vehicles/${car.id}/papers`, { headers, data: {
      kind: "controle", done_on: iso(-200), valid_until: iso(530), provider: "Centre de contrôle", price: 2500 } });
    await page.goto(`${BASE}/compte`);
    await shot(page, "14-compte");
    const AR: Record<string, string> = { Entretien: "الصيانة", Papiers: "الوثائق", "Son du moteur": "صوت المحرك" };
    for (const [bouton, nom] of [["Entretien", "15-entretien"], ["Papiers", "16-papiers"], ["Son du moteur", "18-son"]]) {
      await etape(bouton, async () => {
        await page.goto(`${BASE}/compte`);
        await page.getByRole("button", { name: bouton }).first().click();
        await page.waitForTimeout(800);
        await shot(page, nom, true, async (p) => { await p.getByRole("button", { name: AR[bouton] }).first().click(); await p.waitForTimeout(800); });
      });
    }
  });
  await etape("accueil rappel", async () => { await page.goto(`${BASE}/`); await shot(page, "19-accueil-rappel"); });

  // Mécanicien
  await etape("mécanicien", async () => {
    const ctx = await browser.newContext({ ...pixel, viewport: { width: 360, height: 780 }, deviceScaleFactor: 3 });
    const m = await ctx.newPage();
    await inscrire(m, "Mourad", `0555${uniq}`, "Mécanicien");
    await m.getByRole("heading", { name: "Voitures de mes clients" }).waitFor();
    await m.getByRole("button", { name: "Nouvelle voiture" }).click();
    await m.getByLabel("Matricule").fill(`${uniq}-115-31`);
    await m.getByLabel("Prénom du client").fill("Karim");
    await m.getByLabel("Ce qu'elle a").fill("Le moteur tousse à l'accélération");
    await m.getByRole("button", { name: "Ajouter la voiture" }).click();
    await m.waitForTimeout(800);
    await shot(m, "23-mecanicien");
    await m.getByRole("link", { name: new RegExp(`Karim · ${uniq}`) }).click();
    await shot(m, "24-mecanicien-voiture");
    await ctx.close();
  });
  await gerantCtx.close();
});
