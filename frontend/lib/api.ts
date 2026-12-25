import { getLang } from "@/lib/i18n";
import type { Place } from "@/lib/territoire";
// Par défaut, même adresse que le site (relais vers l'API dans next.config) ; NEXT_PUBLIC_API_URL pour une API ailleurs.
export const API = process.env.NEXT_PUBLIC_API_URL || "/api/v1";

export type User = {
  id: number; phone: string; role: string; name: string | null; consent: boolean;
  // Compte client : prénom, nom obligatoires (`complete`) ; le reste facultatif
  first_name?: string | null; last_name?: string | null; email?: string | null; commune_id?: number | null;
  birth_date?: string | null; lang?: string; complete?: boolean; has_password?: boolean;
  totp?: boolean; phone_verified?: boolean; backup_codes_left?: number;   // double authentification active ; numéro prouvé par un code SMS
  place?: Place | null;   // commune et wilaya (tout le territoire, 05/12/2026) : la carte s'ouvre dessus
};

/** Voiture du compte client (GET /me/vehicles). */
export type UserCar = {
  id: number; plate: string; variant_id: number | null; year: number | null; label: string | null; nickname: string | null;
  mileage_km: number | null; vin: string | null; display: string; maintenance_due?: number;
  // Entretiens dépassés (« due ») ou proches (« soon ») : rappel sur l'accueil
  maintenance_items?: { item: string; name: string; status: "due" | "soon"; km_left: number | null; days_left: number | null }[];
  maintenance_check?: number;   // entretiens jamais notés dont l'intervalle est dépassé
  // Contrôle technique et assurance en cours ; ceux qui finissent dans 30 jours au plus, ou expirés
  papers?: { controle: Paper | null; assurance: Paper | null };
  papers_alerts?: Paper[];
  recalls_count?: number;   // rappels publiés en France pour ce modèle (RappelConso)
  // Consommation au dernier plein (L/100 km), hausse anormale, nombre de pleins notés
  fuel?: { last: number | null; rise: { last: number; usual: number; pct: number } | null; count: number };
};

/** Papier d'une voiture (contrôle technique, assurance) : valable jusqu'au, état et jours restants. */
export type Paper = {
  id: number; kind: "controle" | "assurance"; done_on: string | null; valid_until: string; provider: string | null;
  price: number | null; note: string | null; status: "ok" | "soon" | "urgent" | "expired"; days_left: number;
};

function read(key: string): string | null {
  try {
    return localStorage.getItem(key);
  } catch {
    return null;
  }
}
function write(key: string, value: string | null) {
  try {
    if (value === null) localStorage.removeItem(key);
    else localStorage.setItem(key, value);
  } catch {
    /* stockage indisponible (navigation privée) : l'application fonctionne sans */
  }
}

/** Connexion (sécurité, 04/12/2026) : le jeton vit dans un cookie HttpOnly posé par l'API, qu'aucun script ne peut
 * lire (un script injecté ne volerait rien). Le navigateur ne garde que la fiche du compte, pour l'affichage.
 * Exception : une API à une autre adresse que le site (NEXT_PUBLIC_API_URL) ne reçoit pas le cookie ; le jeton est
 * alors gardé comme avant. Un ancien jeton trouvé dans le navigateur (appareil connecté avant) sert une fois, puis
 * il est échangé contre le cookie et effacé. */
const CROSS_ORIGIN_API = !API.startsWith("/");
export const session = {
  /** Ancien jeton gardé dans le navigateur (API à une autre adresse, ou appareil connecté avant le cookie). */
  token: () => read("dalil.token"),
  loggedIn: () => read("dalil.user") !== null,
  user: (): User | null => {
    const u = read("dalil.user");
    return u ? (JSON.parse(u) as User) : null;
  },
  save: (token: string, user: User) => {
    write("dalil.token", CROSS_ORIGIN_API ? token : null);
    write("dalil.user", JSON.stringify(user));
    window.dispatchEvent(new Event("dalil-auth"));
  },
  clear: () => {
    write("dalil.token", null);
    write("dalil.user", null);
    window.dispatchEvent(new Event("dalil-auth"));
  },
};

export const store = { read, write };

/** Adresse de retour après la connexion (`?next=`) : seulement une page de DALIL. « //site.com », « https://... »
 * ou « javascript:... » renverraient ailleurs (redirection ouverte, hameçonnage) : on retombe sur l'accueil. */
export function safeNext(raw: string | null | undefined, fallback = "/"): string {
  if (!raw || !raw.startsWith("/") || raw.startsWith("//") || raw.startsWith("/\\") || /[\u0000-\u001f]/.test(raw)) {
    return fallback;
  }
  return raw;
}

/** Tout ce qui parle de la personne et reste dans le navigateur : dernier diagnostic, vérification d'une voiture
 * d'occasion, voiture, demandes, fiche client ouverte. Un téléphone prêté ou revendu ne montre plus rien. */
