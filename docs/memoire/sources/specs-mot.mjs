// MOT (modèle organisationnel des traitements) : une colonne par poste de travail, le temps de haut en bas.
// Chaque opération porte sa nature : conversationnelle (l'utilisateur et DALIL ensemble), automatique (DALIL seul)
// ou manuelle (hors de l'application). Les détails viennent du code (routers/shops.py, holds.py, diagnosis/pipeline.py).
const W = 340, T = 170;
const NATURE = { C: "Conversationnel", A: "Automatique", M: "Manuel" };
const FILL = { C: "#eef4fb", A: "#e6f3e8", M: "#ffffff" };

function mot(name, postes, hauteur, ops, liens, moments) {
  const cx = (i) => T + i * W + W / 2;
  const nodes = [
    { id: "l-moment", kind: "lane", title: "Moment", x: 0, y: 0, w: T, h: hauteur },
    ...postes.map((p, i) => ({ id: `l-${i}`, kind: "lane", title: p, x: T + i * W, y: 0, w: W, h: hauteur })),
    ...moments.map(([y, t], k) => ({ id: `m-${k}`, kind: "label", text: t, x: T / 2, y, anchor: "middle", size: 12 })),
    ...ops.map(([id, poste, y, titre, lignes, nature]) => nature === "E"
      ? { id, kind: "event", title: titre, lines: lignes, x: cx(poste), y }
      : { id, kind: "op", title: titre, lines: [...lignes, `/[${NATURE[nature]}]`], x: cx(poste), y, w: 290, fill: FILL[nature] }),
  ];
  const edges = liens.map(([from, to, extra]) => ({ from, to, head: "arrowF", ...(extra || {}) }));
  return { name, font: 12, route: false, nodes, edges };
}

const diagnostic = mot("mot-1-diagnostic-et-recherche",
  ["Automobiliste (téléphone)", "DALIL (serveur)", "Magasin"], 1170,
  [
    ["e1", 0, 80, "Panne constatée", [], "E"],
    ["o1", 0, 185, "Décrire la panne", ["véhicule ; texte, voix ou bruit ;", "code OBD, voyants"], "C"],
    ["o2", 1, 320, "Analyser la description", ["normalisation, recherche, classifieur,", "règles de sûreté → 1 à 3 causes"], "A"],
    ["o3", 0, 450, "Répondre aux questions", ["quand deux causes sont proches"], "C"],
    ["o4", 0, 590, "Choisir la pièce", ["parmi les causes proposées"], "C"],
    ["o5", 1, 700, "Classer les magasins", ["catalogue, marque, famille,", "distance, fiabilité, avis"], "A"],
    ["o6", 0, 820, "Contacter un magasin", ["appel, WhatsApp ou itinéraire", "(contact enregistré)"], "C"],
    ["o7", 2, 820, "Renseigner le client", ["au téléphone ou au comptoir"], "M"],
    ["o8", 0, 960, "Dire si la pièce a été trouvée", ["oui, ou « c'était telle pièce »"], "C"],
    ["o9", 1, 1080, "Mettre à jour la fiabilité", ["compté une fois par client", "et par jour"], "A"],
  ],
  [["e1", "o1"], ["o1", "o2"], ["o2", "o3", { fromOff: [-80, 0], via: [[600, 450]], label: "doute", labelAt: 0.35 }],
    ["o3", "o2", { fromOff: [90, 0], toOff: [-110, 0], label: "affiner" }],
    ["o2", "o4", { fromOff: [80, 0], via: [[760, 590]], label: "résultat", labelAt: 0.3 }],
    ["o4", "o5"], ["o5", "o6", { label: "liste classée" }], ["o6", "o7"], ["o6", "o8"], ["o8", "o9"]],
  [[185, "Jour J,\nquelques secondes"], [700, "moins d'une\nseconde"], [960, "plus tard"]]);

const inscription = mot("mot-2-inscription-magasin",
  ["Gérant du magasin", "DALIL (serveur)", "Administrateur"], 1110,
  [
    ["e1", 0, 80, "Le magasin veut être trouvé", [], "E"],
    ["o1", 0, 185, "Créer son compte", ["téléphone, mot de passe,", "wilaya et commune"], "C"],
    ["o2", 0, 320, "Inscrire le magasin", ["position, horaires, marques, familles ;", "ou revendiquer une fiche existante"], "C"],
    ["o3", 1, 450, "Contrôler l'inscription", ["doublons proches, fiches à revendiquer", "→ fiche en attente de vérification"], "A"],
    ["o4", 2, 590, "Vérifier le magasin", ["appel au magasin", "→ valider, ou rejeter avec un motif"], "M"],
    ["o5", 1, 730, "Publier la fiche", ["statut « vérifié » : recommandable ;", "action notée au journal"], "A"],
    ["o6", 0, 590, "Corriger la fiche", ["selon le motif du rejet"], "C"],
    ["o7", 0, 880, "Remplir le catalogue", ["saisie rapide ou import Excel ;", "ajouter des employés"], "C"],
    ["o8", 1, 1010, "Mettre le catalogue en ligne", ["produits visibles sur la fiche ;", "historique des prix"], "A"],
  ],
  [["e1", "o1"], ["o1", "o2"], ["o2", "o3"], ["o3", "o4"], ["o4", "o5", { label: "validé" }],
    ["o4", "o6", { label: "rejeté", labelAt: 0.5 }],
    ["o6", "o3", { fromOff: [100, 0], label: "renvoyée" }],
    ["o5", "o7", { label: "fiche publique" }], ["o7", "o8"]],
  [[185, "Jour J\n(moins de 3 min)"], [590, "après l'appel\nde vérification"], [880, "ensuite"]]);

