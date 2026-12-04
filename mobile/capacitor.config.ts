import type { CapacitorConfig } from "@capacitor/cli";

// Application DALIL : le site emballé (Android aujourd'hui, iPhone ensuite).
// - Version commerciale : DALIL_APP_URL=https://adresse-fixe npm run apk -> l'application ouvre toujours cette adresse.
// - Version d'essai (sans DALIL_APP_URL) : l'application demande l'adresse au premier lancement (tunnel
//   Cloudflare de DALIL-EN-LIGNE.bat, qui change à chaque fois) et la garde ; un seul APK sert à tous les essais.
const url = process.env.DALIL_APP_URL?.replace(/\/+$/, "");

const config: CapacitorConfig = {
  // Identifiant définitif sur le Play Store et l'App Store : ne plus le changer après la première publication.
  appId: "dz.dalil.app",
  appName: "DALIL",
  webDir: "www",
  // Le site reconnaît l'application (par exemple pour ne pas proposer « Installer DALIL » dedans).
  appendUserAgent: "DALIL-App",
  backgroundColor: "#1F3B5C",
  server: url
    ? { url, errorPath: "erreur.html", cleartext: url.startsWith("http://") }
    // Version d'essai : toute adresse permise, http compris (adresse Wi-Fi du PC, émulateur : http://10.0.2.2:3000)
    : { androidScheme: "https", errorPath: "erreur.html", allowNavigation: ["*"], cleartext: true },
  android: {
    // Version d'essai seulement : autorise une adresse http (Wi-Fi du PC). La version commerciale reste en https.
    allowMixedContent: !url,
  },
};

export default config;
