import { expect, test } from "@playwright/test";

const SHOT = process.env.CAPTURE_DIR;

test("chargement : l'écrou du logo tourne sur la page et dans la barre du haut, puis s'arrête", async ({ page }) => {
  // Serveur volontairement lent : la liste des magasins met 2,5 s à arriver
  await page.route("**/api/v1/shops/recommend**", async (route) => {
    await new Promise((r) => setTimeout(r, 2500));
    await route.continue();
  });
  await page.goto("/magasins?category=1&part=Test");
  const loader = page.locator(".loading .logo-mark.is-spinning");
  await expect(loader).toBeVisible();
  await expect(page.getByRole("status").filter({ hasText: "Chargement" })).toBeVisible();
  await expect(page.locator(".brand .logo-mark.is-spinning")).toBeVisible();      // requête de plus de 300 ms
  await expect(page.locator(".brand")).toHaveAttribute("aria-busy", "true");
  if (SHOT) await page.screenshot({ path: `${SHOT}/chargement.png` });
  await expect(loader).toHaveCount(0, { timeout: 15_000 });
  await expect(page.locator(".brand .logo-mark.is-spinning")).toHaveCount(0);
  await expect(page.locator(".brand")).toHaveAttribute("aria-busy", "false");
});

test("aperçu des liens et icônes : image de partage, favicon, icônes masquables et badge des notifications", async ({ page, request }) => {
  await page.goto("/");
  await expect(page.locator('meta[property="og:image"]')).toHaveAttribute("content", /\/og\.png$/);
  await expect(page.locator('meta[name="twitter:card"]')).toHaveAttribute("content", "summary_large_image");
  await expect(page.locator('link[rel="icon"][href="/favicon.ico"]')).toHaveCount(1);
  const manifest = await (await request.get("/manifest.webmanifest")).json();
  expect(manifest.icons.filter((i: { purpose: string }) => i.purpose === "maskable")).toHaveLength(2);
  for (const f of ["/og.png", "/favicon.ico", "/icon-maskable-512.png", "/badge-96.png", "/apple-touch-icon.png"]) {
    expect((await request.get(f)).status(), f).toBe(200);
  }
});
