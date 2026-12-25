"use client";
import Link from "next/link";
import { useRouter } from "next/navigation";
import { useCallback, useEffect, useState } from "react";
import VehiclePicker from "@/components/VehiclePicker";
import { paperWhen } from "@/components/Papers";
import { shopsLink, watchLine, type Watch } from "@/components/PriceWatches";
import { recallsSeen } from "@/components/Recalls";
import VoiceInput from "@/components/VoiceInput";
import SoundInput, { type Heard } from "@/components/SoundInput";
import { laterOnHome, setLaterOnHome, useMyPosition } from "@/lib/position";
import WarningLights, { type Light, type LightState, type LitLight } from "@/components/WarningLights";
import { api, ApiError, lastDiagnosis, session, store, type LastDiagnosis, type UserCar, type Vehicle } from "@/lib/api";
import { iso, t, locale } from "@/lib/i18n";
import Loading, { LogoMark } from "@/components/Logo";
import InstallApp from "@/components/InstallApp";
import { jobStore, type ActiveJob } from "@/lib/mechanic";

type Due = NonNullable<UserCar["maintenance_items"]>[number];
function upkeepWhen(x: Due): string {
  if (x.status === "due") {
    if (x.km_left != null && x.km_left <= 0) return t("upkeep.overKm", { km: Math.abs(x.km_left).toLocaleString(locale()) });
    return t("upkeep.due");
  }
  if (x.km_left != null && x.km_left <= 1500) return t("upkeep.inKm", { km: x.km_left.toLocaleString(locale()) });
  if (x.days_left != null) return t("upkeep.inDays", { n: x.days_left });
  return t("upkeep.soon");
}

function lastSummary(l: LastDiagnosis): string {
  const r = l.result as { vehicle?: string; causes?: { name: string }[] };
  const cause = r.causes?.[0]?.name;
  return [cause ?? t("offline.last.unknown"), r.vehicle].filter(Boolean).map(iso).join(" · ");
}

