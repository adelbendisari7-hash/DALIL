import type { Metadata } from "next";
import { cookies } from "next/headers";
import { isLang, LANG_COOKIE, tIn } from "@/lib/i18n";

/** Titre de l'onglet d'une page, dans la langue de l'interface (« Chercher une pièce · DALIL »). */
export const titled = (key: string) => async (): Promise<Metadata> => {
  const c = (await cookies()).get(LANG_COOKIE)?.value;
  return { title: tIn(isLang(c) ? c : "fr", key).replace(/\s*:\s*$/, "") };
};
