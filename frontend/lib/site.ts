// Adresse publique du site (aperçus de liens, plan du site) : NEXT_PUBLIC_SITE_URL, sinon celle de Vercel, sinon le poste
export const SITE = process.env.NEXT_PUBLIC_SITE_URL
  || (process.env.VERCEL_PROJECT_PRODUCTION_URL ? `https://${process.env.VERCEL_PROJECT_PRODUCTION_URL}` : "http://localhost:3000");
