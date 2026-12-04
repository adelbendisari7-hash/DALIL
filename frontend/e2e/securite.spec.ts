import { expect, test, type Page } from "@playwright/test";
import { createHmac } from "node:crypto";

// Sécurité (docs/securite.md) côté site : double authentification, redirection ouverte, en-têtes, déconnexion.
const uniq = () => String(Date.now() % 1_000_000 + Math.floor(Math.random() * 1000)).padStart(6, "0").slice(-6);
const phone = () => `0556${uniq()}`;
const PASSWORD = "Securite-e2e-2026";

/** Code TOTP (RFC 6238) calculé comme l'application d'authentification du téléphone. */
function totp(secret: string, step = Math.floor(Date.now() / 30_000)): string {
  const alphabet = "ABCDEFGHIJKLMNOPQRSTUVWXYZ234567";
  let bits = "";
  for (const c of secret.replace(/=+$/, "")) bits += alphabet.indexOf(c).toString(2).padStart(5, "0");
  const key = Buffer.from(bits.match(/.{8}/g)!.map((b) => parseInt(b, 2)));
  const msg = Buffer.alloc(8);
  msg.writeBigUInt64BE(BigInt(step));
  const h = createHmac("sha1", key).update(msg).digest();
  const off = h[h.length - 1] & 0x0f;
  return String((h.readUInt32BE(off) & 0x7fffffff) % 1_000_000).padStart(6, "0");
}

async function inscrire(page: Page, tel: string, next = "/compte") {
  await page.goto(`/connexion?inscription=1&next=${encodeURIComponent(next)}`);
  await page.getByLabel("Prénom").fill("Nadia");
  await page.getByLabel("Nom", { exact: true }).fill("Benali");
  await page.getByLabel("Numéro de mobile").fill(tel);
  await page.getByLabel("Mot de passe (8 caractères au moins)").fill(PASSWORD);
  await page.getByRole("checkbox").check();
  await page.getByRole("button", { name: "Créer mon compte" }).click();
  await expect(page.getByRole("heading", { name: "Bienvenue sur DALIL" })).toBeVisible();
}

test("double authentification : activée dans « Mon compte », puis exigée à la connexion", async ({ page }) => {
  const tel = phone();
  await inscrire(page, tel);
  await page.locator("summary", { hasText: "Sécurité" }).click();
  await page.getByRole("button", { name: "Activer la double authentification" }).click();
  await page.locator("#sec-pw").fill(PASSWORD);
  await page.getByRole("button", { name: "Continuer" }).click();
  await expect(page.getByRole("img", { name: "Code à scanner avec l'application d'authentification" })).toBeVisible();
  const secret = (await page.locator("code").innerText()).trim();
  await page.getByLabel("Code à 6 chiffres").fill(totp(secret));
  await page.getByRole("button", { name: "Activer", exact: true }).click();
  await expect(page.getByText("Double authentification activée. Vos autres appareils sont déconnectés.")).toBeVisible();

  // Déconnexion, puis connexion : le mot de passe seul ne suffit plus
  await page.getByRole("button", { name: "Déconnexion" }).click();
  await page.goto("/connexion");
  await page.getByLabel("Numéro de mobile").fill(tel);
  await page.getByLabel("Mot de passe", { exact: true }).fill(PASSWORD);
  await page.getByRole("button", { name: "Me connecter" }).click();
  const code = page.getByLabel("Code de l'application d'authentification");
  await expect(code).toBeVisible();
  await code.fill(totp(secret, Math.floor(Date.now() / 30_000) + 1));   // le code suivant (l'autre a déjà servi)
  await page.getByRole("button", { name: "Me connecter" }).click();
  await expect(page).not.toHaveURL(/connexion/);
  expect(await page.evaluate(() => localStorage.getItem("dalil.token"))).not.toBeNull();
});

test("redirection ouverte : ?next= vers un autre site ramène sur DALIL", async ({ page }) => {
  const tel = phone();
  await inscrire(page, tel, "/");
  await page.getByRole("button", { name: "Déconnexion" }).click().catch(() => undefined);
  await page.evaluate(() => { localStorage.removeItem("dalil.token"); localStorage.removeItem("dalil.user"); });
  await page.goto("/connexion?next=//pirate.example/connexion");
  await page.getByLabel("Numéro de mobile").fill(tel);
  await page.getByLabel("Mot de passe", { exact: true }).fill(PASSWORD);
  await page.getByRole("button", { name: "Me connecter" }).click();
  await page.waitForURL((u) => !u.pathname.startsWith("/connexion"));
  expect(new URL(page.url()).hostname).toBe("localhost");
});

test("en-têtes de sécurité sur les pages du site", async ({ request }) => {
  const r = await request.get("/");
  const h = r.headers();
  expect(h["content-security-policy"]).toContain("frame-ancestors 'none'");
  expect(h["content-security-policy"]).toContain("object-src 'none'");
  expect(h["x-content-type-options"]).toBe("nosniff");
  expect(h["x-frame-options"]).toBe("DENY");
  expect(h["x-powered-by"]).toBeUndefined();
});

test("déconnexion : le jeton est annulé côté serveur, une copie ne sert plus", async ({ page, request }) => {
  await inscrire(page, phone());
  const token = await page.evaluate(() => localStorage.getItem("dalil.token"));
  expect((await request.get("/api/v1/auth/me", { headers: { Authorization: `Bearer ${token}` } })).status()).toBe(200);
  await page.getByRole("button", { name: "Déconnexion" }).click();
  await expect(page.getByRole("main").getByRole("link", { name: "Connexion" })).toBeVisible();
  expect((await request.get("/api/v1/auth/me", { headers: { Authorization: `Bearer ${token}` } })).status()).toBe(401);
});
