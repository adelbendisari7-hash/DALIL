"use client";
import Link from "next/link";
import { useRouter, useSearchParams } from "next/navigation";
import { Suspense, useCallback, useEffect, useState } from "react";
import Expenses from "@/components/Expenses";
import Fuel, { lPer100 } from "@/components/Fuel";
import EngineSound from "@/components/EngineSound";
import Maintenance from "@/components/Maintenance";
import Papers from "@/components/Papers";
import PriceWatches from "@/components/PriceWatches";
import PushToggle from "@/components/PushToggle";
import InstallApp from "@/components/InstallApp";
import Security from "@/components/Security";
import Recalls from "@/components/Recalls";
import { TakeOver, TransferPanel } from "@/components/Transfer";
import VehiclePicker from "@/components/VehiclePicker";
import { api, ApiError, logout, safeNext, session, type User, type UserCar, type Vehicle } from "@/lib/api";
import { iso, chooseLang, getLang, isLang, locale, t } from "@/lib/i18n";
import Loading from "@/components/Logo";
import LoadError from "@/components/LoadError";
import WilayaCommune from "@/components/WilayaCommune";
import { placeName } from "@/lib/territoire";

type HistoryItem = {
  session_id: number; created_at: string; text: string; user_vehicle_id: number | null; status: string | null;
  top: { name: string; part: string } | null;
  opinion?: { status: "open" | "answered"; new: boolean } | null;   // avis d'un mécanicien demandé
};
type Saved = { token: string; user: User };

const errText = (e: unknown) => (e instanceof ApiError && e.message ? e.message : t("common.error"));

/** Prénom, nom, wilaya et commune obligatoires ; e-mail, date de naissance et langue facultatifs. */
function ProfileForm({ user, onSaved }: { user: User; onSaved: (u: User) => void }) {
  const [f, setF] = useState({
    first_name: user.first_name ?? "", last_name: user.last_name ?? "", email: user.email ?? "",
    commune_id: user.commune_id ? String(user.commune_id) : "", birth_date: user.birth_date ?? "", lang: getLang(),
  });
  const [msg, setMsg] = useState<{ ok: boolean; text: string } | null>(null);
  const [busy, setBusy] = useState(false);
  const set = (k: keyof typeof f) => (e: React.ChangeEvent<HTMLInputElement | HTMLSelectElement>) => setF({ ...f, [k]: e.target.value });

  async function save(e: React.FormEvent) {
    e.preventDefault();
    setBusy(true);
    setMsg(null);
    if (!f.commune_id) { setBusy(false); return setMsg({ ok: false, text: t("geo.commune.required") }); }
    const clear = (["email", "birth_date"] as const).filter((k) => !f[k]);
    try {
      const r = await api<Saved>("/auth/me", {
        method: "PATCH",
        json: {
          first_name: f.first_name, last_name: f.last_name, lang: f.lang, clear,
          email: f.email || null, commune_id: f.commune_id ? Number(f.commune_id) : null, birth_date: f.birth_date || null,
        },
      });
      session.save(r.token, r.user);
      setMsg({ ok: true, text: t("account.saved") });
      onSaved(r.user);
      if (isLang(f.lang) && f.lang !== getLang()) chooseLang(f.lang);   // la langue de l'application change tout de suite
    } catch (err) {
      setMsg({ ok: false, text: errText(err) });
    }
    setBusy(false);
  }

  const opt = <span className="meta"> ({t("account.optional")})</span>;
  return (
    <form onSubmit={save} noValidate>
      <div className="row">
        <div>
          <label htmlFor="first_name">{t("account.firstName")}</label>
          <input id="first_name" autoComplete="given-name" required maxLength={60} value={f.first_name} onChange={set("first_name")} />
        </div>
        <div>
          <label htmlFor="last_name">{t("account.lastName")}</label>
          <input id="last_name" autoComplete="family-name" required maxLength={60} value={f.last_name} onChange={set("last_name")} />
        </div>
      </div>
      <label htmlFor="email">{t("account.email")}{opt}</label>
      <input id="email" type="email" inputMode="email" autoComplete="email" maxLength={160} value={f.email} onChange={set("email")} />
      <WilayaCommune wilaya={user.place?.wilaya_code} communeId={f.commune_id ? Number(f.commune_id) : null}
        onChange={(id) => setF({ ...f, commune_id: id ? String(id) : "" })} />
      <p className="help">{t("account.commune.help")}</p>
      <div className="row">
        <div>
          <label htmlFor="birth_date">{t("account.birthDate")}{opt}</label>
          <input id="birth_date" type="date" autoComplete="bday" value={f.birth_date} onChange={set("birth_date")} />
        </div>
        <div>
          <label htmlFor="lang">{t("account.lang")}</label>
          <select id="lang" value={f.lang} onChange={set("lang")}>
            <option value="fr">{t("account.lang.fr")}</option>
            <option value="ar">{t("account.lang.ar")}</option>
          </select>
        </div>
      </div>
      {msg && <p className={msg.ok ? "ok" : "err"} role={msg.ok ? "status" : "alert"}>{msg.text}</p>}
      <div className="actions">
        <button className="btn" disabled={busy || !f.first_name.trim() || !f.last_name.trim()}>{t("account.save")}</button>
      </div>
    </form>
  );
}

