"use client";
import Link from "next/link";
import { usePathname } from "next/navigation";
import { useEffect, useState } from "react";
import { LogoMark } from "@/components/Logo";
import { api, session, type User } from "@/lib/api";
import { iso, chooseLang, getLang, t } from "@/lib/i18n";

/** Icônes au trait (24 px), dessinées ici : aucune bibliothèque à télécharger. */
const ICONS: Record<string, React.ReactNode> = {
  diagnose: (
    <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round" aria-hidden>
      {/* Moteur : le voyant « check engine » que tout automobiliste connaît */}
      <g transform="translate(12 12.4) scale(1.2) translate(-12.5 -12.25)">
        <path vectorEffect="non-scaling-stroke" d="M7 9h7l2 2h2.5v5H16l-2 2H8.5L7 16.5z" />
        <path vectorEffect="non-scaling-stroke" d="M9 9V6.5h5M11.5 6.5V9" />
        <path vectorEffect="non-scaling-stroke" d="M7 12.5H4.5M4.5 10.5v4" />
        <path vectorEffect="non-scaling-stroke" d="M18.5 12h2v3h-2" />
      </g>
    </svg>
  ),
  parts: (
    <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round" aria-hidden>
      {/* Disque de frein avec son étrier : une pièce auto reconnue au premier coup d'œil */}
      <circle cx="11" cy="13" r="8" />
      <circle cx="11" cy="13" r="2.5" />
      <path d="M11 7.6v.01M16.4 13v.01M11 18.4v.01M5.6 13v.01" />
      <path d="M15 3.6a10 10 0 0 1 5.4 5.4" />
    </svg>
  ),
  shop: (
    <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round" aria-hidden>
      <path d="M4 9.5V20h16V9.5" />
      <path d="M2.5 9.5 4.5 4h15l2 5.5c0 1.4-1.3 2.5-2.9 2.5s-2.9-1.1-2.9-2.5c0 1.4-1.3 2.5-2.9 2.5S9.9 10.9 9.9 9.5C9.9 10.9 8.6 12 7 12s-2.9-1.1-2.9-2.5" />
      <path d="M10 20v-5h4v5" />
    </svg>
  ),
  mechanic: (
    <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round" aria-hidden>
      {/* Clé plate : le mécanicien et les voitures de ses clients */}
      <path d="M14.7 6.3a4 4 0 0 0 5 5L21 13l-2 2-1.3-1.3a4 4 0 0 1-5-5L11 7l2-2z" />
      <path d="m12.5 11.5-8 8a1.4 1.4 0 0 1-2-2l8-8" />
    </svg>
  ),
  account: (
    <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round" aria-hidden>
      <circle cx="12" cy="8" r="4" />
      <path d="M4 21c1.5-4 4.5-6 8-6s6.5 2 8 6" />
    </svg>
  ),
  admin: (
    <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round" aria-hidden>
      <path d="M12 2.5 4 5.5v6c0 5 3.4 8.6 8 10 4.6-1.4 8-5 8-10v-6z" />
      <path d="m9 12 2 2 4-4" />
    </svg>
  ),
};

