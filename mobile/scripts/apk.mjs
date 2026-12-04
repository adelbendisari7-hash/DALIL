// Construit l'APK de DALIL (rejouable) :
//   cd mobile && npm run apk                                   -> version d'essai (adresse demandée au lancement)
//   DALIL_APP_URL=https://adresse-fixe npm run apk             -> version qui ouvre toujours cette adresse
// Outils attendus (installés sans droits d'administrateur) : Java 21 et SDK Android dans %USERPROFILE%\Android,
// ou JAVA_HOME et ANDROID_HOME déjà définis. Sortie : mobile/DALIL-essai.apk ou mobile/DALIL.apk.
import { execSync } from "node:child_process";
import { copyFileSync, existsSync, readdirSync, writeFileSync } from "node:fs";
import { homedir } from "node:os";
import { resolve } from "node:path";

const ROOT = resolve(import.meta.dirname, "..");
const TOOLS = resolve(homedir(), "Android");
const env = { ...process.env };
if (!env.JAVA_HOME && existsSync(TOOLS)) {
  const jdk = readdirSync(TOOLS).find((n) => n.startsWith("jdk-21"));
  if (jdk) env.JAVA_HOME = resolve(TOOLS, jdk);
}
env.ANDROID_HOME ||= resolve(TOOLS, "Sdk");
if (!env.JAVA_HOME || !existsSync(env.ANDROID_HOME)) {
  console.error("Java 21 ou le SDK Android introuvable : voir mobile/README.md (« Outils »).");
  process.exit(1);
}
// Gradle lit l'emplacement du SDK dans local.properties (fichier propre au PC, hors git)
writeFileSync(resolve(ROOT, "android/local.properties"), `sdk.dir=${env.ANDROID_HOME.replaceAll("\\", "/")}\n`);

const run = (cmd, cwd = ROOT) => execSync(cmd, { cwd, env, stdio: "inherit" });
run("npx cap sync android");
const ANDROID = resolve(ROOT, "android");
run(process.platform === "win32" ? `"${resolve(ANDROID, "gradlew.bat")}" assembleDebug` : "./gradlew assembleDebug", ANDROID);

const out = resolve(ROOT, env.DALIL_APP_URL ? "DALIL.apk" : "DALIL-essai.apk");
copyFileSync(resolve(ROOT, "android/app/build/outputs/apk/debug/app-debug.apk"), out);
console.log(`\nAPK prêt : ${out}`);