/** Changer son mot de passe (ou en choisir un : compte créé avant les mots de passe, ou mot de passe provisoire). */
function PasswordForm({ user, onSaved }: { user: User; onSaved: () => void }) {
  const [current, setCurrent] = useState("");
  const [next, setNext] = useState("");
  const [msg, setMsg] = useState<{ ok: boolean; text: string } | null>(null);
  const [busy, setBusy] = useState(false);
  const has = user.has_password !== false;

  async function save(e: React.FormEvent) {
    e.preventDefault();
    setBusy(true);
    setMsg(null);
    try {
      // Les autres appareils sont déconnectés ; celui-ci reçoit un nouveau jeton
      const r = await api<{ token?: string }>("/auth/me/password", { method: "POST", json: { current, new: next } });
      if (r?.token) session.save(r.token, { ...user, has_password: true });
      setMsg({ ok: true, text: t("account.password.changed") });
      setCurrent("");
      setNext("");
      onSaved();
    } catch (err) {
      setMsg({ ok: false, text: errText(err) });
    }
    setBusy(false);
  }

  return (
    <form onSubmit={save} noValidate>
      {!has && <p className="notice">{t("account.password.none")}</p>}
      {has && (
        <>
          <label htmlFor="pw-current">{t("account.password.current")}</label>
          <input id="pw-current" type="password" autoComplete="current-password" maxLength={128} value={current} onChange={(e) => setCurrent(e.target.value)} />
        </>
      )}
      <label htmlFor="pw-new">{t("account.password.new")}</label>
      <input id="pw-new" type="password" autoComplete="new-password" maxLength={128} value={next} onChange={(e) => setNext(e.target.value)} />
      {msg && <p className={msg.ok ? "ok" : "err"} role={msg.ok ? "status" : "alert"}>{msg.text}</p>}
      <div className="actions">
        <button className="btn btn-ghost" disabled={busy || next.length < 8 || (has && !current)}>
          {has ? t("account.password.change") : t("account.password.set")}
        </button>
      </div>
    </form>
  );
}