const demande = mot("mot-3-demande-de-piece",
  ["Client", "DALIL (serveur)", "Magasins\n(gérant, employés)"], 860,
  [
    ["e1", 0, 80, "Pièce introuvable", [], "E"],
    ["o1", 0, 185, "Diffuser une demande", ["pièce, véhicule,", "photo facultative"], "C"],
    ["o2", 1, 320, "Choisir les magasins", ["vérifiés, avec un gérant, qui vendent", "la famille et la marque → notification"], "A"],
    ["o3", 2, 460, "Répondre à la demande", ["disponible ou non, prix"], "C"],
    ["o4", 1, 600, "Enregistrer la réponse", ["le magasin a vraiment la pièce", "(« observé ») ; client prévenu"], "A"],
    ["o5", 0, 760, "Lire les réponses", ["puis contacter le magasin ou", "faire mettre la pièce de côté"], "C"],
  ],
  [["e1", "o1"], ["o1", "o2"], ["o2", "o3", { label: "demande reçue" }], ["o3", "o4"], ["o4", "o5", { label: "réponse" }]],
  [[185, "Jour J"], [460, "dès que le magasin\nlit la demande"]]);

const cote = mot("mot-4-piece-mise-de-cote",
  ["Client", "DALIL (serveur)", "Magasin"], 1110,
  [
    ["e1", 0, 80, "Pièce repérée au catalogue", [], "E"],
    ["o1", 0, 185, "Demander de la mettre de côté", ["de 1 à 48 heures ;", "3 demandes en cours au plus"], "C"],
    ["o2", 1, 320, "Créer la mise de côté", ["code de retrait à 4 chiffres ;", "magasin prévenu (prénom seul)"], "A"],
    ["o3", 2, 450, "Confirmer ou refuser", [], "C"],
    ["o4", 1, 580, "Prévenir le client", ["confirmée ou refusée"], "A"],
    ["o5", 0, 710, "Retirer la pièce", ["donne le code au comptoir"], "M"],
    ["o6", 2, 840, "Noter le retrait", ["« retirée » ou « pas venu »"], "C"],
    ["o7", 1, 1010, "Clore la mise de côté", ["expirée d'office après l'heure", "si rien n'est noté"], "A"],
  ],
  [["e1", "o1"], ["o1", "o2"], ["o2", "o3"], ["o3", "o4"], ["o4", "o5", { label: "confirmée" }], ["o5", "o6"], ["o6", "o7"]],
  [[185, "Jour J"], [450, "dès que le magasin\nlit la demande"], [710, "avant l'heure\nlimite"], [1010, "à l'heure limite"]]);

const avis = mot("mot-5-deuxieme-avis",
  ["Automobiliste (client)", "DALIL (serveur)", "Mécanicien"], 1000,
  [
    ["e1", 0, 80, "Diagnostic obtenu", ["avec un compte"], "E"],
    ["o1", 0, 185, "Demander l'avis d'un mécanicien", ["question facultative ;", "3 demandes en attente au plus"], "C"],
    ["o2", 1, 320, "Adresser la demande", ["mécaniciens de la wilaya, garage", "vérifié ; ni nom ni numéro du client"], "A"],
    ["o3", 2, 450, "Lire le cas et répondre", ["confirmer, autre cause ou pièce,", "ou « il faut voir la voiture »"], "C"],
    ["o4", 1, 590, "Enregistrer l'avis", ["le premier qui répond l'emporte ;", "client prévenu"], "A"],
    ["o5", 0, 720, "Lire l'avis", ["et le garage du mécanicien", "s'il est vérifié"], "C"],
    ["o6", 1, 870, "Proposer un exemple d'entraînement", ["relu par l'équipe avant usage"], "A"],
  ],
  [["e1", "o1"], ["o1", "o2"], ["o2", "o3", { label: "notification" }], ["o3", "o4"], ["o4", "o5"], ["o4", "o6"]],
  [[185, "Jour J"], [450, "dès lecture ;\ntoutes les wilayas\naprès 24 h"], [870, "export\n(app.export_retours)"]]);

export const diagrammes = [diagnostic, inscription, demande, cote, avis];
