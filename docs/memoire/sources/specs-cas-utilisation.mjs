// Diagrammes de cas d'utilisation : vue globale puis un diagramme par acteur (positions à la main).
const A = (id, text, x, y) => ({ id, kind: "actor", text, x, y });
const U = (id, text, x, y) => ({ id, kind: "usecase", text, x, y });
const F = (title, x, y, w, h) => ({ id: `cadre-${title}`, kind: "frame", title, x, y, w, h });
const N = (id, lines, x, y, w) => ({ id, kind: "note", lines, x, y, ...(w ? { w } : {}) });
const assoc = (from, to, extra = {}) => ({ from, to, ...extra });
const gen = (from, to) => ({ from, to, head: "triangle" });
const inc = (from, to, extra = {}) => ({ from, to, dashed: true, head: "arrow", label: "«include»", ...extra });
const ext = (from, to, extra = {}) => ({ from, to, dashed: true, head: "arrow", label: "«extend»", ...extra });

// 1. Vue globale
const global = {
  name: "uc-1-vue-globale",
  font: 13,
  nodes: [
    F("DALIL", 400, -40, 820, 1060),
    A("visiteur", "Visiteur\n(automobiliste sans compte)", 200, 190),
    A("client", "Client inscrit", 200, 500),
    A("meca", "Mécanicien", 200, 780),
    A("employe", "Employé de magasin", 1390, 150),
    A("gerant", "Gérant de magasin", 1390, 430),
    A("admin", "Administrateur", 1390, 760),
    U("compte", "Créer un compte,\nse connecter", 590, 20),
    U("diag", "Obtenir un diagnostic\n(texte, voix, bruit, code OBD)", 590, 100),
    U("piece", "Chercher une pièce", 590, 175),
    U("magasins", "Trouver et comparer\nles magasins", 590, 245),
    U("contact", "Contacter un magasin\n(appel, WhatsApp, itinéraire)", 590, 325),
    U("panne", "En panne sur la route", 590, 400),
    U("voitures", "Gérer ses voitures\net leur carnet", 590, 560),
    U("demande", "Diffuser une demande\nde pièce", 590, 640),
    U("cote", "Faire mettre une pièce\nde côté", 590, 720),
    U("noter", "Noter un magasin", 590, 790),
    U("suivre", "Suivre les voitures\nde ses clients", 590, 870),
    U("occasion", "Vérifier une voiture\nd'occasion", 590, 470),
    U("avis", "Demander ou donner l'avis\nd'un mécanicien", 590, 950),
    U("repondre", "Répondre aux demandes\nde pièces", 1035, 40),
    U("catalogue", "Gérer le catalogue\n(saisie, import Excel)", 1035, 120),
    U("holds", "Traiter les pièces\nmises de côté", 1035, 200),
    U("inscrire", "Inscrire ou revendiquer\nson magasin", 1035, 300),
    U("equipe", "Gérer l'équipe\ndu magasin", 1035, 380),
    U("stats", "Consulter les statistiques,\nrépondre aux avis", 1035, 460),
    U("valider", "Valider les magasins\net les revendications", 1035, 580),
    U("importer", "Importer les magasins\n(CSV, OpenStreetMap)", 1035, 660),
    U("moderer", "Modérer les avis\net les signalements", 1035, 740),
    U("indic", "Suivre les indicateurs\net la sécurité", 1035, 820),
  ],
  edges: [
    gen("client", "visiteur"), gen("meca", "client"), gen("gerant", "employe"),
    ...["compte", "diag", "piece", "magasins", "contact", "panne"].map((u) => assoc("visiteur", u)),
    ...["voitures", "demande", "cote", "noter"].map((u) => assoc("client", u)),
    assoc("meca", "suivre"), assoc("visiteur", "occasion"), assoc("client", "avis"), assoc("meca", "avis"),
    ...["repondre", "catalogue", "holds"].map((u) => assoc("employe", u)),
    ...["inscrire", "equipe", "stats"].map((u) => assoc("gerant", u)),
    ...["valider", "importer", "moderer", "indic"].map((u) => assoc("admin", u)),
  ],
};

