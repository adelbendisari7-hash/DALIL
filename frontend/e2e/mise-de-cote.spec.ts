import { expect, test, type Page } from "@playwright/test";
import { execFileSync } from "node:child_process";
import { resolve } from "node:path";
import { PY_PATH, sessionToken, choisirCommune } from "./helpers";

const uniq = () => String(Date.now() % 1_000_000 + Math.floor(Math.random() * 1000)).padStart(6, "0").slice(-6);

async function inscrire(page: Page, tel: string, prenom: string, next = "/") {
  await page.goto(`/connexion?inscription=1&next=${next}`);
  await page.getByLabel("Prénom").fill(prenom);
  await page.getByLabel("Nom", { exact: true }).fill("Test");
  await page.getByLabel("Numéro de mobile").fill(tel);
  await page.getByLabel("Mot de passe (8 caractères au moins)").fill("motdepasse-e2e");
  await choisirCommune(page);
  await page.getByRole("checkbox").check();
  await page.getByRole("button", { name: "Créer mon compte" }).click();
  await expect(page.getByRole("heading", { name: "Bienvenue sur DALIL" })).toBeVisible();
}

test("pièce mise de côté : le client demande, le magasin la garde, le client le voit", async ({ page, browser }) => {
  // Gérant d'un magasin vérifié avec un produit en stock (écrit dans la base des tests)
  const n = uniq();
  await inscrire(page, `0556${n}`, "Gérant");
  const token = await sessionToken(page);
  const me = await (await page.request.get("/api/v1/auth/me", { headers: { Authorization: `Bearer ${token}` } })).json();
  const shopId = execFileSync(PY_PATH, ["-c", `
import sqlite3, sys
from datetime import datetime, timezone
c = sqlite3.connect(sys.argv[1])
now = datetime.now(timezone.utc).isoformat()
cat = c.execute("select id from part_categories where parent_id is not null order by id").fetchone()[0]
cur = c.execute("insert into shops (name, phone, status, owner_user_id, verified_at, shop_type, parts_origin, source, is_demo, created_at, updated_at) values (?,?,?,?,?,?,?,?,?,?,?)",
                (f"[TEST] Magasin de côté {sys.argv[3]}", f"+213557{sys.argv[3]}", "verified", int(sys.argv[2]), now, "pieces", "[]", "terrain", 0, now, now))
sid = cur.lastrowid
c.execute("insert into products (shop_id, category_id, title, condition, price, in_stock, updated_at, price_confirmed_at) values (?,?,?,?,?,?,?,?)",
          (sid, cat, "[TEST] Plaquettes avant", "neuf", 4800, 1, now, now))
c.commit()
print(sid)
`, resolve(__dirname, "../../backend/e2e.db"), String(me.id), n]).toString().trim();

  // Le client demande de garder la pièce 4 heures
  const ctx = await browser.newContext();
  const client = await ctx.newPage();
  await inscrire(client, `0557${n}`, "Karima", `/magasins/${shopId}`);
  await client.goto(`/magasins/${shopId}`);
  await client.getByRole("button", { name: "Mettre de côté" }).click();
  await client.getByRole("button", { name: "4 heures" }).click();
  await client.getByRole("button", { name: "Demander au magasin" }).click();
  const sent = client.locator(".hold-done");
  await expect(sent).toContainText("Code de retrait");
  const code = (await sent.textContent())!.match(/retrait (\d{4})/)![1];

  // Le magasin voit le prénom et le code, et la garde
  await page.goto("/espace-magasin");
  const holds = page.locator(".shop-holds");
  await expect(holds).toContainText(`Karima · code ${code}`);
  await holds.getByRole("button", { name: "Je la garde" }).click();
  await expect(holds.locator(".hold-pill")).toHaveText("Gardée pour vous");

  // Le client le voit dans « Mes demandes »
  await client.goto("/demandes");
  await expect(client.locator(".hold").first()).toContainText("Gardée pour vous");
  await expect(client.locator(".hold").first()).toContainText(`Code de retrait : ${code}`);
  await ctx.close();
});