/** Ajout ou modification d'une voiture. Matricule déjà pris : message et signalement à l'équipe. */
function CarForm({ car, onDone, onCancel }: { car: UserCar | null; onDone: () => void; onCancel: () => void }) {
  const [plate, setPlate] = useState(car?.plate ?? "");
  const [model, setModel] = useState<Vehicle | null>(null);
  const [changeModel, setChangeModel] = useState(!car);
  const [notListed, setNotListed] = useState(Boolean(car && !car.variant_id));
  const [label, setLabel] = useState(car?.label ?? "");
  const [year, setYear] = useState(car?.year ? String(car.year) : "");
  const [nickname, setNickname] = useState(car?.nickname ?? "");
  const [mileage, setMileage] = useState(car?.mileage_km != null ? String(car.mileage_km) : "");
  const [vin, setVin] = useState(car?.vin ?? "");
  const [error, setError] = useState("");
  const [taken, setTaken] = useState(false);
  const [reportMsg, setReportMsg] = useState("");
  const [reported, setReported] = useState(false);
  const [busy, setBusy] = useState(false);

  async function save(e: React.FormEvent) {
    e.preventDefault();
    setBusy(true);
    setError("");
    setTaken(false);
    const json: Record<string, unknown> = {
      plate, nickname: nickname || null, mileage_km: mileage ? Number(mileage) : null, vin: vin || null,
    };
    if (notListed) Object.assign(json, { variant_id: null, label, year: year ? Number(year) : null });
    else if (model) Object.assign(json, { variant_id: model.variantId, label: null, year: model.year ?? null });
    try {
      if (car) {
        await api(`/me/vehicles/${car.id}`, { method: "PATCH", json }).catch((err) => {
          // Kilométrage plus petit que l'ancien : souvent un chiffre oublié ; enregistré seulement si on le confirme
          if (!(err instanceof ApiError && err.code === "mileage_lower") || !window.confirm(t("account.cars.mileage.lower"))) throw err;
          return api(`/me/vehicles/${car.id}`, { method: "PATCH", json: { ...json, mileage_confirmed: true } });
        });
      } else await api("/me/vehicles", { method: "POST", json });
      onDone();
    } catch (err) {
      setTaken(err instanceof ApiError && err.code === "plate_taken");
      setError(errText(err));
    }
    setBusy(false);
  }

  async function report() {
    setBusy(true);
    try {
      await api("/me/plate-reports", { method: "POST", json: { plate, message: reportMsg || null } });
      setReported(true);
    } catch (err) {
      setError(errText(err));
    }
    setBusy(false);
  }

  const needModel = !car && !notListed && !model;
  return (
    <form className="car-form" onSubmit={save} noValidate>
      <h3>{car ? car.display : t("account.cars.add")}</h3>
      <label htmlFor="plate">{t("account.cars.plate")}</label>
      <input id="plate" inputMode="numeric" autoComplete="off" required maxLength={24} placeholder={t("account.cars.plate.placeholder")}
        value={plate} onChange={(e) => { setPlate(e.target.value); setTaken(false); setReported(false); }} />
      <p className="help">{t("account.cars.plate.help")}</p>

      {!notListed && (changeModel ? (
        <VehiclePicker remember={false} onChange={setModel} />
      ) : (
        <p>
          <span className="meta">{t("account.cars.model")}</span><br /><strong>{car?.display}</strong>{" "}
          <button type="button" className="btn btn-ghost" onClick={() => setChangeModel(true)}>{t("account.cars.model.change")}</button>
        </p>
      ))}
      {model && !notListed && <p className="ok">{model.label}</p>}
      <label className="check">
        <input type="checkbox" checked={notListed} onChange={(e) => setNotListed(e.target.checked)} />
        <span>{t("account.cars.notListed")}</span>
      </label>
      {notListed && (
        <div className="row">
          <div>
            <label htmlFor="car-label">{t("account.cars.label")}</label>
            <input id="car-label" maxLength={120} placeholder={t("account.cars.label.placeholder")} value={label} onChange={(e) => setLabel(e.target.value)} />
          </div>
          <div>
            <label htmlFor="car-year">{t("account.cars.year")}</label>
            <input id="car-year" inputMode="numeric" maxLength={4} value={year} onChange={(e) => setYear(e.target.value.replace(/\D/g, ""))} />
          </div>
        </div>
      )}

      <label htmlFor="nickname">{t("account.cars.nickname")} <span className="meta">({t("account.optional")})</span></label>
      <input id="nickname" maxLength={60} placeholder={t("account.cars.nickname.placeholder")} value={nickname} onChange={(e) => setNickname(e.target.value)} />
      <label htmlFor="mileage">{t("account.cars.mileage")} <span className="meta">({t("account.optional")})</span></label>
      <input id="mileage" inputMode="numeric" maxLength={7} value={mileage} onChange={(e) => setMileage(e.target.value.replace(/\D/g, ""))} />
      <p className="help">{t("account.cars.mileage.help")}</p>
      <label htmlFor="vin">{t("account.cars.vin")} <span className="meta">({t("account.optional")})</span></label>
      <input id="vin" autoCapitalize="characters" autoComplete="off" maxLength={24} value={vin} onChange={(e) => setVin(e.target.value.toUpperCase())} />
      <p className="help">{t("account.cars.vin.help")}</p>

      {error && <p className="err" role="alert">{error}</p>}
      {taken && !reported && (
        <div>
          <p className="help">{t("transfer.takenHint")}</p>
          <label htmlFor="report-msg">{t("account.cars.taken.message")}</label>
          <input id="report-msg" maxLength={500} value={reportMsg} onChange={(e) => setReportMsg(e.target.value)} />
          <div className="actions"><button type="button" className="btn btn-ghost" disabled={busy} onClick={report}>{t("account.cars.taken.report")}</button></div>
        </div>
      )}
      {reported && <p className="ok" role="status">{t("account.cars.taken.sent")}</p>}
      <div className="actions">
        <button className="btn" disabled={busy || !plate.trim() || needModel || (notListed && !label.trim())}>{t("account.cars.save")}</button>
        <button type="button" className="btn btn-ghost" onClick={onCancel}>{t("account.cars.cancel")}</button>
      </div>
    </form>
  );
}

