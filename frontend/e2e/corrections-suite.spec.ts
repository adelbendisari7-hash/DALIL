import { expect, test, type Page } from "@playwright/test";
import { choisirCommune } from "./helpers";

// Suite des corrections de l'audit du 24/12/2026 (docs/audit-20261224.md) : page « Magasins », adresses fausses, arabe,
// panne de réseau, déconnexion, titres des pages.

const tel = () => `0556${String(Date.now()).slice(-6)}`;

async function inscrire(page: Page, suite: string, numero: string) {
  await page.goto(`/connexion?next=${encodeURIComponent(suite)}`);
  await page.getByRole("tab", { name: "Créer un compte" }).click();
  await page.getByLabel("Prénom").fill("Nadia");
  await page.getByLabel("Nom", { exact: true }).fill("Essai");
  await page.getByLabel("Numéro de mobile").fill(numero);
  await page.getByLabel("Mot de passe (8 caractères au moins)").fill("motdepasse-e2e");
  await choisirCommune(page);
  await page.getByRole("checkbox").check();
  await page.getByRole("button", { name: "Créer mon compte" }).click();
}

test("onglet « Magasins » : la liste pour un client, l'espace magasin par un lien", async ({ page }) => {
  await page.goto("/");
  await page.getByRole("link", { name: "Magasins", exact: true }).click();
  await expect(page).toHaveURL(/\/magasins$/);
  await expect(page.getByRole("heading", { level: 1, name: "Magasins de pièces" })).toBeVisible();
  await expect(page).toHaveTitle(/Magasins de pièces · DALIL/);
  const premier = page.locator(".shop").first();
  await expect(premier).toBeVisible();
  await expect(page.locator(".shop", { hasText: "démo" }).first()).toBeVisible();
  await expect(page.locator(".shop", { hasText: "démo" }).getByText("Vérifié par DALIL")).toHaveCount(0);   // fictif, donc jamais vérifié
  await page.getByRole("button", { name: "Carte" }).click();
  await expect(page.getByRole("region", { name: "Carte des magasins" })).toBeVisible();
  await page.getByRole("link", { name: "Ouvrir l'espace magasin" }).click();
  await expect(page).toHaveURL(/espace-magasin/);
});

test("adresses fausses : « introuvable », pas une panne du serveur", async ({ page }) => {
  for (const chemin of ["/diagnostic/abc", "/magasins/abc", "/diagnostic/99999999999999999999", "/magasins/99999999999999999999"]) {
    await page.goto(chemin);
    await expect(page.locator("main .err, main [role=alert]").first(), chemin).toContainText(/introuvable|n'existe/i);
  }
});

test("en arabe : aucune erreur de React, communes et horaires lisibles, administration traduite", async ({ page, context, baseURL }) => {
  await context.addCookies([{ name: "dalil_lang", value: "ar", url: baseURL! }]);
  const erreurs: string[] = [];
  page.on("pageerror", (e) => erreurs.push(String(e)));
  for (const chemin of ["/", "/pieces", "/magasins", "/garages", "/occasion", "/panne", "/connexion", "/demandes"]) {
    await page.goto(chemin);
    await page.waitForLoadState("networkidle");
    expect(await page.evaluate(() => document.documentElement.dir), chemin).toBe("rtl");
    const large = await page.evaluate(() => document.documentElement.scrollWidth - window.innerWidth);
    expect(large, `débordement : ${chemin}`).toBeLessThanOrEqual(0);
  }
  expect(erreurs).toEqual([]);
  await page.goto("/magasins");
  const fiche = page.locator(".shop", { hasText: "تجريبي" }).first();
  await expect(fiche).toBeVisible();
  await expect(fiche).not.toContainText(/\d+h\d*-\d+h/);           // « 8h-18h » se retournait dans une ligne arabe
});

test("panne de réseau : « Réessayer », jamais une liste vide", async ({ page }) => {
  await page.route("**/api/v1/shops?**", (r) => r.abort());
  await page.route("**/api/v1/shops", (r) => r.abort());
  await page.goto("/magasins");
  const alerte = page.getByRole("alert").filter({ hasText: "Pas de réponse du serveur" });
  await expect(alerte).toBeVisible();
  await expect(page.getByText("Aucun magasin connu")).toHaveCount(0);
  await page.unrouteAll();
  await alerte.getByRole("button", { name: "Réessayer" }).click();
  await expect(page.locator(".shop").first()).toBeVisible();
});

test("« Connexion » ramène à la page quittée ; la déconnexion efface les traces personnelles du téléphone", async ({ page }) => {
  await page.goto("/occasion");
  await expect(page.getByRole("link", { name: "Connexion", exact: true })).toHaveAttribute("href", /next=%2Foccasion/);
  await page.goto("/");
  await page.getByLabel("Décrivez le problème").fill("ça grince fort quand je freine en descente");
  await page.getByRole("button", { name: "Trouver la panne" }).click();
  await expect(page).toHaveURL(/\/diagnostic\/\d+/);
  await expect(page.getByRole("heading", { name: "Causes probables" })).toBeVisible();
  await inscrire(page, "/compte", tel());
  await expect(page.getByRole("heading", { name: "Bienvenue sur DALIL" })).toBeVisible();
  await page.getByRole("button", { name: "Déconnexion" }).click();
  await expect(page.getByRole("banner").getByRole("link", { name: "Connexion", exact: true })).toBeVisible();
  const restes = await page.evaluate(() => Object.keys(localStorage).filter((k) => /diag|last|requests|vehicle|job/.test(k)));
  expect(restes).toEqual([]);
});

test("moteurs de recherche : plan du site public, espaces privés écartés", async ({ request }) => {
  const robots = await (await request.get("/robots.txt")).text();
  expect(robots).toContain("Disallow: /admin");
  const plan = await (await request.get("/sitemap.xml")).text();
  expect(plan).toContain("/magasins");
  expect(plan).not.toContain("/compte");
});