export default function Home() {
  const router = useRouter();
  const [vehicle, setVehicle] = useState<Vehicle | null>(null);
  // Client connecté avec des voitures : il choisit l'une d'elles (le diagnostic est rangé dans son historique)
  const [cars, setCars] = useState<UserCar[]>([]);
  const [car, setCar] = useState<number | "other">("other");
  // Mécanicien : diagnostic pour la voiture d'un client (« Diagnostiquer » sur sa fiche, adresse /?job=…)
  const [job, setJob] = useState<ActiveJob | null>(null);
  useEffect(() => {
    const id = Number(new URLSearchParams(window.location.search).get("job"));
    const saved = jobStore.get();
    if (id && saved?.id === id) setJob(saved);
    else jobStore.clear();     // accueil ouvert normalement : plus de voiture de client en cours
    if (!session.loggedIn() || (id && saved?.id === id)) return;
    api<UserCar[]>("/me/vehicles")
      .then((cs) => { setCars(cs); if (cs.length) setCar(cs[0].id); })
      .catch(() => undefined);
  }, []);
  // Dernier diagnostic gardé sur l'appareil (relisible sans réseau)
  const [last, setLast] = useState<LastDiagnosis | null>(null);
  // Rappel d'entretien masqué pour aujourd'hui
  const [upkeepHidden, setUpkeepHidden] = useState(true);
  useEffect(() => {
    setLast(lastDiagnosis.get());
    setUpkeepHidden(store.read("dalil.upkeep.hidden") === new Date().toDateString());
  }, []);
  function hideUpkeep() {
    store.write("dalil.upkeep.hidden", new Date().toDateString());
    setUpkeepHidden(true);
  }
  const upkeep = cars.filter((c) => c.maintenance_items?.length);
  // Rappels possibles pas encore regardés (le panneau « Rappels » de la voiture les marque comme vus)
  const [seenRecalls, setSeenRecalls] = useState<Record<string, number>>({});
  useEffect(() => { setSeenRecalls(recallsSeen.get()); }, []);
  const recallCars = cars.filter((c) => (c.recalls_count ?? 0) > (seenRecalls[c.id] ?? 0));
  // Pièces suivies dont le prix a baissé, ou qu'un magasin propose enfin
  const [watchAlerts, setWatchAlerts] = useState<Watch[]>([]);
  useEffect(() => {
    if (!session.loggedIn()) return;
    api<Watch[]>("/me/price-watches").then((ws) => setWatchAlerts(ws.filter((w) => w.alert))).catch(() => undefined);
  }, []);
  // Papiers qui finissent bientôt : « bientôt » se masque pour la journée, urgent (7 jours) ou expiré reste affiché
  const [papersHidden, setPapersHidden] = useState(true);
  useEffect(() => { setPapersHidden(store.read("dalil.papers.hidden") === new Date().toDateString()); }, []);
  const paperAlerts = cars.flatMap((c) => (c.papers_alerts ?? []).map((p) => ({ car: c, p })))
    .filter(({ p }) => !papersHidden || p.status !== "soon")
    .sort((a, b) => a.p.days_left - b.p.days_left);
  const papersUrgent = paperAlerts.some(({ p }) => p.status !== "soon");
  function hidePapers() {
    store.write("dalil.papers.hidden", new Date().toDateString());
    setPapersHidden(true);
  }
  const [text, setText] = useState("");
  const [lights, setLights] = useState<LitLight[]>([]);
  const [heard, setHeard] = useState<Heard[]>([]);   // bruit enregistré, reconnu par le serveur
  // Première visite : DALIL explique pourquoi il demande la position, puis le téléphone la demande (une seule fois)
  const geo = useMyPosition(false);
  const [geoLater, setGeoLater] = useState(true);
  useEffect(() => setGeoLater(laterOnHome()), []);

  // Toucher un voyant l'ajoute (ou le retire) : il part au diagnostic comme une information à part
  function toggleLight(l: Light) {
    setLights((cur) => (cur.some((x) => x.id === l.id) ? cur.filter((x) => x.id !== l.id) : [...cur, { id: l.id, state: "fixe" }]));
  }
  const setLightState = (id: string, state: LightState) => setLights((cur) => cur.map((x) => (x.id === id ? { ...x, state } : x)));
  const [dtc, setDtc] = useState("");
  const [dtcOpen, setDtcOpen] = useState(false);   // code OBD : rare, replié derrière un lien
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState("");
  const [slow, setSlow] = useState(false);
  const [warming, setWarming] = useState(false);
  const onVoice = useCallback((s: string) => setText(s), []);

  // Juste après le démarrage, l'API charge ses modèles (~30 s) : on le dit plutôt que de laisser croire à une panne.
  useEffect(() => {
    let stop = false;
    let timer: ReturnType<typeof setTimeout>;
    const check = () =>
      api<{ ready?: boolean }>("/health")
        .then((h) => {
          if (stop) return;
          setWarming(h.ready === false);
          if (h.ready === false) timer = setTimeout(check, 3000);
        })
        .catch(() => undefined);
    check();
    return () => { stop = true; clearTimeout(timer); };
  }, []);

  // Un diagnostic prend 3 à 8 s sur le portable : au-delà de 3 s, on dit à l'utilisateur que ça avance.
  useEffect(() => {
    if (!busy) return setSlow(false);
    const timer = setTimeout(() => setSlow(true), 3000);
    return () => clearTimeout(timer);
  }, [busy]);

  async function submit(e: React.FormEvent) {
    e.preventDefault();
    const codes = dtc.split(/[\s,;]+/).map((c) => c.trim()).filter(Boolean);
    if (!text.trim() && !codes.length && !lights.length && !heard.length) return setError(t("home.error.empty"));
    setBusy(true);
    setError("");
    try {
      const r = await api<{ session_id: number }>("/diagnosis", {
        method: "POST",
        json: job
          ? { text, dtc_codes: codes, warning_lights: lights, engine_sound: heard, mechanic_job_id: job.id,
              variant_id: job.variantId ? null : vehicle?.variantId ?? null, defer_llm: true }
          : car !== "other"
          ? { text, dtc_codes: codes, warning_lights: lights, engine_sound: heard, user_vehicle_id: car, defer_llm: true }
          : { text, dtc_codes: codes, warning_lights: lights, engine_sound: heard, variant_id: vehicle?.variantId ?? null, defer_llm: true },
      });
      router.push(`/diagnostic/${r.session_id}`);
    } catch (err) {
      setError(err instanceof ApiError && err.message ? err.message : t("common.error"));
      setBusy(false);
    }
  }

  return (
    <form className="hero" onSubmit={submit} noValidate>
      <h1>{t("home.title")}</h1>
      <p className="lead">{t("home.lead")}</p>
      {job && (
        <p className="notice" role="status">{t("mechanic.forJob", { car: job.title })}{" "}
          <Link href={`/mecanicien/${job.id}`}>{t("mechanic.back.car")}</Link></p>
      )}
      {/* Accès d'urgence : un vrai bouton rouge, pleine largeur (choix de l'utilisateur, 04/12/2026) */}
      <Link className="roadside-entry" href="/panne" aria-label={`${t("roadside.entry")} : ${t("roadside.entry.help")}`}>
        <svg className="roadside-entry-icon" viewBox="0 0 24 24" width="22" height="22" fill="none" stroke="currentColor"
          strokeWidth="2" strokeLinejoin="round" aria-hidden>
          <path d="M12 3.5 21.5 20h-19z" />
          <path d="M12 10v4.5M12 17.2v.3" strokeLinecap="round" />
        </svg>
        <span className="roadside-entry-title">{t("roadside.entry")}</span>
        <span className="chev" aria-hidden />
      </Link>
      {warming && <p className="notice notice-loading" role="status"><LogoMark spinning />{t("home.warming")}</p>}

      {/* Ce qui attend le client pour ses voitures, en une seule carte compacte : la description de la panne,
          tâche principale de l'accueil, reste près du haut de l'écran même avec plusieurs rappels */}
      {(paperAlerts.length > 0 || recallCars.length > 0 || watchAlerts.length > 0 || (!upkeepHidden && upkeep.length > 0)) && (
        <section className="card alerts" aria-labelledby="alerts-title">
          <h2 id="alerts-title" className="card-title">{t("alerts.title")}</h2>

          {/* Contrôle technique et assurance : rappel dès 30 jours avant la fin ; urgent ou expiré : impossible à masquer */}
          {paperAlerts.length > 0 && (
            <div className={`alert-group papers-banner${papersUrgent ? " is-urgent" : ""}`}>
              <div className="upkeep-head">
                <h3 className="alert-title">{t("papers.banner")}</h3>
                {!papersUrgent && <button type="button" className="btn btn-ghost" onClick={hidePapers}>{t("upkeep.hide")}</button>}
              </div>
              <ul className="upkeep-list">
                {paperAlerts.map(({ car: c, p }) => (
                  <li key={p.id}>
                    <Link href={`/compte?papiers=${c.id}#voiture-${c.id}`}>
                      <strong>{t(`papers.${p.kind}`)} · {c.nickname || c.display}</strong>
                      <span className={`meta${p.status !== "soon" ? " paper-urgent" : ""}`}>{paperWhen(p)}</span>
                    </Link>
                  </li>
                ))}
              </ul>
            </div>
          )}

          {recallCars.length > 0 && (
            <div className="alert-group recall-banner">
              <h3 className="alert-title">{t("recalls.banner")}</h3>
              <ul className="upkeep-list">
                {recallCars.map((c) => (
                  <li key={c.id}>
                    <Link href={`/compte?rappels=${c.id}#voiture-${c.id}`}>
                      <strong>{c.nickname || c.display}</strong>
                      <span className="meta">{t("recalls.bannerLine", { n: c.recalls_count ?? 0 })}</span>
                    </Link>
                  </li>
                ))}
              </ul>
            </div>
          )}

          {watchAlerts.length > 0 && (
            <div className="alert-group price-banner">
              <h3 className="alert-title">{t("watch.banner")}</h3>
              <ul className="upkeep-list">
                {watchAlerts.map((w) => (
                  <li key={w.id}>
                    <Link href={shopsLink(w)}>
                      <strong>{w.part}</strong>
                      <span className="meta">{watchLine(w)}</span>
                    </Link>
                  </li>
                ))}
              </ul>
            </div>
          )}

          {/* Entretien : seulement ce qui est dépassé ou proche, masquable pour la journée */}
          {!upkeepHidden && upkeep.length > 0 && (
            <div className="alert-group upkeep-banner">
              <div className="upkeep-head">
                <h3 className="alert-title">{t("upkeep.title")}</h3>
                <button type="button" className="btn btn-ghost" onClick={hideUpkeep}>{t("upkeep.hide")}</button>
              </div>
              <ul className="upkeep-list">
                {upkeep.map((c) => (
                  <li key={c.id}>
                    <Link href={`/compte?entretien=${c.id}#voiture-${c.id}`}>
                      <strong>{c.nickname || c.display}</strong>
                      <span className="meta">
                        {c.maintenance_items!.slice(0, 3).map((x) => `${x.name.toLowerCase()} (${upkeepWhen(x)})`).join(", ")}
                        {c.maintenance_items!.length > 3 ? ` +${c.maintenance_items!.length - 3}` : ""}
                      </span>
                    </Link>
                  </li>
                ))}
              </ul>
              <p className="help">{t("upkeep.note")}</p>
            </div>
          )}
        </section>
      )}

      {last && (
        <Link className="card last-diagnosis" href={`/diagnostic/${last.id}`}>
          <span className="card-title">{t("offline.last")}</span>
          <span>{lastSummary(last)}</span>
          <span className="meta">{t("offline.last.help", { date: new Date(last.savedAt).toLocaleDateString(locale()) })}</span>
        </Link>
      )}

      {/* 1. Le problème : la tâche principale vient en premier */}
      <div className="card">
        <label htmlFor="symptom" className="card-title">{t("home.label")}</label>
        <textarea
          id="symptom"
          name="symptom"
          placeholder={t("home.placeholder")}
          value={text}
          maxLength={2000}
          onChange={(e) => setText(e.target.value)}
        />
        {!text.trim() && (
          <div className="examples">
            <span className="help">{t("home.examples")}</span>
            <div className="chips">
              {[1, 2, 3].map((n) => (
                <button key={n} type="button" className="chip" onClick={() => setText(t(`home.example.${n}`))}>
                  {t(`home.example.${n}`)}
                </button>
              ))}
            </div>
          </div>
        )}
        {/* Deux autres façons de dire le problème : le dicter, ou faire écouter le bruit au téléphone */}
        <div className="input-modes">
          <section className="input-mode" aria-labelledby="mode-voice">
            <h3 id="mode-voice" className="input-mode-title">{t("home.mode.voice")}</h3>
            <VoiceInput onText={onVoice} />
          </section>
          <section className="input-mode" aria-labelledby="mode-noise">
            <h3 id="mode-noise" className="input-mode-title">{t("home.mode.noise")}</h3>
            <SoundInput carId={car !== "other" ? car : null} onChange={setHeard} />
          </section>
        </div>
      </div>

      {/* Position : après la description du problème, qui reste sur le premier écran */}
      {geo.state === "ask" && !geoLater && (
        <div className="card geo-ask">
          <h2 className="card-title">{t("geo.ask.title")}</h2>
          <p className="help">{t("geo.ask.home")}</p>
          <div className="actions">
            <button type="button" className="btn btn-primary" onClick={geo.locate}>{t("geo.allow")}</button>
            <button type="button" className="btn btn-ghost" onClick={() => { setLaterOnHome(); setGeoLater(true); }}>{t("geo.later")}</button>
          </div>
          <p className="help geo-private">{t("geo.private")}</p>
        </div>
      )}
      {geo.state === "ok" && geo.pos && !geoLater && <p className="geo-line" role="status"><span className="geo-dot" aria-hidden />{t("geo.thanks")}</p>}

      {/* Un voyant allumé : le toucher suffit, pour qui ne sait pas le décrire */}
      <div className="card">
        <h2 className="card-title">{t("lights.title")}</h2>
        <p className="help" style={{ marginTop: 0 }}>{t("lights.help")}</p>
        <WarningLights selected={lights} onToggle={toggleLight} onState={setLightState} />
      </div>

      {/* 2. Le véhicule : une voiture du compte en un toucher, sinon le sélecteur */}
      <div className="card">
        {cars.length > 0 && (
          <fieldset style={{ border: 0, padding: 0, margin: 0 }}>
            <legend className="card-title">{t("home.car")}</legend>
            <div className="chips">
              {cars.map((c) => (
                <button key={c.id} type="button" className="chip" aria-pressed={car === c.id} onClick={() => setCar(c.id)}>
                  {c.nickname || c.display}
                </button>
              ))}
              <button type="button" className="chip" aria-pressed={car === "other"} onClick={() => setCar("other")}>
                {t("home.car.other")}
              </button>
            </div>
          </fieldset>
        )}
        {car === "other" && !job?.variantId && <div style={cars.length ? { marginTop: "1rem" } : undefined}><VehiclePicker onChange={setVehicle} /></div>}
      </div>

      {/* 3. Le code défaut, pour qui en a un : replié, peu de conducteurs en ont un */}
      {dtcOpen || dtc ? (
        <div className="card">
          <label htmlFor="dtc" className="card-title">{t("home.dtc")}</label>
          <input
            id="dtc"
            name="dtc"
            placeholder={t("home.dtc.placeholder")}
            autoCapitalize="characters"
            value={dtc}
            onChange={(e) => setDtc(e.target.value.toUpperCase())}
            style={{ maxWidth: "14rem" }}
            autoFocus={dtcOpen && !dtc}
          />
          <p className="help">{t("home.dtc.help")}</p>
        </div>
      ) : (
        <p className="dtc-open"><button type="button" className="link-btn" onClick={() => setDtcOpen(true)}>{t("home.dtc.open")}</button></p>
      )}

      {error && <p className="err" role="alert">{error}</p>}
      <div className="submit-zone">
        <button className={`btn btn-primary btn-block${busy ? " is-busy" : ""}`} disabled={busy}>
          {busy ? t("home.submitting") : t("home.submit")}
        </button>
        {/* Diagnostic en cours (3 à 8 s) : l'écrou du logo tourne ; au-delà de 3 s, on dit que ça avance */}
        {busy && <Loading label={slow ? t("home.slow") : t("home.submitting")} />}
      </div>

      <div className="aside-link">
        <p>{t("home.mechanic")}</p>
        <Link href="/pieces">{t("home.mechanic.link")}</Link>
      </div>
      <div className="aside-link">
        <p>{t("home.used")}</p>
        <Link href="/occasion">{t("home.used.link")}</Link>
      </div>
      <InstallApp />
    </form>
  );
}
