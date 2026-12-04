import { expect, test } from "@playwright/test";

test.use({ geolocation: { latitude: 35.6971, longitude: -0.6337 }, permissions: ["geolocation"] });

test("en panne sur la route : depuis l'accueil, numéros d'urgence, sécurité, position à partager, secours proches", async ({ page }) => {
  await page.goto("/");
  await page.getByRole("link", { name: /En panne sur la route/ }).click();
  await expect(page.getByRole("heading", { name: "En panne sur la route", level: 1 })).toBeVisible();
  for (const n of ["14", "1055", "17"]) await expect(page.locator(`a[href="tel:${n}"]`)).toBeVisible();
  await expect(page.locator(".roadside-steps li")).toHaveCount(6);
  await expect(page.getByRole("heading", { name: "Dépanneurs" })).toBeVisible();

  // Localisation déjà autorisée : la position est lue toute seule, sans bouton à toucher
  await expect(page.getByText("Position trouvée : 35.69710, -0.63370")).toBeVisible();
  await expect(page.getByRole("button", { name: "Trouver ma position" })).toHaveCount(0);
  const wa = page.getByRole("link", { name: "Envoyer par WhatsApp" });
  await expect(wa).toHaveAttribute("href", /maps\.google\.com%2F%3Fq%3D35\.69710%2C-0\.63370/);
});