/** Barre du haut (matériau translucide) ; la navigation devient une barre d'onglets en bas sur téléphone. */
export default function TopBar() {
  const path = usePathname();
  const [user, setUser] = useState<User | null>(null);
  const [online, setOnline] = useState(true);
  const [pending, setPending] = useState(0);
  const [ownShops, setOwnShops] = useState(0);   // fiches que ce compte tient ou aide à tenir
  const [unseen, setUnseen] = useState(0);
  const [papers, setPapers] = useState(0);
  const [opinions, setOpinions] = useState(0);   // avis de mécaniciens reçus, pas encore lus
  const [prices, setPrices] = useState(0);
  // Une requête au serveur dure plus de 300 ms : l'écrou du logo tourne jusqu'à la fin de la dernière
  const [loading, setLoading] = useState(false);
  useEffect(() => {
    let timer: ReturnType<typeof setTimeout> | undefined;
    const on = (e: Event) => {
      const n = (e as CustomEvent<number>).detail;
      clearTimeout(timer);
      if (n > 0) timer = setTimeout(() => setLoading(true), 300);
      else setLoading(false);
    };
    window.addEventListener("dalil-busy", on);
    return () => { clearTimeout(timer); window.removeEventListener("dalil-busy", on); };
  }, []);

  // Réponses de magasins pas encore lues (client connecté) : repère sur l'onglet Compte
  useEffect(() => {
    if (!user) return setUnseen(0);
    let stop = false;
    const read = () => api<{ unseen: number }>("/me/part-requests/unseen", { background: true })
      .then((r) => { if (!stop) setUnseen(r.unseen); }).catch(() => undefined);
    read();
    const id = setInterval(read, 60_000);
    window.addEventListener("dalil-requests-seen", read);
    return () => { stop = true; clearInterval(id); window.removeEventListener("dalil-requests-seen", read); };
  }, [user, path]);

  // Contrôle technique ou assurance qui finit dans 30 jours au plus, ou expiré : repère sur l'onglet Compte aussi
  useEffect(() => {
    if (!user) { setPrices(0); setOpinions(0); return setPapers(0); }
    let stop = false;
    const read = () => api<{ papers: number; prices?: number; opinions?: number }>("/me/alerts", { background: true })
      .then((r) => { if (!stop) { setPapers(r.papers); setPrices(r.prices ?? 0); setOpinions(r.opinions ?? 0); } }).catch(() => undefined);
    read();
    window.addEventListener("dalil-alerts", read);
    return () => { stop = true; window.removeEventListener("dalil-alerts", read); };
  }, [user, path]);

  // Demandes de clients en attente de réponse (gérant ou employé qui y répond) : relu à chaque page et toutes les minutes
  useEffect(() => {
    if (!user || (user.role !== "shop_owner" && user.role !== "admin" && user.role !== "driver")) { setOwnShops(0); return setPending(0); }
    let stop = false;
    const read = () => api<{ pending: number; holds?: number; shops?: number }>("/part-requests/pending-count", { background: true })
      .then((r) => { if (!stop) { setPending(r.pending + (r.holds ?? 0)); setOwnShops(r.shops ?? 0); } }).catch(() => undefined);
    read();
    const id = setInterval(read, 60_000);
    return () => { stop = true; clearInterval(id); };
  }, [user, path]);

  useEffect(() => {
    const sync = () => setUser(session.user());
    sync();
    window.addEventListener("dalil-auth", sync);
    const on = () => setOnline(navigator.onLine);
    on();
    window.addEventListener("online", on);
    window.addEventListener("offline", on);
    if ("serviceWorker" in navigator && process.env.NODE_ENV === "production") {
      navigator.serviceWorker.register("/sw.js").catch(() => undefined);
    }
    return () => {
      window.removeEventListener("dalil-auth", sync);
      window.removeEventListener("online", on);
      window.removeEventListener("offline", on);
    };
  }, []);

  // « Connexion » ramène à la page que l'on quitte (l'espace magasin en particulier)
  const loginHref = path === "/" || path.startsWith("/connexion") ? "/connexion" : `/connexion?next=${encodeURIComponent(path)}`;
  // Le nom complet sert d'étiquette (lecteurs d'écran, tests) ; le libellé court s'affiche sous l'icône sur téléphone.
  const link = (href: string, icon: string, long: string, short: string, count = 0, said?: string) => {
    const page = href.split("?")[0];
    const current = path === page || (page !== "/" && path.startsWith(page)) || (href === "/" && path.startsWith("/diagnostic"));
    return (
      <Link href={href} aria-label={count ? `${long} (${said ?? t("nav.pending", { n: count })})` : long}
        aria-current={current ? "page" : undefined}>
        <span className="nav-icon">{ICONS[icon]}{count > 0 && <span className="nav-badge" aria-hidden>{count > 9 ? "9+" : count}</span>}</span>
        <span className="label-long">{long}</span>
        <span className="label-short">{short}</span>
      </Link>
    );
  };

  return (
    <header className="topbar">
      {!online && <div className="offline" role="status">{t("common.offline")}</div>}
      <div className="topbar-inner">
        <Link href="/" className="brand" aria-label={t("nav.home")} aria-busy={loading}>
          <LogoMark tone="white" spinning={loading} />
          {t("app.name")}
        </Link>
        {/* Changer de langue : le nom de l'autre langue, écrit dans cette langue */}
        <button type="button" className="lang-btn" lang={getLang() === "ar" ? "fr" : "ar"}
          onClick={() => chooseLang(getLang() === "ar" ? "fr" : "ar")}>
          {getLang() === "ar" ? "Français" : "العربية"}
        </button>
        <nav className="nav">
          {link("/", "diagnose", t("nav.diagnose"), t("nav.diagnose"))}
          {link("/pieces", "parts", t("nav.parts"), t("nav.parts.short"))}
          {user?.role === "mechanic"
            ? link("/mecanicien", "mechanic", t("nav.mechanic"), t("nav.mechanic.short"), pending)
            // Le gérant et son équipe vont à leur espace ; un client, à la liste des magasins
            : user?.role === "shop_owner" || ownShops > 0 || path.startsWith("/espace-magasin")
              ? link("/espace-magasin", "shop", t("nav.shop"), t("nav.shop.short"), pending)
              : link("/magasins", "shop", t("nav.shops"), t("nav.shops"))}
          {user?.role === "admin" && link("/admin", "admin", t("nav.admin"), t("nav.admin.short"))}
          {user
            ? link("/compte", "account", t("nav.account"), t("nav.account.short"), unseen + papers + prices + opinions,
              [unseen && t("nav.unseen", { n: unseen }), papers && t("nav.papers", { n: papers }),
               prices && t("nav.prices", { n: prices }), opinions && t("nav.opinions", { n: opinions })].filter(Boolean).map(iso).join(", "))
            : link(loginHref, "account", t("nav.login"), t("nav.login"))}
        </nav>
      </div>
    </header>
  );
}