const PERSONAL = ["dalil.diag-tokens", "dalil.last", "dalil.occasion", "dalil.requests", "dalil.vehicle", "dalil.job"];
export function forgetDevice() {
  for (const k of PERSONAL) write(k, null);
}

/** Numéro de l'appareil, tiré au hasard : l'API distingue les clients d'une même adresse (réseau mobile). Il ne dit rien
 * de la personne et n'est gardé par l'API que sous forme d'empreinte. */
function deviceId(): string {
  let id = read("dalil.device");
  if (!id) {
    id = Array.from(crypto.getRandomValues(new Uint8Array(16)), (b) => b.toString(16).padStart(2, "0")).join("");
    write("dalil.device", id);
    if (read("dalil.device") !== id) return "";   // stockage refusé : l'adresse seule compte
  }
  return id;
}

/** Déconnexion : le jeton est annulé côté serveur (une copie volée ne sert plus), puis tout ce qui est propre au
 * compte quitte l'appareil (session, jetons des diagnostics, listes gardées hors ligne). */
export async function logout(): Promise<void> {
  if (session.loggedIn() || session.token()) await api("/auth/logout", { method: "POST" }).catch(() => undefined);
  session.clear();
  forgetDevice();
  try {
    for (const k of await caches.keys()) if (k.startsWith("dalil-data")) await caches.delete(k);
  } catch { /* pas de cache (navigateur ancien) */ }
}

export class ApiError extends Error {
  /** `code` : erreur métier nommée par l'API (exemple : « plate_taken », matricule déjà enregistré). */
  constructor(public status: number, message: string, public code?: string, public data?: Record<string, unknown>) {
    super(message);
  }
}

/** Requêtes au serveur en cours (hors relèves de fond) : le logo de la barre du haut tourne tant qu'il en reste. */
let inflight = 0;
function busy(delta: number) {
  inflight = Math.max(0, inflight + delta);
  if (typeof window !== "undefined") window.dispatchEvent(new CustomEvent("dalil-busy", { detail: inflight }));
}
export const busyCount = () => inflight;

export async function api<T = unknown>(path: string, init: RequestInit & { json?: unknown; background?: boolean } = {}): Promise<T> {
  if (init.background) return request<T>(path, init);
  busy(1);
  try {
    return await request<T>(path, init);
  } finally {
    busy(-1);
  }
}

/** Jeton d'accès de chaque diagnostic (remis par POST /diagnosis) : sans lui, l'API ne montre ni ne modifie le
 * diagnostic à quelqu'un d'autre que le compte qui l'a fait (les numéros se suivent). Gardé sur ce téléphone. */
const DIAG_TOKENS = "dalil.diag-tokens";
function diagTokens(): Record<string, string> {
  try { return JSON.parse(read(DIAG_TOKENS) || "{}") as Record<string, string>; } catch { return {}; }
}
function withDiagToken(path: string): string {
  const m = /^\/diagnosis\/(\d+)(\/|$|\?)/.exec(path);
  const tok = m ? diagTokens()[m[1]] : undefined;
  return tok ? `${path}${path.includes("?") ? "&" : "?"}token=${encodeURIComponent(tok)}` : path;
}
export const diagToken = (id: number): string | null => diagTokens()[String(id)] ?? null;

/** Lien à envoyer à son mécanicien : l'accès voyage après le « # », que le navigateur n'envoie à aucun serveur. */
export function diagnosisLink(id: number): string {
  const tok = diagToken(id);
  return `${window.location.origin}/diagnostic/${id}${tok ? `#acces=${encodeURIComponent(tok)}&v=1` : ""}`;
}
/** Diagnostic ouvert par ce lien : l'accès est gardé sur ce téléphone, puis retiré de l'adresse. */
export function takeDiagnosisLink(id: number): void {
  const tok = new URLSearchParams(window.location.hash.slice(1)).get("acces");
  if (!tok) return;
  if (/^[\w-]{10,64}$/.test(tok)) keepDiagToken({ session_id: id, access_token: tok });
  window.history.replaceState(window.history.state, "", window.location.pathname + window.location.search);
}
function keepDiagToken(data: unknown) {
  const d = data as { session_id?: number; access_token?: string };
  if (!d?.session_id || !d.access_token) return;
  const all = diagTokens();
  all[String(d.session_id)] = d.access_token;
  const keys = Object.keys(all);
  for (const k of keys.slice(0, Math.max(0, keys.length - 50))) delete all[k];   // les 50 derniers diagnostics
  write(DIAG_TOKENS, JSON.stringify(all));
}

/** Ancien jeton du navigateur échangé contre le cookie HttpOnly, puis effacé (une seule fois). */
let exchanging = false;
async function toCookie(token: string) {
  if (exchanging) return;
  exchanging = true;
  try {
    const res = await fetch(`${API}/auth/session`, { method: "POST",
      headers: { Authorization: `Bearer ${token}`, "X-DALIL-CSRF": "1" } });
    if (res.ok && read("dalil.token") === token) write("dalil.token", null);
  } catch { /* hors ligne : réessayé à la prochaine requête */ }
  exchanging = false;
}

