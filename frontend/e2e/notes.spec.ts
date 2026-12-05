import { expect, test } from "@playwright/test";
import { choisirCommune } from "./helpers";

const uniq = () => String(Date.now()).slice(-6);

/** Notes en étoiles (05/12/2026) : un client connecté note un magasin, écrit un avis, le retrouve et le modifie. */
test("noter un magasin : étoiles, accueil, avis ; moyenne affichée ; avis modifiable", async ({ page, request }) => {
  const shops = (await (await request.get("/api/v1/shops?wilaya=31")).json()) as { id: number; is_demo: boolean }[];
  const shop = shops.find((s) => s.is_demo)!;
  // Sans compte : invitation à se connecter, pas de formulaire
  await page.goto(`/magasins/${shop.id}`);
  const card = page.locator(".ratings");
  await expect(card.getByRole("heading", { name: "Notes des clients" })).toBeVisible();
  await expect(card.getByRole("link", { name: "Connectez-vous pour donner votre avis." })).toBeVisible();

  await page.goto(`/connexion?inscription=1&next=/magasins/${shop.id}`);
  await page.getByLabel("Prénom").fill("Amel");
  await page.getByLabel("Nom", { exact: true }).fill("Notes");
  await page.getByLabel("Numéro de mobile").fill(`0556${uniq()}`);
  await page.getByLabel("Mot de passe (8 caractères au moins)").fill("motdepasse-e2e");
  await choisirCommune(page);
  await page.getByRole("checkbox").check();
  await page.getByRole("button", { name: "Créer mon compte" }).click();
  await expect(page.getByRole("heading", { name: "Bienvenue sur DALIL" })).toBeVisible();

  await page.goto(`/magasins/${shop.id}`);
  await card.getByRole("button", { name: "Donner mon avis" }).click();
  await card.getByRole("button", { name: "Publier mon avis" }).click();
  await expect(card.getByRole("alert")).toHaveText("Choisissez de 1 à 5 étoiles.");
  await card.getByRole("group", { name: "Votre note" }).getByRole("radio", { name: "4 étoile(s)" }).check();
  await card.getByRole("group", { name: "Accueil du vendeur" }).getByRole("radio", { name: "5 étoile(s)" }).check();
  await card.getByLabel("Votre avis").fill("Pièce trouvée, appelez le 0661 22 33 44");
  await card.getByRole("button", { name: "Publier mon avis" }).click();
  await expect(card.getByRole("status")).toHaveText("Merci, votre avis est enregistré.");
  const mine = card.locator(".rating-item", { hasText: "Amel" });
  await expect(mine).toContainText("Pièce trouvée");
  await expect(mine).not.toContainText("0661");                    // numéro retiré du texte publié
  await expect(mine).toContainText("Accueil du vendeur : 5/5");
  await expect(card.locator(".rating-summary")).toBeVisible();
  // Modifier son avis
  await card.getByRole("group", { name: "Votre note" }).getByRole("radio", { name: "2 étoile(s)" }).check();
  await card.getByRole("button", { name: "Modifier mon avis" }).click();
  await expect(card.getByRole("status")).toHaveText("Merci, votre avis est enregistré.");
  await expect(card.getByRole("img", { name: /^2,0 sur 5/ }).or(card.getByLabel(/^2,0 sur 5/)).first()).toBeVisible();
});
