"use client";
import qrcode from "qrcode-generator";
import { useMemo, useState } from "react";
import { api, ApiError, session, type User } from "@/lib/api";
import { t } from "@/lib/i18n";

type Saved = { token: string; user: User; backup_codes?: string[] };

/** QR code du réglage de l'application d'authentification (adresse otpauth://, jamais envoyée ailleurs). */
function SetupQr({ uri }: { uri: string }) {
  const svg = useMemo(() => {
    const q = qrcode(0, "M");
    q.addData(uri);
    q.make();
    return q.createSvgTag({ cellSize: 5, margin: 2, scalable: true });
  }, [uri]);
  // SVG produit par la bibliothèque à partir de l'adresse du serveur : aucun texte saisi par un utilisateur
  return <div className="poster-qr" style={{ maxWidth: 220 }} role="img" aria-label={t("security.2fa.qr")} dangerouslySetInnerHTML={{ __html: svg }} />;
}

const errText = (e: unknown) => (e instanceof ApiError && e.message ? e.message : t("common.error"));

/** « Sécurité » dans « Mon compte » : double authentification (application d'authentification) et déconnexion de
 * tous les autres appareils (téléphone perdu, mot de passe confié à quelqu'un). */
export default function Security({ user, onChange }: { user: User; onChange: (u: User) => void }) {
  const [step, setStep] = useState<"idle" | "password" | "scan" | "disable" | "codes">("idle");
  // Codes de secours : montrés une seule fois (à l'activation ou quand on en demande de nouveaux)
  const [codes, setCodes] = useState<string[] | null>(null);
  const [password, setPassword] = useState("");
  const [code, setCode] = useState("");
  const [setup, setSetup] = useState<{ secret: string; uri: string } | null>(null);
  const [msg, setMsg] = useState<{ ok: boolean; text: string } | null>(null);
  const [busy, setBusy] = useState(false);
  const hasPassword = user.has_password !== false;

  async function run(fn: () => Promise<void>) {
    setBusy(true);
    setMsg(null);
    try { await fn(); } catch (e) { setMsg({ ok: false, text: errText(e) }); }
    setBusy(false);
  }

  const start = () => run(async () => {
    setSetup(await api<{ secret: string; uri: string }>("/auth/me/2fa/setup", { method: "POST", json: { password: password || null } }));
    setPassword("");
    setStep("scan");
  });

  const enable = () => run(async () => {
    const r = await api<Saved>("/auth/me/2fa/enable", { method: "POST", json: { code } });
    session.save(r.token, r.user);
    onChange(r.user);
    setStep("idle"); setCode(""); setSetup(null);
    setCodes(r.backup_codes ?? null);
    setMsg({ ok: true, text: t("security.2fa.enabled") });
  });

  const disable = () => run(async () => {
    const r = await api<Saved>("/auth/me/2fa/disable", { method: "POST", json: { password: password || null, code } });
    session.save(r.token, r.user);
    onChange(r.user);
    setStep("idle"); setCode(""); setPassword("");
    setMsg({ ok: true, text: t("security.2fa.disabled") });
  });

  const newCodes = () => run(async () => {
    const r = await api<{ backup_codes: string[] }>("/auth/me/2fa/backup-codes", { method: "POST",
      json: { password: password || null, code } });
    setCodes(r.backup_codes);
    onChange({ ...user, backup_codes_left: r.backup_codes.length });
    setStep("idle"); setCode(""); setPassword("");
  });

  const logoutOthers = () => run(async () => {
    if (!window.confirm(t("security.logoutAll.confirm"))) return;
    const r = await api<{ token: string }>("/auth/logout-all", { method: "POST" });
    session.save(r.token, user);
    setMsg({ ok: true, text: t("security.logoutAll.done") });
  });

  const codeInput = (
    <>
      <label htmlFor="sec-code">{t("security.2fa.code")}</label>
      <input id="sec-code" inputMode="numeric" autoComplete="one-time-code" maxLength={6} value={code}
        onChange={(e) => setCode(e.target.value.replace(/[^0-9]/g, ""))} />
    </>
  );
  const passwordInput = hasPassword && (
    <>
      <label htmlFor="sec-pw">{t("account.password.current")}</label>
      <input id="sec-pw" type="password" autoComplete="current-password" maxLength={128} value={password}
        onChange={(e) => setPassword(e.target.value)} />
    </>
  );

  return (
    <details className="acc-fold">
      <summary>
        <span><strong>{t("security.title")}</strong>
          <span className="meta">{user.totp ? t("security.2fa.on") : t("security.2fa.off")}</span></span>
        <span className="chev" aria-hidden />
      </summary>
      <p className="help" style={{ marginTop: 0 }}>{t("security.2fa.help")}</p>
      {step === "idle" && !user.totp && (
        <div className="actions"><button className="btn btn-ghost" onClick={() => setStep("password")}>{t("security.2fa.start")}</button></div>
      )}
      {step === "password" && (
        <form onSubmit={(e) => { e.preventDefault(); start(); }} noValidate>
          {passwordInput}
          <div className="actions">
            <button className="btn" disabled={busy || (hasPassword && !password)}>{t("security.2fa.next")}</button>
            <button type="button" className="btn btn-ghost" onClick={() => setStep("idle")}>{t("common.cancel")}</button>
          </div>
        </form>
      )}
      {step === "scan" && setup && (
        <form onSubmit={(e) => { e.preventDefault(); enable(); }} noValidate>
          <p className="help">{t("security.2fa.scan")}</p>
          <SetupQr uri={setup.uri} />
          <p className="meta">{t("security.2fa.secret")} <bdi dir="ltr"><code>{setup.secret}</code></bdi></p>
          {codeInput}
          <div className="actions">
            <button className="btn" disabled={busy || code.length !== 6}>{t("security.2fa.confirm")}</button>
            <button type="button" className="btn btn-ghost" onClick={() => { setStep("idle"); setSetup(null); }}>{t("common.cancel")}</button>
          </div>
        </form>
      )}
      {codes && (
        <div className="notice" role="status">
          <p style={{ marginTop: 0 }}><strong>{t("security.codes.title")}</strong> {t("security.codes.help")}</p>
          <ul className="backup-codes" dir="ltr">{codes.map((c) => <li key={c}><code>{c}</code></li>)}</ul>
          <div className="actions"><button className="btn btn-ghost" onClick={() => setCodes(null)}>{t("security.codes.saved")}</button></div>
        </div>
      )}
      {step === "idle" && user.totp && (
        <>
          <p className="meta">{t("security.codes.left", { n: String(user.backup_codes_left ?? 0) })}</p>
          <div className="actions">
            <button className="btn btn-ghost" onClick={() => setStep("codes")}>{t("security.codes.new")}</button>
            <button className="btn btn-ghost" onClick={() => setStep("disable")}>{t("security.2fa.disable")}</button>
          </div>
        </>
      )}
      {step === "codes" && (
        <form onSubmit={(e) => { e.preventDefault(); newCodes(); }} noValidate>
          {passwordInput}
          {codeInput}
          <div className="actions">
            <button className="btn" disabled={busy || code.length !== 6 || (hasPassword && !password)}>{t("security.codes.new")}</button>
            <button type="button" className="btn btn-ghost" onClick={() => setStep("idle")}>{t("common.cancel")}</button>
          </div>
        </form>
      )}
      {step === "disable" && (
        <form onSubmit={(e) => { e.preventDefault(); disable(); }} noValidate>
          {passwordInput}
          {codeInput}
          <div className="actions">
            <button className="btn btn-danger" disabled={busy || code.length !== 6 || (hasPassword && !password)}>{t("security.2fa.disable")}</button>
            <button type="button" className="btn btn-ghost" onClick={() => setStep("idle")}>{t("common.cancel")}</button>
          </div>
        </form>
      )}
      {msg && <p className={msg.ok ? "ok" : "err"} role={msg.ok ? "status" : "alert"}>{msg.text}</p>}
      <div className="actions">
        <button className="btn btn-ghost" disabled={busy} onClick={logoutOthers}>{t("security.logoutAll")}</button>
      </div>
    </details>
  );
}
