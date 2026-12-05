// Construit les nœuds et les liens des diagrammes de classes et du MPD à partir de schema.json (le code réel).
import { readFileSync } from "node:fs";
import path from "node:path";
import { fileURLToPath } from "node:url";

const ICI = path.dirname(fileURLToPath(import.meta.url));
export const SCHEMA = JSON.parse(readFileSync(path.join(ICI, "schema.json"), "utf8"));
const T = Object.fromEntries(SCHEMA.map((t) => [t.name, t]));

export function table(nom) {
  const t = T[nom];
  if (!t) throw new Error(`table inconnue : ${nom}`);
  return t;
}

// Type UML d'une colonne (diagramme de classes)
export function typeUml(sql) {
  const s = sql.toUpperCase();
  if (s.startsWith("VECTOR")) return "Vecteur[1024]";
  if (s.includes("INT") || s === "SERIAL") return "Entier";
  if (s.startsWith("VARCHAR") || s === "TEXT") return "Chaîne";
  if (s.startsWith("FLOAT") || s.startsWith("DOUBLE") || s.startsWith("REAL")) return "Réel";
  if (s.startsWith("BOOL")) return "Booléen";
  if (s.startsWith("TIMESTAMP")) return "DateHeure";
  if (s === "DATE") return "Date";
  if (s.startsWith("JSON")) return "JSON";
  if (s.startsWith("BYTEA")) return "Octets";
  return sql;
}

// Type SQL abrégé (MPD)
export function typeSql(sql) {
  return sql.replace("TIMESTAMP WITH TIME ZONE", "TIMESTAMPTZ").replace("DOUBLE PRECISION", "FLOAT8");
}

// Opérations : fonctions des services (backend/app/services) qui agissent sur la classe
export const OPS = {
  User: ["+ s_inscrire()", "+ se_connecter()", "+ activer_double_auth()", "+ supprimer_compte()"],
  Shop: ["+ open_status() : Chaîne", "+ score_shop(pièce, véhicule, position) : Réel", "+ offers(pièce, véhicule) : Liste",
    "+ possible_duplicates() : Liste", "+ stats(période) : Dict", "+ fast_reply() : Booléen"],
  ShopRating: ["+ had_contact(client, magasin) : Booléen", "+ summary(magasin) : Dict"],
  ShopMember: ["+ membership(compte, magasin) : (rôle, accès)"],
  PartHold: ["+ create()", "+ move(nouvel_état)", "+ cancel()", "+ refresh()"],
  Product: ["+ confirmer_prix()"],
  PricePoint: ["+ enregistrer(produit)"],
  UserVehicle: ["+ schedule() : Liste", "+ due_items() : Liste", "+ papers_status() : Dict", "+ expenses() : Dict",
    "+ recalls() : Liste", "+ booklet(avec_prix) : Dict"],
  VehicleTransfer: ["+ create() : code", "+ preview(code)", "+ accept(code, matricule)"],
  FuelFill: ["+ segments() : Liste", "+ rise() : Booléen"],
  VehicleDocument: ["+ status() : Chaîne", "+ alerts() : Liste"],
  VehicleSoundProfile: ["+ build_profile(prises)", "+ compare(prise) : VehicleSoundCheck"],
  PriceWatch: ["+ alert_count() : Entier"],
  PartCategory: ["+ search_categories(texte) : Liste", "+ category_lineage() : Liste"],
  DiagnosisSession: ["+ run_diagnosis(texte, véhicule, codes) : Dict", "+ affiner(réponses)"],
  PartRequest: ["+ diffuser()", "+ marquer_vue()"],
  MechanicJob: ["+ relancer_diagnostic()", "+ terminer()"],
  SecondOpinion: ["+ request(diagnostic, question)", "+ answer(mécanicien, verdict, panne, pièce)", "+ cancel()"],
  SearchEvent: ["+ demand_near(position) : Liste", "+ unserved() : Liste"],
};

const FK_LABEL = { from_user_id: "cède", accepted_by: "accepte", added_by: "ajouté par", owner_user_id: "gérant",
  mechanic_user_id: "mécanicien", reporter_user_id: "signale", parent_id: "parente" };

// Nœud de classe (attributs sans les clés étrangères, représentées par les associations)
export function classe(nom, opt = {}) {
  const t = table(nom);
  if (opt.court) return { id: nom, kind: "class", name: t.class, attrs: opt.attrs || [], fill: "#eef0f3" };
  const attrs = t.columns.filter((c) => !c.fk).map((c) => `${c.pk ? "!" : ""}- ${c.name} : ${typeUml(c.type)}${c.nullable ? " [0..1]" : ""}`);
  const ops = opt.ops === false ? undefined : (OPS[t.class] || []);
  return { id: nom, kind: "class", name: t.class, attrs, ops, ...(opt.extra || {}) };
}

// Nœud de table (MPD) ; `court` : nom et clé primaire seulement (table d'un autre domaine)
export function tableMpd(nom, opt = {}) {
  const t = table(nom);
  const cols = t.columns.filter((c) => !opt.court || c.pk).map((c) => ({
    key: c.pk && c.fk ? "PK FK" : c.pk ? "PK" : c.fk ? "FK" : c.unique ? "U" : "",
    n: c.name, t: typeSql(c.type) + (c.nullable || c.pk ? "" : " NN"), pk: c.pk,
  }));
  return { id: nom, kind: "table", name: nom, cols, ...(opt.court ? { fill: "#eef0f3" } : {}) };
}

// Liens issus des clés étrangères entre les tables présentes dans `ids`
// mode « classes » : multiplicités UML ; mode « mpd » : pattes de corbeau
export function liens(ids, mode, opt = {}) {
  const set = new Set(ids);
  const out = [];
  const paires = {};
  for (const nom of ids) {
    for (const c of table(nom).columns) {
      if (c.fk && set.has(c.fk.table) && !(opt.sauf || []).includes(`${nom}.${c.name}`)) {
        const k = [nom, c.fk.table].sort().join("|");
        paires[k] = (paires[k] || 0) + 1;
      }
    }
  }
  for (const nom of ids) {
    for (const c of table(nom).columns) {
      if (!c.fk || !set.has(c.fk.table)) continue;
      const cle = `${nom}.${c.name}`;
      if ((opt.sauf || []).includes(cle)) continue;
      if ((opt.courts || []).includes(nom) && (opt.courts || []).includes(c.fk.table)) continue;
      const parent = c.fk.table;
      const multiple = paires[[nom, parent].sort().join("|")] > 1 || nom === parent;
      const e = { from: nom, to: parent, ...(opt.reglages || {})[cle] };
      // Rôle de l'association quand deux liens relient les mêmes classes (dans le MPD, le nom de la colonne suffit)
      if (multiple && !e.label && mode !== "mpd") e.label = FK_LABEL[c.name] || c.name.replace(/_id$/, "");
      if (mode === "mpd") {
        e.tail = "zeroMany";
        e.head = c.nullable ? "zeroOne" : "one";
      } else {
        e.fromLabel = e.fromLabel ?? "*";
        e.toLabel = e.toLabel ?? (c.nullable ? "0..1" : "1");
        if ((opt.compose || []).includes(cle)) e.head = "diamondF";
      }
      out.push(e);
    }
  }
  return out;
}
