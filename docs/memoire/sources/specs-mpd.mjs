// MPD : tables PostgreSQL réelles (types, clés primaires et étrangères, NN = NOT NULL), un diagramme par domaine.
// Pattes de corbeau : côté table fille « zéro ou plusieurs », côté table mère « un » (ou « zéro ou un » si la clé peut être vide).
import { DOMAINES } from "./specs-classes.mjs";
import { liens, tableMpd } from "./outils.mjs";

export const diagrammes = DOMAINES.map((d) => {
  const ids = d.colonnes.flat();
  return {
    name: `mpd-${d.suffixe}`,
    font: 12,
    gapX: 120,
    gapY: 46,
    columns: d.colonnes,
    nodes: ids.map((id) => tableMpd(id, { court: d.courts.includes(id) })),
    edges: liens(ids, "mpd", { courts: d.courts }),
  };
});