async function request<T>(path: string, init: RequestInit & { json?: unknown; background?: boolean }): Promise<T> {
  path = withDiagToken(path);
  const headers = new Headers(init.headers);
  const token = session.token();
  if (token) headers.set("Authorization", `Bearer ${token}`);
  // Requête du site : l'API n'accepte le cookie de session pour une modification qu'avec cet en-tête, qu'un autre site
  // ne peut pas ajouter (protection CSRF)
  headers.set("X-DALIL-CSRF", "1");
  const device = deviceId();
  if (device) headers.set("X-Dalil-Device", device);
  // Interface en arabe : le serveur traduit ses propres textes (pannes, pièces, conseils) dans ses réponses
  if (getLang() === "ar") headers.set("X-Lang", "ar");
  let body = init.body;
  if (init.json !== undefined) {
    headers.set("Content-Type", "application/json");
    body = JSON.stringify(init.json);
  }
  let res: Response;
  try {
    const { json: _json, background: _bg, ...rest } = init;
    res = await fetch(`${API}${path}`, { ...rest, headers, body });
  } catch {
    throw new ApiError(0, "");
  }
  if (res.status === 204) return undefined as T;
  const data = await res.json().catch(() => {
    if (res.ok) throw new ApiError(0, "");   // « OK » sans JSON (portail Wi-Fi, page de secours) : comme sans réseau
    return {};
  });
  // Jeton refusé (session terminée : mot de passe changé, déconnexion de tous les appareils, compte supprimé) :
  // l'appareil n'est plus connecté.
  if (res.status === 401 && (token || session.loggedIn()) && !/^\/auth\/(login|register|otp)/.test(path)) session.clear();
  if (!res.ok) {
    const d = (data as { detail?: unknown }).detail;
    // Erreurs de validation (FastAPI/pydantic) : on garde le message en français, sans le préfixe technique « Value error, ».
    if (d && typeof d === "object" && !Array.isArray(d)) {
      const o = d as { code?: string; message?: string };
      throw new ApiError(res.status, o.message ?? "", o.code, d as Record<string, unknown>);
    }
    const msg = typeof d === "string" ? d : Array.isArray(d)
      ? d.map((x: { msg?: string }) => (x.msg ?? "").replace(/^Value error,\s*/i, "")).join(" ; ") : "";
    throw new ApiError(res.status, msg);
  }
  if (path.startsWith("/diagnosis")) keepDiagToken(data);
  if (token && !CROSS_ORIGIN_API && !path.startsWith("/auth/session")) void toCookie(token);
  return data as T;
}

export type Vehicle = { variantId: number; label: string; brand: string; model: string; year?: number | null };

export const vehicleStore = {
  get: (): Vehicle | null => {
    const v = read("dalil.vehicle");
    return v ? (JSON.parse(v) as Vehicle) : null;
  },
  set: (v: Vehicle | null) => write("dalil.vehicle", v ? JSON.stringify(v) : null),
};

/** Demandes envoyées aux magasins depuis cet appareil (suivi sans compte : identifiant + jeton secret). */
export type RequestRef = { id: number; token: string };
export const requestStore = {
  list: (): RequestRef[] => {
    try { return JSON.parse(read("dalil.requests") || "[]") as RequestRef[]; } catch { return []; }
  },
  add: (r: RequestRef) => {
    const all = [r, ...requestStore.list().filter((x) => x.id !== r.id)].slice(0, 30);
    write("dalil.requests", JSON.stringify(all));
  },
};

/** Dernier diagnostic et ses magasins, gardés sur l'appareil pour les relire sans réseau (au garage, quand la 3G
 * coupe). Marche aussi en http (le service worker, lui, demande le https ou localhost). Rien n'est envoyé ailleurs. */
export type LastDiagnosis = {
  id: number; savedAt: string; result: unknown;
  shops?: { categoryId: number; partName: string; savedAt: string; list: unknown[] };
};
export const lastDiagnosis = {
  get: (): LastDiagnosis | null => {
    try { return JSON.parse(read("dalil.last") || "null") as LastDiagnosis | null; } catch { return null; }
  },
  saveResult: (id: number, full: unknown) => {
    const { access_token: _token, ...result } = full as Record<string, unknown>;   // gardé à part, voir diagTokens
    const cur = lastDiagnosis.get();
    const keep = cur && cur.id === id ? cur.shops : undefined;   // les magasins du même diagnostic restent
    write("dalil.last", JSON.stringify({ id, savedAt: new Date().toISOString(), result, shops: keep }));
  },
  saveShops: (sessionId: number, categoryId: number, partName: string, list: unknown[]) => {
    const cur = lastDiagnosis.get();
    if (!cur || cur.id !== sessionId) return;
    write("dalil.last", JSON.stringify({ ...cur, shops: { categoryId, partName, savedAt: new Date().toISOString(), list } }));
  },
  clear: () => write("dalil.last", null),
};
