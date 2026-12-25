/** Prix tapé comme on l'écrit : « 3 500 », « 3500 DA », « 3.500 », « 2.500,00 ». Un point ou une virgule suivis de trois
 * chiffres séparent les milliers (même règle que l'import Excel, services/imports.py). `null` : champ vide ;
 * `undefined` : illisible. */
export function parsePrice(raw: string): number | null | undefined {
  const s = raw.replace(/\s*(da|dzd|dinars?|د\.?\s?ج\.?)\s*$/i, "").replace(/[\s'’]/g, "");
  if (!s) return null;
  const m = /^(\d[\d.,]*?)(?:[.,](\d{1,2}))?$/.exec(s);
  if (!m || !/^(\d+|\d{1,3}([.,]\d{3})+)$/.test(m[1])) return undefined;
  const n = Number(`${m[1].replace(/[.,]/g, "")}.${m[2] ?? "0"}`);
  return n <= 100_000_000 ? n : undefined;
}