type Panel = "maint" | "papers" | "recalls" | "fuel" | "costs" | "sound" | "sell";
type Level = "alert" | "warn" | "ok" | "none";

/** État de chaque témoin d'une voiture, lu dans les données déjà renvoyées par /me/vehicles. */
function gauges(c: UserCar): { panel: Panel; label: string; level: Level; status: string }[] {
  const items = c.maintenance_items;
  const due = items ? items.filter((i) => i.status === "due").length : (c.maintenance_due ?? 0);
  const soon = items ? items.filter((i) => i.status === "soon").length : 0;
  // Jamais noté et intervalle dépassé : « à vérifier », pas « rien à prévoir » (le panneau disait l'inverse)
  const check = c.maintenance_check ?? 0;
  const maint: [Level, string] = due > 0 ? ["alert", t("car.status.maint.due", { n: due })]
    : soon > 0 ? ["warn", t("car.status.maint.soon", { n: soon })]
    : check > 0 ? ["warn", t("car.status.maint.check", { n: check })]
    : c.mileage_km == null ? ["none", t("car.status.maint.noKm")]
    : ["ok", t("car.status.maint.ok")];

  const alerts = [...(c.papers_alerts ?? [])].sort((a, b) => a.days_left - b.days_left);
  const hasPapers = Boolean(c.papers?.controle || c.papers?.assurance);
  let papers: [Level, string];
  if (alerts.length > 1) {
    papers = [alerts.some((a) => a.status !== "soon") ? "alert" : "warn", t("car.status.papers.many", { n: alerts.length })];
  } else if (alerts.length === 1) {
    const a = alerts[0];
    const doc = t(`papers.${a.kind}`);
    papers = [a.status === "soon" ? "warn" : "alert",
      a.status === "expired" ? t("car.status.papers.expired", { doc }) : t("car.status.papers.days", { doc, n: a.days_left })];
  } else papers = hasPapers ? ["ok", t("car.status.papers.ok")] : ["none", t("car.status.papers.empty")];

  const nr = c.recalls_count ?? 0;
  const recalls: [Level, string] = nr > 0 ? ["warn", t("car.status.recalls.some", { n: nr })] : ["ok", t("car.status.recalls.none")];
  const f = c.fuel;
  const fuel: [Level, string] = f?.rise ? ["warn", t("car.status.fuel.rise", { pct: f.rise.pct })]
    : f?.last != null ? ["ok", lPer100(f.last)]
    : f?.count ? ["none", t("car.status.fuel.one")] : ["none", t("car.status.fuel.none")];
  return [
    { panel: "maint", label: t("maint.button"), level: maint[0], status: maint[1] },
    { panel: "papers", label: t("papers.button"), level: papers[0], status: papers[1] },
    { panel: "recalls", label: t("recalls.button"), level: recalls[0], status: recalls[1] },
    { panel: "fuel", label: t("fuel.button"), level: fuel[0], status: fuel[1] },
  ];
}

