import type { MetadataRoute } from "next";
import { SITE } from "@/lib/site";

export default function sitemap(): MetadataRoute.Sitemap {
  return ["", "/pieces", "/magasins", "/garages", "/panne", "/occasion"].map((path) => ({ url: `${SITE}${path || "/"}` }));
}
