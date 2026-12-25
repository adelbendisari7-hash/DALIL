import type { MetadataRoute } from "next";
import { SITE } from "@/lib/site";

/** Moteurs de recherche : les pages publiques seulement ; jamais un compte, un diagnostic ni l'API. */
export default function robots(): MetadataRoute.Robots {
  return {
    rules: { userAgent: "*", allow: "/",
      disallow: ["/api/", "/admin", "/compte", "/connexion", "/demandes", "/diagnostic/", "/espace-magasin", "/mecanicien"] },
    sitemap: `${SITE}/sitemap.xml`,
  };
}
