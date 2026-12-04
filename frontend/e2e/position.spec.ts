import { expect, test } from "@playwright/test";

// Position lue automatiquement et listes du plus près au plus loin ; bouton « Itinéraire » vers Google Maps.

test.describe("localisation pas encore autorisée", () => {
  test("accueil : la carte « Autoriser la localisation » s'affiche une fois ; « Pas maintenant » la retire", async ({ page }) => {
    await page.goto("/");
    const card = page.locator(".geo-ask");
    await expect(card).toContainText("Voir les plus près de vous");
    await expect(card.getByRole("button", { name: "Autoriser la localisation" })).toBeVisible();
    await card.getByRole("button", { name: "Pas maintenant" }).click();
    await expect(card).toHaveCount(0);
    await page.reload();
    await expect(page.getByRole("heading", { level: 1 })).toBeVisible();
    await expect(page.locator(".geo-ask")).toHaveCount(0);
  });
});

test.describe("localisation autorisée", () => {
  test.use({ geolocation: { latitude: 35.6987, longitude: -0.6349 }, permissions: ["geolocation"] });

  test("magasins d'une pièce : du plus près au plus loin, tri par prix, itinéraire", async ({ page }) => {
    await page.goto("/");
    await expect(page.locator(".geo-ask")).toHaveCount(0);           // déjà autorisée : rien à demander
    await page.goto("/pieces");
    await page.getByLabel("Nom de la pièce").fill("plaquettes avant");
    await page.getByRole("button", { name: "Voir les magasins" }).first().click();
    await expect(page.getByText("Classés du plus près au plus loin de votre position.")).toBeVisible({ timeout: 30_000 });
    await expect(page.getByRole("button", { name: "Les plus près" })).toHaveAttribute("aria-pressed", "true");
    const km = async () => (await page.locator(".shop .shop-distance").allTextContents())
      .map((x) => Number(x.replace(/[^\d,.]/g, "").replace(",", ".")));
    await expect.poll(async () => (await km()).length, { timeout: 30_000 }).toBeGreaterThan(1);
    const d = await km();
    expect(d).toEqual([...d].sort((a, b) => a - b));
    // Itinéraire : un vrai magasin -> lien Google Maps en itinéraire ; un magasin fictif -> bloqué, avec l'explication
    // (d'autres tests inscrivent de vrais magasins près de cette position : le premier n'est pas forcément fictif)
    await page.waitForLoadState("networkidle");                    // liste rechargée avec la position : stable
    const real = page.locator(".shop", { hasNot: page.locator(".tag-demo") }).getByRole("link", { name: "Itinéraire" });
    if (await real.count()) await expect(real.first()).toHaveAttribute("href", /google\.com\/maps\/dir\/\?api=1&destination=/);
    const demo = page.locator(".shop", { has: page.locator(".tag-demo") }).first();
    await demo.getByRole("link", { name: "Itinéraire" }).click();
    await expect(demo.getByRole("status")).toContainText("fictif");
    // Meilleur prix : le moins cher d'abord
    await page.getByRole("button", { name: "Prix", exact: true }).click();
    await expect(page.getByRole("button", { name: "Prix", exact: true })).toHaveAttribute("aria-pressed", "true");
    await expect.poll(async () => {
      const p = (await page.locator(".offer-price").allTextContents()).map((x) => Number(x.replace(/\D/g, "")));
      return p.length > 0 && p.join() === [...p].sort((a, b) => a - b).join();
    }).toBe(true);
  });
});
