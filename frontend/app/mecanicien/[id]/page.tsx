"use client";
// Une voiture de client (compte mécanicien, 05/12/2026) : ce qu'elle a, diagnostiquer, chercher une pièce pour ce
// modèle, et son historique (diagnostics et demandes de pièces avec les réponses des magasins), relancé en un clic.
import Link from "next/link";
import { useParams, useRouter } from "next/navigation";
import { useCallback, useEffect, useState } from "react";
import Loading from "@/components/Logo";
import { api, ApiError } from "@/lib/api";
import { fmtDA, locale, t } from "@/lib/i18n";
import { jobStore, jobTitle, type JobDetail } from "@/lib/mechanic";

const day = (iso: string) => new Date(iso).toLocaleDateString(locale(), { day: "numeric", month: "short", year: "numeric" });

export default function JobPage() {
  const { id } = useParams<{ id: string }>();
  const router = useRouter();
  const [job, setJob] = useState<JobDetail | null>(null);
  const [error, setError] = useState("");
  const [problem, setProblem] = useState("");

  const load = useCallback(() => {
    api<JobDetail>(`/mechanic/jobs/${id}`).then((j) => { setJob(j); setProblem(j.problem ?? ""); })
      .catch((e) => setError(e instanceof ApiError && e.status === 404 ? t("mechanic.notFound") : t("common.error")));
  }, [id]);
  useEffect(load, [load]);

  if (error) return <p className="err">{error}</p>;
  if (!job) return <Loading />;
  const title = jobTitle(job) || t("mechanic.car");

  function activate() {
    jobStore.set({ id: job!.id, title, variantId: job!.variant_id });
  }
  async function patch(json: Record<string, unknown>) {
    await api(`/mechanic/jobs/${id}`, { method: "PATCH", json }).catch(() => undefined);
    load();
  }
  async function remove() {
    if (!window.confirm(t("mechanic.delete.confirm"))) return;
    await api(`/mechanic/jobs/${id}`, { method: "DELETE" }).catch(() => undefined);
    router.push("/mecanicien");
  }

  return (
    <article>
      <p><Link href="/mecanicien">{t("mechanic.back")}</Link></p>
      <h1>{title}</h1>
      <p className={`open-pill ${job.status === "open" ? "is-open" : ""}`}>{t(`mechanic.state.${job.status}`)}</p>
      <div className="actions">
        <Link className="btn btn-primary" href={`/?job=${job.id}`} onClick={activate}>{t("mechanic.diagnose")}</Link>
        <Link className="btn" href={`/pieces${job.variant_id ? `?variant=${job.variant_id}` : ""}`} onClick={activate}>{t("mechanic.parts")}</Link>
      </div>

      <form className="card" onSubmit={(e) => { e.preventDefault(); patch({ problem: problem.trim() || null }); }}>
        <label htmlFor="job-problem">{t("mechanic.problem")}</label>
        <textarea id="job-problem" rows={2} maxLength={500} value={problem} onChange={(e) => setProblem(e.target.value)} />
        <div className="actions">
          <button className="btn btn-ghost">{t("mechanic.save")}</button>
          <button type="button" className="btn btn-ghost" onClick={() => patch({ status: job.status === "open" ? "done" : "open" })}>
            {job.status === "open" ? t("mechanic.markDone") : t("mechanic.reopen")}
          </button>
        </div>
      </form>

      <h2 className="section">{t("mechanic.history")}</h2>
      {job.history.diagnoses.length === 0 && job.history.requests.length === 0 && <p className="help">{t("mechanic.history.empty")}</p>}
      {job.history.diagnoses.length > 0 && (
        <>
          <h3>{t("mechanic.history.diagnoses")}</h3>
          <ul className="list">
            {job.history.diagnoses.map((d) => (
              <li key={d.id}>
                <Link href={`/diagnostic/${d.id}`} className="job-row">
                  <strong>{d.cause ?? t("mechanic.history.noCause")}</strong>
                  <span className="meta">{day(d.date)}{d.text ? ` · « ${d.text} »` : ""}</span>
                </Link>
              </li>
            ))}
          </ul>
        </>
      )}
      {job.history.requests.length > 0 && (
        <>
          <h3>{t("mechanic.history.requests")}</h3>
          <ul className="list">
            {job.history.requests.map((r) => (
              <li key={r.id} className="job-row">
                <strong>{r.part}</strong>
                <span className="meta">{day(r.date)} · {r.answers.length ? r.answers.map((a) =>
                  `${a.shop} : ${a.available ? (a.price ? fmtDA(a.price) : t("mechanic.answer.yes")) : t("mechanic.answer.no")}`).join(" ; ")
                  : t("mechanic.answer.none")}</span>
                <Link href={`/magasins?category=${r.category_id}${job.variant_id ? `&variant=${job.variant_id}` : ""}`} onClick={activate}>
                  {t("mechanic.again")}
                </Link>
              </li>
            ))}
          </ul>
        </>
      )}
      <div className="actions section"><button type="button" className="btn btn-danger" onClick={remove}>{t("mechanic.delete")}</button></div>
    </article>
  );
}