/** Une voiture : bandeau (nom, plaque, kilométrage), trois témoins qui ouvrent leur panneau, actions secondaires. */
function CarDash({ c, open, setOpen, onEdit, onRemove, reload }: {
  c: UserCar; open: Panel | null; setOpen: (p: Panel | null) => void; onEdit: () => void; onRemove: () => void; reload: () => void;
}) {
  const toggle = (p: Panel) => setOpen(open === p ? null : p);
  const panelId = `car-panel-${c.id}`;
  return (
    <li className="car-dash" id={`voiture-${c.id}`}>
      <div className="car-dash-head">
        <div className="car-dash-id">
          <h3 className="car-dash-name">{c.nickname || c.display}</h3>
          {c.nickname && <span className="car-dash-model">{c.display}</span>}
        </div>
        <div className="car-dash-plate">
          <span className="plate">{c.plate}</span>
          {c.mileage_km != null && <span className="car-dash-km">{t("account.cars.km", { km: c.mileage_km.toLocaleString(locale()) })}</span>}
        </div>
      </div>
      <div className="car-gauges" role="group" aria-label={t("car.gauges", { car: c.nickname || c.display })}>
        {gauges(c).map((g) => (
          <button key={g.panel} type="button" className={`gauge is-${g.level}`} aria-expanded={open === g.panel} aria-controls={panelId}
            aria-labelledby={`g-${c.id}-${g.panel}`} aria-describedby={`gs-${c.id}-${g.panel}`} onClick={() => toggle(g.panel)}>
            <span className="gauge-lamp" aria-hidden />
            <span className="gauge-label" id={`g-${c.id}-${g.panel}`}>{g.label}</span>
            <span className="gauge-status" id={`gs-${c.id}-${g.panel}`}>{g.status}</span>
          </button>
        ))}
      </div>
      {open && (
        <div className="car-panel" id={panelId}>
          {open === "maint" && <Maintenance car={c} onChange={reload} />}
          {open === "papers" && <Papers car={c} onChange={reload} />}
          {open === "recalls" && <Recalls car={c} />}
          {open === "fuel" && <Fuel car={c} onChange={reload} />}
          {open === "costs" && <Expenses car={c} />}
          {open === "sound" && <EngineSound car={c} />}
          {open === "sell" && <TransferPanel car={c} />}
        </div>
      )}
      <div className="car-dash-foot">
        <button type="button" className="link-btn" onClick={onEdit}>{t("account.cars.edit")}</button>
        <button type="button" className="link-btn" aria-expanded={open === "costs"} aria-controls={panelId} onClick={() => toggle("costs")}>
          {t("costs.button")}
        </button>
        <button type="button" className="link-btn" aria-expanded={open === "sound"} aria-controls={panelId} onClick={() => toggle("sound")}>
          {t("sound.button")}
        </button>
        <button type="button" className="link-btn" aria-expanded={open === "sell"} aria-controls={panelId} onClick={() => toggle("sell")}>
          {t("transfer.button")}
        </button>
        <Link className="link-btn" href={`/compte/carnet/${c.id}`}>{t("booklet.button")}</Link>
        <button type="button" className="link-btn is-danger" onClick={onRemove}>{t("account.cars.remove")}</button>
      </div>
    </li>
  );
}

type Season = { id: string; title: string; body: string; items: string[] };

/** Rappel de la saison en cours (vents de sable, chaleurs, pluies, froid), au-dessus des voitures ; replié pour
 * l'année une fois lu. */
function SeasonTip() {
  const [season, setSeason] = useState<Season | null>(null);
  useEffect(() => {
    api<{ season?: Season | null }>("/me/alerts", { background: true }).then((r) => {
      const s = r.season;
      if (s && localStorage.getItem(`dalil.saison.${s.id}.${new Date().getFullYear()}`) !== "1") setSeason(s);
    }).catch(() => undefined);
  }, []);
  if (!season) return null;
  function hide() {
    try { localStorage.setItem(`dalil.saison.${season!.id}.${new Date().getFullYear()}`, "1"); } catch { /* indisponible */ }
    setSeason(null);
  }
  return (
    <div className="card season-tip" role="note">
      <strong>{season.title}</strong>
      <p>{season.body}</p>
      <button type="button" className="link-btn" onClick={hide}>{t("season.hide")}</button>
    </div>
  );
}

