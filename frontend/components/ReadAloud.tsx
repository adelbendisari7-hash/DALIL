"use client";
// Lecture à voix haute du résultat (05/12/2026), pour ceux qui lisent peu ou ont les mains prises. Voix du téléphone
// (synthèse vocale du navigateur) : gratuite, rien n'est envoyé à DALIL. Le bouton n'apparaît que si le téléphone a
// une voix dans la langue de l'interface (beaucoup n'ont pas de voix arabe).
import { useEffect, useState } from "react";
import { getLang, t } from "@/lib/i18n";

function pickVoice(lang: "fr" | "ar"): SpeechSynthesisVoice | null {
  const voices = window.speechSynthesis.getVoices();
  const same = voices.filter((v) => v.lang.toLowerCase().startsWith(lang));
  // Préférences : arabe d'Algérie ou du Maghreb, puis toute voix arabe ; français de France, puis tout français
  const order = lang === "ar" ? ["ar-dz", "ar-ma", "ar-tn", "ar-sa"] : ["fr-fr"];
  for (const tag of order) {
    const v = same.find((x) => x.lang.toLowerCase().replace("_", "-") === tag);
    if (v) return v;
  }
  return same[0] ?? null;
}

export default function ReadAloud({ text }: { text: string }) {
  const [voice, setVoice] = useState<SpeechSynthesisVoice | null>(null);
  const [speaking, setSpeaking] = useState(false);

  useEffect(() => {
    if (typeof window === "undefined" || !("speechSynthesis" in window)) return;
    const lang = getLang();
    const load = () => setVoice(pickVoice(lang));
    load();
    window.speechSynthesis.addEventListener?.("voiceschanged", load);
    return () => {
      window.speechSynthesis.removeEventListener?.("voiceschanged", load);
      window.speechSynthesis.cancel();
    };
  }, []);

  // Le texte change (questions répondues, affinage) : la lecture en cours s'arrête
  useEffect(() => {
    if (speaking) { window.speechSynthesis.cancel(); setSpeaking(false); }
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [text]);

  if (!voice || !text.trim()) return null;

  function toggle() {
    const synth = window.speechSynthesis;
    if (speaking) {
      synth.cancel();
      setSpeaking(false);
      return;
    }
    synth.cancel();
    const u = new SpeechSynthesisUtterance(text);
    u.voice = voice;
    u.lang = voice!.lang;
    u.rate = 0.95;
    u.onend = () => setSpeaking(false);
    u.onerror = () => setSpeaking(false);
    setSpeaking(true);
    synth.speak(u);
  }

  return (
    <button type="button" className="btn btn-ghost read-aloud" aria-pressed={speaking} onClick={toggle}>
      <span className="read-aloud-icon" aria-hidden>{speaking ? "■" : "▶"}</span>
      {speaking ? t("read.stop") : t("read.listen")}
    </button>
  );
}
