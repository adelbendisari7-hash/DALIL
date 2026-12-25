import { connect, createServer, type Socket } from "node:net";
import { expect, test, type Page } from "@playwright/test";

// Corrections de l'audit du 24/12/2026 (docs/audit-20261224.md) : alertes de danger, lien partagé, application sans réseau.

async function diagnostiquer(page: Page, texte: string) {
  await page.goto("/");
  await page.getByLabel("Décrivez le problème").fill(texte);
  await page.getByRole("button", { name: "Trouver la panne" }).click();
  await expect(page).toHaveURL(/\/diagnostic\/\d+/);
}

test("feu : consigne de sécurité d'abord, aucune pièce proposée", async ({ page }) => {
  await diagnostiquer(page, "la voiture prend feu");
  await expect(page.getByRole("alert").filter({ hasText: "Protection civile" })).toBeVisible();
  await expect(page.getByRole("link", { name: "Trouver un magasin" })).toHaveCount(0);
});

test("« Envoyer à mon mécanicien » : le lien s'ouvre sur un autre téléphone, sans compte", async ({ page, browser }) => {
  await page.addInitScript(() => {
    Object.defineProperty(navigator, "share", { value: async (d: ShareData) => { (window as unknown as { __lien: string }).__lien = d.url!; } });
  });
  await diagnostiquer(page, "ça grince fort quand je freine en descente depuis une semaine");
  await page.getByRole("button", { name: "Envoyer à mon mécanicien" }).click();
  const lien = await page.evaluate(() => (window as unknown as { __lien: string }).__lien);
  expect(lien).toMatch(/\/diagnostic\/\d+#acces=/);

  const autre = await (await browser.newContext()).newPage();
  await autre.goto(lien.split("#")[0]);                                   // sans l'accès : rien
  await expect(autre.getByRole("heading", { name: "Causes probables" })).toHaveCount(0);
  await autre.goto("about:blank");
  await autre.goto(lien);
  await expect(autre.getByRole("heading", { name: "Causes probables" })).toBeVisible();
  expect(autre.url()).not.toContain("acces");                             // retiré de l'adresse, gardé sur le téléphone
  await autre.reload();
  await expect(autre.getByRole("heading", { name: "Causes probables" })).toBeVisible();
  await autre.context().close();
});

test("sans réseau : les pages de l'application installée s'ouvrent, même jamais visitées", async ({ browser, baseURL }) => {
  // Relais que l'on coupe : le service worker voit une vraie panne de réseau
  const sockets = new Set<Socket>();
  const relais = createServer((s) => {
    sockets.add(s);
    const u = connect(Number(new URL(baseURL!).port), "localhost");
    s.pipe(u).pipe(s);
    s.on("error", () => u.destroy());
    u.on("error", () => s.destroy());
    s.on("close", () => sockets.delete(s));
  });
  await new Promise<void>((ok) => relais.listen(0, "localhost", ok));
  const site = `http://localhost:${(relais.address() as { port: number }).port}`;
  const context = await browser.newContext();
  const page = await context.newPage();
  const erreurs: string[] = [];
  // nº 418 : hors connexion, page gardée sans sa pièce (« ?part= ») ; React la redessine avec la bonne, vérifiée plus bas.
  page.on("pageerror", (e) => { if (!String(e).includes("#418")) erreurs.push(String(e)); });
  await page.goto(site);
  await page.waitForFunction(() => Boolean(navigator.serviceWorker?.controller));
  await page.goto(site);                                                   // les listes de référence sont lues une fois
  await page.waitForLoadState("networkidle");

  expect(erreurs, "avec réseau").toEqual([]);

  relais.close();
  for (const s of sockets) s.destroy();
  for (const chemin of ["/", "/pieces", "/panne", "/magasins?category=2&part=plaquettes", "/garages", "/demandes", "/occasion"]) {
    await page.goto(site + chemin);
    await expect(page.locator("main")).not.toBeEmpty();
    await page.waitForTimeout(700);                                        // le temps des requêtes qui échouent
    await expect(page.getByText("Application error"), chemin).toHaveCount(0);
    if (chemin.includes("part=")) await expect(page.locator("main")).toContainText("plaquettes");
    expect(erreurs, chemin).toEqual([]);
    await page.screenshot({ path: test.info().outputPath(`hors-ligne${chemin.split("?")[0].replace("/", "-")}.png`) });
  }
  await context.close();
});