// 2. Automobiliste : diagnostic et recherche de pièce
const automobiliste = {
  name: "uc-2-automobiliste-diagnostic",
  font: 13,
  nodes: [
    F("DALIL : diagnostic et recherche de pièce", 260, -10, 790, 1050),
    A("visiteur", "Automobiliste\n(visiteur ou client)", 100, 430),
    A("magasin", "Magasin", 1180, 720),
    U("diag", "Obtenir un diagnostic", 450, 200),
    U("vehicule", "Choisir son véhicule\n(marque, modèle, année)", 850, 50),
    U("dicter", "Dicter la panne", 850, 130),
    U("bruit", "Faire écouter le bruit\ndu moteur", 850, 205),
    U("obd", "Saisir un code OBD", 850, 280),
    U("voyants", "Indiquer les voyants\nallumés", 850, 355),
    U("questions", "Répondre aux questions\nou ajouter un détail", 850, 440),
    U("trouver", "Trouver les magasins\nqui ont la pièce", 450, 480),
    U("position", "Donner sa position\n(du plus près au plus loin)", 850, 560),
    U("prix", "Comparer les prix", 850, 640),
    U("chercher", "Chercher une pièce\n(nom ou référence)", 450, 600),
    U("contact", "Contacter le magasin\n(appel, WhatsApp, itinéraire)", 450, 720),
    U("trouvee", "Dire si la pièce\na été trouvée", 850, 820),
    U("panne", "En panne sur la route\n(sécurité, dépanneurs)", 450, 850),
    U("occasion", "Vérifier une voiture\nd'occasion avant d'acheter", 450, 960),
    U("ecouter", "Écouter le résultat\nà voix haute", 450, 60),
    U("avis", "Demander l'avis\nd'un mécanicien (client)", 655, 45),
  ],
  edges: [
    assoc("visiteur", "diag"), assoc("visiteur", "trouver"), assoc("visiteur", "chercher"), assoc("visiteur", "contact"),
    assoc("visiteur", "panne"), assoc("contact", "magasin"),
    inc("diag", "vehicule"),
    ext("dicter", "diag"), ext("bruit", "diag"), ext("obd", "diag"), ext("voyants", "diag"),
    ext("questions", "diag"),
    ext("trouver", "diag", { labelOff: [95, 0], label: "«extend» (après le résultat)" }),
    inc("chercher", "trouver", { labelOff: [40, 0] }),
    ext("position", "trouver"), ext("prix", "trouver"),
    ext("trouvee", "contact"),
    assoc("visiteur", "occasion"), ext("ecouter", "diag"), ext("avis", "diag"),
  ],
};

// 3. Client inscrit : voitures et services du compte
const client = {
  name: "uc-3-client-compte",
  font: 13,
  nodes: [
    F("DALIL : compte client", 220, -20, 870, 960),
    A("client", "Client inscrit", 100, 440),
    A("acheteur", "Acheteur\nde la voiture", 1220, 480),
    A("magasin", "Magasin", 1220, 650),
    A("push", "Service de\nnotifications", 1220, 870),
    U("voitures", "Gérer ses voitures\n(matricule unique)", 366, 60),
    U("carnet", "Tenir le carnet\nd'entretien", 439, 140),
    U("papiers", "Suivre les papiers\n(contrôle technique, assurance)", 495, 220),
    U("pleins", "Noter les pleins", 534, 300),
    U("son", "Contrôler le son\ndu moteur", 555, 380),
    U("transfert", "Transmettre le carnet\nà la revente", 558, 480),
    U("demande", "Diffuser une demande\nde pièce", 537, 570),
    U("cote", "Faire mettre une pièce\nde côté", 501, 650),
    U("noter", "Noter un magasin\net donner un avis", 447, 730),
    U("prixsuivi", "Suivre le prix d'une pièce", 386, 800),
    U("notif", "Recevoir des notifications\n(rappels, saisons, réponses, prix)", 300, 880),
    U("pdf", "Enregistrer le carnet\nen PDF", 900, 50),
    U("bilan", "Voir le bilan\ndes dépenses", 900, 140),
    U("conso", "Alerte de consommation\nanormale", 920, 300),
    U("photo", "Joindre une photo\nde la pièce", 920, 520),
    N("note", ["Tous ces cas incluent", "« S'authentifier »", "(compte avec mot de passe)."], 920, 410),
  ],
  edges: [
    ...["voitures", "carnet", "papiers", "pleins", "son", "transfert", "demande", "cote", "noter", "prixsuivi", "notif"]
      .map((u) => assoc("client", u)),
    assoc("transfert", "acheteur"), assoc("demande", "magasin"), assoc("cote", "magasin"), assoc("notif", "push"),
    ext("pdf", "carnet"), ext("bilan", "carnet"), ext("conso", "pleins"), ext("photo", "demande"),
  ],
};

