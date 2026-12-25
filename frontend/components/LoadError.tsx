import { t } from "@/lib/i18n";

/** Liste que le serveur n'a pas donnée (réseau coupé, panne) : à ne jamais montrer comme une liste vide. */
export default function LoadError({ retry }: { retry: () => void }) {
  return (
    <div className="card" role="alert">
      <p style={{ marginTop: 0 }}>{t("load.error")}</p>
      <button type="button" className="btn" onClick={retry}>{t("load.retry")}</button>
    </div>
  );
}
