import { expect, test, type Page } from "@playwright/test";
import { ADMIN_PHONE, choisirCommune, communeOran, OTP, sessionToken } from "./helpers";

// Fonctions du 05/12/2026 : avis d'un mécanicien, voiture d'occasion, lecture à voix haute, carnet imprimable.
const uniq = () => String(Date.now() % 1_000_000 + Math.floor(Math.random() * 1000)).padStart(6, "0").slice(-6);

async function inscrire(page: Page, tel: string, prenom: string, type?: "Mécanicien") {
  await page.goto("/connexion?inscription=1");
  if (type) await page.getByRole("button", { name: type }).click();
  await page.getByLabel("Prénom").fill(prenom);
  await page.getByLabel("Nom", { exact: true }).fill("Essai");
  await page.getByLabel("Numéro de mobile").fill(tel);
  await page.getByLabel("Mot de passe (8 caractères au moins)").fill("motdepasse-e2e");
  await choisirCommune(page);
  await page.getByRole("checkbox").check();
  await page.getByRole("button", { name: "Créer mon compte" }).click();
  await expect(page).not.toHaveURL(/connexion/);
}

async function diagnostiquer(page: Page, texte: string) {
  await page.goto("/");
  await page.getByLabel("Décrivez le problème").fill(texte);
  await page.getByRole("button", { name: "Trouver la panne" }).click();
  await expect(page).toHaveURL(/\/diagnostic\/\d+/);
  await expect(page.getByRole("heading", { name: "Causes probables" })).toBeVisible();
}

test("avis d'un mécanicien : le client le demande, un mécanicien d'Oran répond, le client lit la réponse", async ({ page, browser }) => {
  await inscrire(page, `0556${uniq()}`, "Samir");
  await diagnostiquer(page, "ça grince fort quand je freine en descente depuis une semaine");
  const result = page.url();
  await page.getByRole("button", { name: "Demander l'avis d'un mécanicien" }).click();
  await page.getByLabel(/Votre question/).fill("Faut-il changer les disques aussi ?");
  await page.getByRole("button", { name: "Envoyer", exact: true }).click();
  await expect(page.getByText("Avis demandé : un mécanicien va répondre.")).toBeVisible();

  // Un mécanicien de la même wilaya, sur un autre téléphone
  const other = await browser.newContext();
  const meca = await other.newPage();
  await inscrire(meca, `0557${uniq()}`, "Mourad", "Mécanicien");
  // Se déclarer mécanicien ne suffit pas : son garage doit d'abord être vérifié par l'équipe
  await meca.goto("/mecanicien");
  await expect(meca.getByText("faites d'abord vérifier votre garage")).toBeVisible();
  const api = await (await browser.newContext()).request;
  const garage = await api.post("/api/v1/shops", { headers: { Authorization: `Bearer ${await sessionToken(meca)}` },
    data: { name: "Garage Mourad", shop_type: "garage", commune_id: await communeOran(api) } });
  expect(garage.status()).toBe(201);
  await api.post("/api/v1/auth/otp/request", { data: { phone: ADMIN_PHONE } });
  const admin = await (await api.post("/api/v1/auth/otp/verify", { data: { phone: ADMIN_PHONE, code: OTP } })).json();
  const verifie = await api.post(`/api/v1/admin/shops/${(await garage.json()).id}/verify`,
    { headers: { Authorization: `Bearer ${admin.token}` }, data: { phone_ok: true, address_ok: true, activity_ok: true } });
  expect(verifie.ok()).toBe(true);
  await meca.reload();
  await expect(meca.getByRole("heading", { name: "Avis demandés" })).toBeVisible();
  const cas = meca.locator(".opinion-case").filter({ hasText: "ça grince fort quand je freine" }).first();
  await expect(cas).toBeVisible();
  await expect(cas).not.toContainText("Samir");                       // ni le nom ni le numéro du client
  await cas.getByRole("button", { name: "Donner mon avis" }).click();
  await cas.getByLabel(/Un conseil pour le client/).fill("Mesurez l'épaisseur des disques");
  await cas.getByRole("button", { name: "Envoyer mon avis" }).click();
  await meca.getByRole("button", { name: "Mes réponses" }).click();
  await expect(meca.getByText("Vous avez confirmé").first()).toBeVisible();
  await other.close();

  await page.goto(result);
  await expect(page.getByRole("heading", { name: "L'avis du mécanicien" })).toBeVisible();
  await expect(page.getByText(/^Il confirme\s:/)).toBeVisible();
  await expect(page.getByText("« Mesurez l'épaisseur des disques »")).toBeVisible();
});

