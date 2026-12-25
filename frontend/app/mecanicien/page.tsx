"use client";
// Compte mécanicien (05/12/2026) : les voitures de ses clients (en cours, terminées), une nouvelle voiture en
// quelques secondes, et l'accès à son garage (fiche de l'espace magasin : spécialités, horaires, avis).
import Link from "next/link";
import { useCallback, useEffect, useState } from "react";
import Loading from "@/components/Logo";
import LoadError from "@/components/LoadError";
import MechanicOpinions from "@/components/MechanicOpinions";
import VehiclePicker from "@/components/VehiclePicker";
import { api, ApiError, session, type User, type Vehicle } from "@/lib/api";
import { t } from "@/lib/i18n";
import { jobTitle, type Job } from "@/lib/mechanic";

function NewJob({ onCreated }: { onCreated: (j: Job) => void }) {
  const [plate, setPlate] = useState("");
  const [vehicle, setVehicle] = useState<Vehicle | null>(null);
  const [first, setFirst] = useState("");
  const [problem, setProblem] = useState("");
  const [err, setErr] = useState("");
  const [busy, setBusy] = useState(false);
  async function save(e: React.FormEvent) {
    e.preventDefault();
    setBusy(true);
    setErr("");
    try {
      const j = await api<Job>("/mechanic/jobs", { method: "POST", json: {
        plate: plate.trim() || null, variant_id: vehicle?.variantId ?? null,
        client_first_name: first.trim() || null, problem: problem.trim() || null } });
      onCreated(j);
    } catch (e2) {
      setErr(e2 instanceof ApiError && e2.message ? e2.message : t("common.error"));
    }
    setBusy(false);
  }
  return (
    <form className="card" onSubmit={save} noValidate>
      <h2 className="card-title">{t("mechanic.new")}</h2>
      <label htmlFor="job-plate">{t("mechanic.plate")}</label>
      <input id="job-plate" inputMode="numeric" placeholder="12345-115-31" value={plate} onChange={(e) => setPlate(e.target.value)} />
      <VehiclePicker remember={false} onChange={setVehicle} />
      <label htmlFor="job-first">{t("mechanic.client")} <span className="meta">({t("account.optional")})</span></label>
      <input id="job-first" maxLength={60} autoComplete="off" value={first} onChange={(e) => setFirst(e.target.value)} />
      <p className="help">{t("mechanic.client.help")}</p>
      <label htmlFor="job-problem">{t("mechanic.problem")} <span className="meta">({t("account.optional")})</span></label>
      <textarea id="job-problem" rows={2} maxLength={500} value={problem} onChange={(e) => setProblem(e.target.value)} />
      {err && <p className="err" role="alert">{err}</p>}
      <div className="actions"><button className="btn btn-primary" disabled={busy}>{t("mechanic.add")}</button></div>
    </form>
  );
}

export default function MechanicPage() {
  const [user, setUser] = useState<User | null>(null);
  const [ready, setReady] = useState(false);
  const [jobs, setJobs] = useState<Job[] | null>(null);
  const [garage, setGarage] = useState<{ id: number; name: string; status: string } | null | undefined>(undefined);
  const [adding, setAdding] = useState(false);
  const [show, setShow] = useState<"open" | "done">("open");

  const [failed, setFailed] = useState(false);
  const load = useCallback(() => {
    setFailed(false);
    api<Job[]>("/mechanic/jobs").then(setJobs).catch(() => setFailed(true));
    api<{ garage: { id: number; name: string; status: string } | null }>("/mechanic/garage")
      .then((g) => setGarage(g.garage)).catch(() => undefined);   // panne : on ne propose pas d'ajouter un garage déjà là
  }, []);
  useEffect(() => {
    const u = session.user();
    setUser(u);
    setReady(true);
    if (u && (u.role === "mechanic" || u.role === "admin")) load();
  }, [load]);

  if (!ready) return <Loading />;
  if (!user) {
    return (
      <section>
        <h1>{t("mechanic.title")}</h1>
        <p className="lead">{t("mechanic.lead")}</p>
        <div className="actions">
          <Link className="btn btn-primary" href="/connexion?inscription=1&type=mechanic&next=/mecanicien">{t("login.tab.register")}</Link>
          <Link className="btn btn-ghost" href="/connexion?next=/mecanicien">{t("nav.login")}</Link>
        </div>
      </section>
    );
  }
  if (user.role !== "mechanic" && user.role !== "admin") {
    return <section><h1>{t("mechanic.title")}</h1><p>{t("mechanic.only")}</p></section>;
  }
  const list = (jobs ?? []).filter((j) => j.status === show);
  return (
    <section>
      <h1>{t("mechanic.title")}</h1>
      <p className="lead">{t("mechanic.lead")}</p>
      {garage !== undefined && (
        <Link className="card acc-link" href="/espace-magasin">
          <span><strong>{garage ? garage.name : t("mechanic.garage.add")}</strong>
            <span className="meta">{garage ? t("mechanic.garage.help") : t("mechanic.garage.why")}</span></span>
          <span className="chev" aria-hidden />
        </Link>
      )}
      {adding ? (
        <NewJob onCreated={() => { setAdding(false); setShow("open"); load(); }} />
      ) : (
        <div className="actions"><button type="button" className="btn btn-primary btn-block" onClick={() => setAdding(true)}>{t("mechanic.new")}</button></div>
      )}
      <div className="toggle sort-toggle" role="group" aria-label={t("mechanic.title")}>
        {(["open", "done"] as const).map((k) => (
          <button key={k} type="button" aria-pressed={show === k} onClick={() => setShow(k)}>
            {t(`mechanic.status.${k}`)} ({(jobs ?? []).filter((j) => j.status === k).length})
          </button>
        ))}
      </div>
      {!jobs ? (failed ? <LoadError retry={load} /> : <Loading />) : list.length === 0 ? <p className="help">{t(`mechanic.empty.${show}`)}</p> : (
        <ul className="list">
          {list.map((j) => (
            <li key={j.id}>
              <Link href={`/mecanicien/${j.id}`} className="job-row">
                <strong>{jobTitle(j) || t("mechanic.car")}</strong>
                {j.problem && <span className="meta">{j.problem}</span>}
                <span className="meta">{t("mechanic.counts", { d: j.diagnoses, r: j.requests })}</span>
              </Link>
            </li>
          ))}
        </ul>
      )}
      <MechanicOpinions />
    </section>
  );
}
