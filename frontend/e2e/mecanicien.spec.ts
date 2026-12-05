import { expect, test } from "@playwright/test";
import { choisirCommune } from "./helpers";

const uniq = () => String(Date.now()).slice(-6);

/** Compte mécanicien (05/12/2026) : inscription « Mécanicien », voiture d'un client (prénom seulement), diagnostic
 * rangé dans son historique, onglet « Clients » dans la navigation. */
test("mécanicien : il ajoute la voiture d'un client, la diagnostique et retrouve le diagnostic dans l'historique", async ({ page }) => {
  await page.goto("/connexion?inscription=1");
  await page.getByRole("button", { name: "Mécanicien" }).click();
  await page.getByLabel("Prénom").fill("Mourad");
  await page.getByLabel("Nom", { exact: true }).fill("Garage");
  await page.getByLabel("Numéro de mobile").fill(`0557${uniq()}`);
  await page.getByLabel("Mot de passe (8 caractères au moins)").fill("motdepasse-e2e");
  await choisirCommune(page);
  await page.getByRole("checkbox").check();
  await page.getByRole("button", { name: "Créer mon compte" }).click();
  await expect(page).toHaveURL(/\/mecanicien$/);
  await expect(page.getByRole("heading", { name: "Voitures de mes clients" })).toBeVisible();
  await expect(page.getByRole("link", { name: /clients/i }).first()).toBeVisible();          // onglet de la navigation
  await expect(page.getByText("Inscrire mon garage")).toBeVisible();

  await page.getByRole("button", { name: "Nouvelle voiture" }).click();
  await page.getByLabel("Matricule").fill("12345-115-31");
  await page.getByLabel("Prénom du client").fill("Ali");
  await page.getByLabel("Ce qu'elle a").fill("Bruit au freinage");
  await page.getByRole("button", { name: "Ajouter la voiture" }).click();
  await page.getByRole("link", { name: /Ali · 12345-115-31/ }).click();
  await expect(page.getByRole("heading", { name: "Ali · 12345-115-31" })).toBeVisible();
  await expect(page.getByText("Pas encore de diagnostic ni de demande.")).toBeVisible();

  await page.getByRole("link", { name: "Diagnostiquer" }).click();
  await expect(page.getByRole("status").filter({ hasText: "Diagnostic pour : Ali · 12345-115-31." })).toBeVisible();
  await page.getByLabel("Décrivez le problème").fill("ça grince quand je freine, surtout le matin");
  await page.getByRole("button", { name: "Trouver la panne" }).click();
  await expect(page).toHaveURL(/\/diagnostic\/\d+/);

  await page.goto("/mecanicien");
  await expect(page.getByText("1 diagnostic(s) · 0 demande(s)")).toBeVisible();
  await page.getByRole("link", { name: /Ali · 12345-115-31/ }).click();
  await expect(page.getByRole("heading", { name: "Diagnostics" })).toBeVisible();
  await page.getByRole("button", { name: "Marquer terminée" }).click();
  await expect(page.getByText("Terminée", { exact: true })).toBeVisible();
});
