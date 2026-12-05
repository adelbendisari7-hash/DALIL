"use client";
// Compte mécanicien (05/12/2026) : voiture d'un client en cours de travail. Partie de sa fiche, elle accompagne le
// diagnostic et la demande de pièce (le temps de l'onglet), pour les ranger dans son historique.
export type Job = {
  id: number; plate: string | null; variant_id: number | null; label: string | null; vehicle: string | null;
  client_first_name: string | null; problem: string | null; mileage_km: number | null; status: "open" | "done";
  created_at: string; updated_at: string; done_at: string | null; diagnoses: number; requests: number;
  last_diagnosis_id: number | null;
};
export type JobDetail = Job & { history: {
  diagnoses: { id: number; date: string; text: string; cause: string | null; part: string | null }[];
  requests: { id: number; date: string; part: string | null; category_id: number; status: string;
    answers: { shop_id: number; shop: string | null; available: boolean | null; price: number | null }[] }[];
} };

const KEY = "dalil.job";
export type ActiveJob = { id: number; title: string; variantId: number | null };

export const jobStore = {
  get: (): ActiveJob | null => {
    try { const v = sessionStorage.getItem(KEY); return v ? (JSON.parse(v) as ActiveJob) : null; } catch { return null; }
  },
  set: (j: ActiveJob) => { try { sessionStorage.setItem(KEY, JSON.stringify(j)); } catch { /* indisponible */ } },
  clear: () => { try { sessionStorage.removeItem(KEY); } catch { /* indisponible */ } },
};

/** « Ali · Renault Clio 4 1.5 dCi · 12345-115-31 » */
export const jobTitle = (j: Pick<Job, "client_first_name" | "vehicle" | "plate">) =>
  [j.client_first_name, j.vehicle, j.plate].filter(Boolean).join(" · ");
