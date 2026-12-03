"use client";
import { useEffect, useState } from "react";
import { api, ApiError } from "@/lib/api";
import { t } from "@/lib/i18n";

type State = "loading" | "unsupported" | "unavailable" | "denied" | "off" | "on";

function keyBytes(b64: string): Uint8Array {
  const pad = "=".repeat((4 - (b64.length % 4)) % 4);
  const raw = atob((b64 + pad).replace(/-/g, "+").replace(/_/g, "/"));
  return Uint8Array.from(raw, (c) => c.charCodeAt(0));
}

async function registration(): Promise<ServiceWorkerRegistration> {
  return (await navigator.serviceWorker.getRegistration()) ?? navigator.serviceWorker.register("/sw.js");
}

/** « Notifications sur ce téléphone » : réponse d'un magasin, pièce gardée, papiers à renouveler, entretien, baisse
 * de prix, même DALIL fermé. Le navigateur demande l'accord ; https obligatoire (ou localhost). */
export default function PushToggle() {
  const [state, setState] = useState<State>("loading");
  const [key, setKey] = useState<string | null>(null);
  const [msg, setMsg] = useState("");
  const [busy, setBusy] = useState(false);

  useEffect(() => {
    (async () => {
      if (!("serviceWorker" in navigator) || !("PushManager" in window) || !("Notification" in window) || !window.isSecureContext) {
        return setState("unsupported");
      }
      const cfg = await api<{ enabled: boolean; public_key: string | null }>("/push/config").catch(() => null);
      if (!cfg?.enabled || !cfg.public_key) return setState("unavailable");
      setKey(cfg.public_key);
      if (Notification.permission === "denied") return setState("denied");
      const sub = await (await registration()).pushManager.getSubscription().catch(() => null);
      setState(sub ? "on" : "off");
    })();
  }, []);

  async function enable() {
    if (!key) return;
    setBusy(true);
    setMsg("");
    try {
      if ((await Notification.requestPermission()) !== "granted") return setState("denied");
      const reg = await registration();
      await navigator.serviceWorker.ready;
      const sub = await reg.pushManager.subscribe({ userVisibleOnly: true, applicationServerKey: keyBytes(key) as BufferSource });
      await api("/me/push", { method: "POST", json: sub.toJSON() });
      setState("on");
    } catch (e) {
      setMsg(e instanceof ApiError && e.message ? e.message : t("push.error"));
    } finally {
      setBusy(false);
    }
  }

  async function disable() {
    setBusy(true);
    const sub = await (await registration()).pushManager.getSubscription().catch(() => null);
    if (sub) {
      await api("/me/push/remove", { method: "POST", json: { endpoint: sub.endpoint } }).catch(() => undefined);
      await sub.unsubscribe().catch(() => undefined);
    }
    setState("off");
    setBusy(false);
  }

  async function test() {
    setMsg("");
    try {
      await api("/me/push/test", { method: "POST" });
      setMsg(t("push.testSent"));
    } catch (e) {
      setMsg(e instanceof ApiError && e.message ? e.message : t("push.error"));
    }
  }

  return (
    <details className="acc-fold">
      <summary>
        <span><strong>{t("push.title")}</strong><span className="meta">{t(`push.state.${state}`)}</span></span>
        <span className="chev" aria-hidden />
      </summary>
      <p className="help" style={{ marginTop: 0 }}>{t("push.help")}</p>
      {state === "off" && <div className="actions"><button className="btn" disabled={busy} onClick={enable}>{t("push.enable")}</button></div>}
      {state === "on" && (
        <div className="actions">
          <button className="btn btn-ghost" onClick={test}>{t("push.test")}</button>
          <button className="btn btn-ghost" disabled={busy} onClick={disable}>{t("push.disable")}</button>
        </div>
      )}
      {state === "denied" && <p className="help">{t("push.deniedHelp")}</p>}
      {msg && <p className="help" role="status">{msg}</p>}
    </details>
  );
}