// 4. Magasin : gérant et employés
const magasin = {
  name: "uc-4-magasin",
  font: 13,
  nodes: [
    F("DALIL : espace magasin", 250, -20, 800, 960),
    A("employe", "Employé de magasin", 100, 220),
    A("gerant", "Gérant de magasin", 100, 640),
    A("client", "Client", 1190, 220),
    A("admin", "Administrateur", 1190, 520),
    U("repondre", "Répondre à une demande\n(disponible, prix)", 450, 60),
    U("produit", "Ajouter un produit", 450, 140),
    U("import", "Importer le catalogue\n(modèle Excel)", 450, 220),
    U("confirmer", "Confirmer prix et stock", 450, 300),
    U("holds", "Traiter une pièce\nmise de côté", 450, 380),
    U("inscrire", "Inscrire son magasin", 450, 480),
    U("revendiquer", "Revendiquer une fiche\nexistante", 450, 560),
    U("equipe", "Gérer l'équipe\n(ajouter, accès, suspendre)", 450, 640),
    U("stats", "Consulter les statistiques", 450, 720),
    U("avis", "Répondre à un avis,\nle signaler", 450, 800),
    U("fiche", "Modifier la fiche\n(horaires, fermeture)", 450, 880),
    U("photo", "Prendre une photo\ndu produit", 860, 230),
    U("position", "Placer le magasin\nsur la carte", 860, 430),
    U("semaine", "Recevoir le récapitulatif\nde la semaine", 860, 760),
    N("note", ["Le gérant règle les accès de chaque", "employé : demandes, prix, produits,", "suppression, statistiques, fiche."], 860, 640),
  ],
  edges: [
    gen("gerant", "employe"),
    ...["repondre", "produit", "import", "confirmer", "holds"].map((u) => assoc("employe", u)),
    ...["inscrire", "revendiquer", "equipe", "stats", "avis", "fiche"].map((u) => assoc("gerant", u)),
    assoc("repondre", "client"), assoc("holds", "client"), assoc("inscrire", "admin"), assoc("revendiquer", "admin"),
    ext("photo", "produit"), inc("inscrire", "position"), ext("semaine", "stats"),
  ],
};

// 5. Mécanicien
const mecanicien = {
  name: "uc-5-mecanicien",
  font: 13,
  nodes: [
    F("DALIL : compte mécanicien", 250, -20, 780, 740),
    A("client", "Client inscrit", 100, 70),
    A("meca", "Mécanicien", 100, 330),
    A("magasin", "Magasin", 1160, 300),
    U("suivre", "Suivre la voiture d'un client\n(matricule, prénom seulement)", 450, 300),
    U("diag", "Lancer un diagnostic\npour cette voiture", 850, 60),
    U("demande", "Demander une pièce\npour cette voiture", 850, 190),
    U("histo", "Consulter l'historique\nde la voiture", 850, 420),
    U("relancer", "Relancer une recherche\nen un clic", 850, 530),
    U("clore", "Clore le dossier", 450, 440),
    U("garage", "Présenter son garage\n(spécialités)", 450, 540),
    U("diagbase", "Toutes les fonctions\ndu client", 450, 60),
    U("avis", "Donner son avis sur le\ndiagnostic d'un automobiliste", 450, 650),
  ],
  edges: [
    gen("meca", "client"), assoc("client", "diagbase"),
    assoc("meca", "suivre"), assoc("meca", "clore"), assoc("meca", "garage"), assoc("meca", "avis"),
    ext("diag", "suivre"), ext("demande", "suivre"), ext("histo", "suivre"), ext("relancer", "histo"),
    assoc("demande", "magasin", { label: "voit le nom du garage" }),
  ],
};

// 6. Administrateur
const admin = {
  name: "uc-6-administrateur",
  font: 13,
  nodes: [
    F("DALIL : administration", 220, -20, 830, 900),
    A("admin", "Administrateur", 100, 420),
    A("osm", "OpenStreetMap\n(Overpass, Nominatim)", 1190, 300),
    U("terrain", "Saisir un magasin\nsur le terrain", 376, 50),
    U("importcsv", "Importer des magasins\n(CSV, liste de visite)", 447, 130),
    U("osmimport", "Importer les lieux\nOpenStreetMap en brouillons", 506, 220),
    U("valider", "Valider ou rejeter\nun magasin", 544, 310),
    U("claims", "Traiter une revendication\n(appel au magasin)", 559, 390),
    U("fusion", "Fusionner des doublons", 557, 465),
    U("refs", "Importer des références\nde pièces", 541, 540),
    U("avis", "Masquer ou rétablir\nun avis", 509, 615),
    U("plaque", "Traiter un signalement\nde matricule", 462, 690),
    U("indic", "Consulter les indicateurs\net les fiches anciennes", 395, 770),
    U("secu", "Consulter les journaux\n(actions, sécurité)", 312, 850),
    U("mdp", "Réinitialiser le mot\nde passe d'un compte", 860, 850),
    N("note", ["Tous ces cas incluent « S'authentifier »", "avec la double authentification", "(obligatoire en production)."], 860, 560),
  ],
  edges: [
    ...["terrain", "importcsv", "osmimport", "valider", "claims", "fusion", "refs", "avis", "plaque", "indic", "secu"]
      .map((u) => assoc("admin", u)),
    assoc("osmimport", "osm"),
    ext("mdp", "secu", { label: "«extend» (compte bloqué)" }),
  ],
};

export const diagrammes = [global, automobiliste, client, magasin, mecanicien, admin];