test("lecture à voix haute : « Écouter » lit la cause la plus probable", async ({ page }) => {
  // Voix française simulée (les navigateurs des tests n'en ont pas)
  await page.addInitScript(() => {
    const voice = { lang: "fr-FR", name: "Voix de test" };
    class Utterance { text: string; voice: unknown = null; lang = ""; rate = 1; onend: (() => void) | null = null;
      onerror: (() => void) | null = null; constructor(text: string) { this.text = text; } }
    Object.defineProperty(window, "SpeechSynthesisUtterance", { value: Utterance });
    Object.defineProperty(window, "speechSynthesis", { value: {
      getVoices: () => [voice], cancel: () => undefined, addEventListener: () => undefined, removeEventListener: () => undefined,
      speak: (u: Utterance) => { (window as unknown as { __spoken: string }).__spoken = u.text; },
    } });
  });
  await diagnostiquer(page, "ça grince fort quand je freine en descente depuis une semaine");
  await page.getByRole("button", { name: "Écouter" }).click();
  await expect(page.getByRole("button", { name: "Arrêter la lecture" })).toBeVisible();
  const spoken = await page.evaluate(() => (window as unknown as { __spoken: string }).__spoken);
  expect(spoken).toContain("Causes probables");
});

test("voiture d'occasion : liste à cocher, entretiens à prouver, verdict", async ({ page }) => {
  await page.goto("/");
  await page.getByRole("link", { name: "La vérifier avec DALIL" }).click();
  await expect(page.getByRole("heading", { name: "Voiture d'occasion" })).toBeVisible();
  await page.getByRole("textbox", { name: "Année" }).fill("2015");
  await page.getByLabel("Kilométrage annoncé").fill("165000");
  await page.getByRole("button", { name: "Préparer la vérification" }).click();
  await expect(page.getByRole("heading", { name: "Demandez les factures" })).toBeVisible();
  await expect(page.getByText("Courroie (kit) de distribution")).toBeVisible();
  await expect(page.getByText(/\d+ points à vérifier/)).toBeVisible();
  await page.getByRole("group", { name: "Peinture de la même teinte partout" }).getByRole("button", { name: "Problème" }).click();
  await expect(page.getByText("1 point à faire réparer ou à déduire du prix")).toBeVisible();
  await page.getByRole("group", { name: "Carte grise au nom du vendeur" }).getByRole("button", { name: "Problème" }).click();
  await expect(page.getByText("2 problèmes, dont au moins un grave")).toBeVisible();
  // Reprise sur le même téléphone
  await page.reload();
  await expect(page.getByText("2 problèmes, dont au moins un grave")).toBeVisible();
  await page.getByRole("button", { name: "Vérifier une autre voiture" }).click();
  await expect(page.getByRole("button", { name: "Préparer la vérification" })).toBeVisible();
});

test("carnet de la voiture : version complète ou pour un acheteur, enregistrement en PDF", async ({ page, request }) => {
  await inscrire(page, `0558${uniq()}`, "Lina");
  const token = await sessionToken(page);
  const h = { Authorization: `Bearer ${token}` };
  const car = await (await request.post("/api/v1/me/vehicles", { headers: h, data: { plate: `${uniq()}-118-31`, label: "Dacia Logan", mileage_km: 90000 } })).json();
  await request.post(`/api/v1/me/vehicles/${car.id}/maintenance`, { headers: h, data: { items: ["vidange"], km: 90000, done_on: "2026-11-02", price: 6500 } });
  await page.addInitScript(() => { window.print = () => { (window as unknown as { __printed: boolean }).__printed = true; }; });
  await page.goto("/compte");
  await page.getByRole("link", { name: "Carnet PDF" }).first().click();
  await expect(page.getByRole("heading", { name: "Carnet de la voiture" })).toBeVisible();
  await expect(page.getByRole("cell", { name: /^6.500 DA$/ })).toBeVisible();
  await page.getByRole("button", { name: "Pour un acheteur" }).click();
  await expect(page.getByRole("columnheader", { name: "Prix" })).toHaveCount(0);
  await expect(page.getByRole("cell", { name: /Vidange/ })).toBeVisible();
  await page.getByRole("button", { name: "Enregistrer en PDF ou imprimer" }).click();
  expect(await page.evaluate(() => (window as unknown as { __printed: boolean }).__printed)).toBe(true);
});