function Cars({ cars, reload, openUpkeep, openPapers, openRecalls }: { cars: UserCar[]; reload: () => void;
  openUpkeep?: number | null; openPapers?: number | null; openRecalls?: number | null }) {
  const [editing, setEditing] = useState<UserCar | "new" | null>(cars.length ? null : "new");
  // Un seul panneau ouvert à la fois ; ouvert d'emblée par ?entretien=, ?papiers= ou ?rappels= (rappels de l'accueil)
  const initial: { car: number; panel: Panel } | null = openUpkeep ? { car: openUpkeep, panel: "maint" }
    : openPapers ? { car: openPapers, panel: "papers" } : openRecalls ? { car: openRecalls, panel: "recalls" } : null;
  const [open, setOpen] = useState(initial);
  const [error, setError] = useState("");

  useEffect(() => {
    if (initial) document.getElementById(`voiture-${initial.car}`)?.scrollIntoView({ block: "start" });
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, []);

  async function remove(c: UserCar) {
    if (!window.confirm(t("account.cars.remove.confirm"))) return;
    try {
      await api(`/me/vehicles/${c.id}`, { method: "DELETE" });
      reload();
    } catch (err) {
      setError(errText(err));
    }
  }
  const done = () => { setEditing(null); reload(); };

  return (
    <>
      {cars.length > 0 && <SeasonTip />}
      {cars.length === 0 && editing === null && <p className="help">{t("account.cars.empty")}</p>}
      <ul className="car-list">
        {cars.map((c) => (editing !== "new" && editing?.id === c.id ? (
          <li key={c.id} className="car-dash" id={`voiture-${c.id}`}>
            <CarForm car={c} onDone={done} onCancel={() => setEditing(null)} />
          </li>
        ) : (
          <CarDash key={c.id} c={c} reload={reload} open={open?.car === c.id ? open.panel : null}
            setOpen={(p) => setOpen(p ? { car: c.id, panel: p } : null)} onEdit={() => setEditing(c)} onRemove={() => remove(c)} />
        )))}
      </ul>
      {error && <p className="err" role="alert">{error}</p>}
      {editing === "new" ? (
        <CarForm key="new" car={null} onDone={done} onCancel={() => setEditing(null)} />
      ) : (
        <div className="actions"><button className="btn" onClick={() => setEditing("new")}>{t("account.cars.add")}</button></div>
      )}
      {/* Une voiture achetée d'occasion : son carnet se reprend avec le code du vendeur (même sans autre voiture) */}
      <div className="takeover-quiet"><TakeOver onDone={done} /></div>
    </>
  );
}

function History({ cars }: { cars: UserCar[] }) {
  const [items, setItems] = useState<HistoryItem[] | null>(null);
  const [car, setCar] = useState("");
  const [failed, setFailed] = useState(false);
  const load = useCallback(() => {
    setFailed(false);
    api<HistoryItem[]>(`/me/diagnoses${car ? `?vehicle_id=${car}` : ""}`).then(setItems).catch(() => { setItems(null); setFailed(true); });
  }, [car]);
  useEffect(load, [load]);
  const name = (id: number | null) => cars.find((c) => c.id === id);
  return (
    <>
      {cars.length > 1 && (
        <select aria-label={t("account.history.allCars")} value={car} onChange={(e) => setCar(e.target.value)} style={{ maxWidth: "20rem" }}>
          <option value="">{t("account.history.allCars")}</option>
          {cars.map((c) => <option key={c.id} value={c.id}>{c.nickname || c.display}</option>)}
        </select>
      )}
      {failed && <LoadError retry={load} />}
      {items && items.length === 0 && (
        <p className="help" style={{ marginTop: 0 }}>{t("account.history.empty")} <Link href="/">{t("account.history.start")}</Link></p>
      )}
      <ul className="list">
        {(items ?? []).map((h) => {
          const c = name(h.user_vehicle_id);
          return (
            <li key={h.session_id}>
              <span>
                <Link href={`/diagnostic/${h.session_id}`}><strong>{h.top ? `${h.top.name} ${t("common.arrow")} ${h.top.part}` : t("account.history.unknown")}</strong></Link>
                <br />
                <span className="meta">
                  {new Date(h.created_at).toLocaleDateString(locale())}{c ? ` · ${c.nickname || c.display}` : ""} · « {h.text} »
                </span>
                {h.opinion && (
                  <span className={`tag-opinion${h.opinion.new ? " is-new" : ""}`}>
                    {t(h.opinion.status === "open" ? "account.history.opinion.open" : h.opinion.new ? "account.history.opinion.new" : "account.history.opinion.done")}
                  </span>
                )}
              </span>
            </li>
          );
        })}
      </ul>
    </>
  );
}

/** Mon compte : informations, voitures, historique, déconnexion, suppression (loi 18-07, section 10 du cahier). */
function Account() {
  const router = useRouter();
  const params = useSearchParams();
  const welcome = params.get("bienvenue") === "1";
  const askPlace = params.get("lieu") === "1";   // compte sans commune (créé avant le 05/12/2026)
  const nextRaw = params.get("next");
  const next = nextRaw ? safeNext(nextRaw, "") : null;   // jamais vers un autre site (redirection ouverte)
  const [user, setUser] = useState<User | null>(null);
  const [cars, setCars] = useState<UserCar[] | null>(null);
  const [ready, setReady] = useState(false);
  const [done, setDone] = useState(false);
  const [error, setError] = useState("");

  const [carsFailed, setCarsFailed] = useState(false);
  const loadCars = useCallback(() => {
    setCarsFailed(false);
    api<UserCar[]>("/me/vehicles").then(setCars).catch(() => setCarsFailed(true));   // les voitures déjà lues restent
  }, []);
  const [password, setPassword] = useState("");   // demandé avant d'effacer le compte
  useEffect(() => {
    const u = session.user();
    setUser(u);
    setReady(true);
    if (u) {
      loadCars();
      api<User>("/auth/me").then((fresh) => setUser({ ...u, ...fresh })).catch(() => undefined);
    }
  }, [loadCars]);

  async function remove() {
    if (!window.confirm(t("account.delete.confirm"))) return;
    try {
      await api("/auth/me", { method: "DELETE", json: { password } });
      await logout();   // rien ne reste sur l'appareil
      setUser(null);
      setDone(true);
    } catch (e) {
      setError(errText(e));
    }
  }

  if (!ready) return <Loading />;
  if (done) return (<section><h1>{t("account.title")}</h1><p className="ok" role="status">{t("account.deleted")}</p></section>);
  if (!user) {
    return (
      <section>
        <h1>{t("account.title")}</h1>
        <p>{t("account.loginFirst")}</p>
        <Link className="btn" href="/connexion?next=/compte">{t("nav.login")}</Link>
      </section>
    );
  }
  const complete = Boolean(user.first_name && user.last_name);
  const initials = ((user.first_name?.[0] ?? "") + (user.last_name?.[0] ?? "")).toUpperCase() || "?";
  const carsSection = complete && (
    <section className="acc-section" aria-labelledby="acc-cars">
      <h2 id="acc-cars" className="acc-section-title">{t("account.cars")}</h2>
      {cars ? <Cars cars={cars} reload={loadCars} openUpkeep={params.get("entretien") ? Number(params.get("entretien")) : null}
          openPapers={params.get("papiers") ? Number(params.get("papiers")) : null}
          openRecalls={params.get("rappels") ? Number(params.get("rappels")) : null} />
        : carsFailed ? <LoadError retry={loadCars} /> : <Loading />}
      {welcome && next && next !== "/compte" && (
        <div className="actions"><button className="btn btn-primary btn-block" onClick={() => router.push(next)}>{t("account.continue")}</button></div>
      )}
    </section>
  );
  // Profil replié une fois rempli : une ligne qui le résume, ouverte d'emblée tant que le prénom ou le nom manque
  const needPlace = !user.place;
  const profileSummary = [user.place && placeName(user.place.commune, user.place.commune_ar), user.email].filter(Boolean).map(iso).join(" · ")
    || t("account.profile.hint");
  const settingsSection = (
    <section className="acc-section" aria-labelledby="acc-settings">
      <h2 id="acc-settings" className="acc-section-title">{t("account.section.settings")}</h2>
      <div className="card acc-settings">
        <details className="acc-fold" open={!complete || needPlace}>
          <summary>
            <span><strong>{t("account.profile")}</strong><span className="meta">{profileSummary}</span></span>
            <span className="chev" aria-hidden />
          </summary>
          <ProfileForm user={user} onSaved={(u) => { setUser(u); if (askPlace && u.place && next) router.push(next); }} />
        </details>
        <details className="acc-fold">
          <summary>
            <span><strong>{t("account.password")}</strong>
              <span className="meta">{user.has_password === false ? t("account.password.missing") : t("account.password.hint")}</span></span>
            <span className="chev" aria-hidden />
          </summary>
          <PasswordForm user={user} onSaved={() => setUser({ ...user, has_password: true })} />
        </details>
        <Security user={user} onChange={setUser} />
        <PushToggle />
        <InstallApp place="account" />
        <details className="acc-fold acc-fold-danger">
          <summary>
            <span><strong>{t("account.delete.title")}</strong><span className="meta">{t("account.delete.hint")}</span></span>
            <span className="chev" aria-hidden />
          </summary>
          <p className="help" style={{ marginTop: 0 }}>{t("account.delete.text")}</p>
          {user.has_password !== false && (
            <>
              <label htmlFor="delete-password">{t("account.delete.password")}</label>
              <input id="delete-password" type="password" autoComplete="current-password" maxLength={128} value={password}
                onChange={(e) => { setPassword(e.target.value); setError(""); }} />
            </>
          )}
          {error && <p className="err" role="alert">{error}</p>}
          <div className="actions">
            <button className="btn btn-danger" disabled={user.has_password !== false && !password} onClick={remove}>{t("account.delete.button")}</button>
          </div>
        </details>
      </div>
      <div className="actions">
        <button className="btn btn-ghost btn-block" onClick={async () => { await logout(); setUser(null); }}>{t("nav.logout")}</button>
      </div>
    </section>
  );
  // Juste après l'inscription, sans voiture : pas de « Mon activité » (encore vide) ; les réglages restent, repliés
  const firstVisit = welcome && complete && cars !== null && cars.length === 0;
  return (
    <section>
      <div className="account-head">
        <span className="avatar" aria-hidden>{initials}</span>
        <div>
          <h1>{welcome ? t("account.welcome.title") : t("account.title")}</h1>
          {user.name && <span className="account-name">{user.name}</span>}
          <span className="meta">{t(`account.role.${user.role}`)}, <bdi dir="ltr">{user.phone}</bdi></span>
        </div>
      </div>
      {welcome && <p className="lead">{complete ? t("account.welcome.cars") : t("account.welcome.text")}</p>}
      {needPlace && <p className="lead" role="status">{t("account.place.ask")}</p>}

      {/* Tant que le profil n'est pas rempli (nom, wilaya, commune), il passe en premier : c'est l'étape suivante */}
      {(!complete || needPlace) && settingsSection}
      {carsSection}

      {!firstVisit && <section className="acc-section" aria-labelledby="acc-activity">
        <h2 id="acc-activity" className="acc-section-title">{t("account.section.activity")}</h2>
        <Link className="card acc-link" href="/demandes">
          <span><strong>{t("requests.title")}</strong><span className="meta">{t("requests.accountHelp")}</span></span>
          <span className="chev" aria-hidden />
        </Link>
        {complete && (
          <div className="card">
            <h3 className="card-title">{t("account.history")}</h3>
            <History cars={cars ?? []} />
          </div>
        )}
        <PriceWatches />
      </section>}

      {complete && !needPlace && settingsSection}
    </section>
  );
}

export default function AccountPage() {
  return (
    <Suspense fallback={null}>
      <Account />
    </Suspense>
  );
}
