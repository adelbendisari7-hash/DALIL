import { expect, test, type Page } from "@playwright/test";
import { choisirCommune } from "./helpers";

// Son du moteur : micro simulé par Chromium (un son de test continu, toujours le même). Deux prises de référence,
// puis un contrôle : le même son -> « comme d'habitude ». Environ 50 s : trois enregistrements de 15 s.
test.use({ launchOptions: { args: ["--use-fake-device-for-media-stream", "--use-fake-ui-for-media-stream"] } });
test.setTimeout(180_000);

const uniq = () => String(Date.now() % 1_000_000 + Math.floor(Math.random() * 1000)).padStart(6, "0").slice(-6);

async function inscrireAvecVoiture(page: Page) {
  await page.goto("/connexion?inscription=1&next=/compte");
  await page.getByLabel("Prénom").fill("Samir");
  await page.getByLabel("Nom", { exact: true }).fill("Moteur");
  await page.getByLabel("Numéro de mobile").fill(`0555${uniq()}`);
  await page.getByLabel("Mot de passe (8 caractères au moins)").fill("motdepasse-e2e");
  await choisirCommune(page);
  await page.getByRole("checkbox").check();
  await page.getByRole("button", { name: "Créer mon compte" }).click();
  await expect(page.getByRole("heading", { name: "Bienvenue sur DALIL" })).toBeVisible();
  await page.getByLabel("Matricule").fill(`${uniq()}-1${String(10 + Math.floor(Math.random() * 15))}-31`);
  await page.getByLabel("Marque").selectOption({ label: "Renault" });
  await page.getByLabel("Modèle", { exact: true }).selectOption({ label: "Clio 4" });
  await expect.poll(() => page.getByLabel("Année").locator("option").count()).toBeGreaterThan(1);
  await page.getByLabel("Année").selectOption({ index: 1 });
  const engine = page.getByLabel("Motorisation");
  const chosen = page.locator(".ok", { hasText: "Clio 4" });
  await expect(chosen.or(engine)).toBeVisible();
  if (!(await chosen.isVisible())) await engine.selectOption({ index: 1 }, { timeout: 3000 }).catch(() => undefined);
  await expect(chosen).toBeVisible();
  await page.getByRole("button", { name: "Enregistrer la voiture" }).click();
}

test("son du moteur : empreinte en deux prises, puis contrôle « comme d'habitude »", async ({ page }) => {
  await inscrireAvecVoiture(page);
  await page.getByRole("button", { name: "Son du moteur" }).click();
  const panel = page.locator(".engine-sound");
  await expect(panel).toContainText("Votre moteur sonne-t-il comme d'habitude ?");
  await expect(panel).toContainText("Enregistrements de référence : 0 sur 2");
  await panel.getByRole("button", { name: "Enregistrer mon moteur (15 s)" }).click();
  await expect(panel.getByRole("status")).toContainText("Enregistrement…");
  await expect(panel).toContainText("Enregistrements de référence : 1 sur 2", { timeout: 30_000 });
  await panel.getByRole("button", { name: "Enregistrer une autre prise (15 s)" }).click();
  await expect(panel).toContainText("Empreinte prête (2 enregistrements).", { timeout: 30_000 });
  await panel.getByRole("button", { name: "Contrôler le son maintenant (15 s)" }).click();
  await expect(panel.locator(".sound-result")).toContainText("Le son est comme d'habitude.", { timeout: 30_000 });
  await expect(panel.locator(".sound-history")).toContainText("Le son est comme d'habitude.");

  // Depuis l'accueil : « Faire écouter le bruit » avec cette voiture -> comparé à son empreinte
  await page.goto("/");
  await page.getByRole("button", { name: /Clio 4/ }).first().click();
  const noise = page.locator(".input-mode", { hasText: "Faire écouter le bruit" });
  await noise.getByRole("button", { name: "Enregistrer le bruit (15 s)" }).click();
  await expect(noise.locator(".sound-result")).toContainText("Comparé au son habituel de votre voiture : Le son est comme d'habitude.",
    { timeout: 30_000 });
});

test("accueil : dicter ou faire écouter le bruit ; sans modèle ni empreinte, le site le dit", async ({ page }) => {
  await page.goto("/");
  await expect(page.locator(".input-mode", { hasText: "Le dire à voix haute" })).toBeVisible();
  const noise = page.locator(".input-mode", { hasText: "Faire écouter le bruit" });
  await expect(noise).toContainText("téléphone près du bruit");
  await noise.getByRole("button", { name: "Enregistrer le bruit (15 s)" }).click();
  await expect(noise.getByRole("status")).toContainText("Enregistrement…");
  await expect(noise.getByRole("alert")).toContainText("Analyse du bruit indisponible pour le moment", { timeout: 30_000 });
});
