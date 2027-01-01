"""Scripts du nouveau modèle français : consigne du professeur, anonymisation, fusion des avis, jeu de l'élève."""
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
for d in ("ml", "ml/kaggle", "data"):
    sys.path.insert(0, str(ROOT / d))

import joblib  # noqa: E402
import pytest  # noqa: E402

import assembler_melange as M  # noqa: E402
import preparer_anglais as A  # noqa: E402
import preparer_discussions as D  # noqa: E402
import preparer_eleve as P  # noqa: E402
import professeur as T  # noqa: E402
from app.services.diagnosis import classifier as C  # noqa: E402

FAMILLES = json.loads((ROOT / "data" / "seed" / "part_categories.json").read_text(encoding="utf-8"))["families"]
PIECES = [{"slug": c["slug"], "nom": c["name_fr"]} for f in FAMILLES for c in f["children"]]
CODES = {p["slug"] for p in PIECES}


def avis(piece, etat="confirmee", possibles=()):
    return {"etat": etat, "piece": piece, "possibles": list(possibles), "symptomes": "Ma voiture broute."}


def test_consigne_ne_cite_que_des_pieces_de_la_liste():
    import re
    texte = T.consignes(PIECES)
    assert all(f"{p['slug']} = {p['nom']}" in texte for p in PIECES)
    regles = texte.split("Règles :")[1].split("Liste des pièces")[0]
    cites = set(re.findall(r'"([a-z-]+)"', regles)) - {"probable", "autre"}
    assert cites and cites <= CODES
    champs = T.schema(PIECES)
    assert champs["required"] == ["preuve", "etat", "piece", "autre", "possibles", "symptomes"]
    assert set(champs["properties"]["piece"]["enum"]) == CODES | {"autre", "aucune"}


def test_plaques_et_chassis_masques():
    t = D.masquer("Clio 1234 AB 13, puis AB-123-CD, châssis VF1BB0A0F12345678 ; moteur 1900 TDI 90")
    assert "1234 AB 13" not in t and "AB-123-CD" not in t and "VF1BB0A0F12345678" not in t
    assert "1900 TDI 90" in t


def test_discussion_garde_le_retour_de_l_auteur():
    suite = [("RÉPONSE", "x" * 340)] * 40 + [("AUTEUR", "Résolu : c'était l'alternateur.")]
    t = D.discussion("Clio", "La batterie se vide.", suite)
    assert len(t) < D.MAX_TOTAL + 300 and "c'était l'alternateur" in t and t.startswith("VÉHICULE : Clio")


def test_reponse_souple_et_accord_des_professeurs():
    c = P.cible("batterie", ["batterie", "alternateur", "demarreur"])
    assert abs(sum(c.values()) - 1) < 1e-6 and max(c, key=c.get) == "batterie" and c["alternateur"] > c["demarreur"]
    seul, deux = P.fusionner([avis("batterie")]), P.fusionner([avis("batterie"), avis("batterie", "probable")])
    assert deux["poids"] > seul["poids"]
    contraires = P.fusionner([avis("batterie"), avis("alternateur")])
    assert contraires["cible"] == {"batterie": 0.5, "alternateur": 0.5} and contraires["poids"] < seul["poids"]
    assert P.fusionner([avis("aucune", "inconnue"), {"etat": "illisible"}]) is None


def test_fusion_quand_un_juge_n_avait_pas_la_piece_dans_sa_liste():
    """Les premières lectures n'avaient pas les 24 pièces ajoutées : leur « autre » ou leur pièce voisine ne compte pas contre
    un juge qui avait la liste complète."""
    f = P.fusionner([{**avis("autre"), "ancienne": True}, avis("neiman")])
    assert f["cible"] == {"neiman": 1.0} and not f["plusieurs"]
    assert P.fusionner([{**avis("demarreur"), "ancienne": True}, avis("neiman")])["cible"] == {"neiman": 1.0}
    assert P.fusionner([avis("demarreur"), avis("neiman")])["cible"] == {"demarreur": 0.5, "neiman": 0.5}   # vrai désaccord
    assert P.fusionner([{**avis("demarreur"), "ancienne": True}, avis("batterie")])["cible"] == {"demarreur": 0.5, "batterie": 0.5}
    assert P.fusionner([avis("autre"), avis("autre")])["cible"] == {"autre": 1.0}
    assert len(P.AJOUTEES) == 24


def test_cas_anglais_ranges_par_piece_rare():
    assert "capteur-abs" in A.pieces_citees("The dealer replaced the left wheel speed sensor and the light went off.")
    assert "fusibles-cosses" in A.pieces_citees("It turned out to be a corroded ground under the battery tray.")
    assert {s for s, _ in A.EN_PLUS} <= CODES
    lignes = [("1", "", "", "The touch screen froze."), ("2", "", "", "New battery fixed it."), ("3", "", "", "The heater core was leaking.")]
    ordre, premiers = A.par_priorite(lignes)
    assert [r[0] for r in ordre] == ["3", "2"] and premiers == 1


def test_melange_des_classifieurs(tmp_path):
    """Un modèle de pannes et un modèle de pièces se mélangent ; « autre » ne compte pas ; le fichier se recharge."""
    textes = ["la batterie est à plat", "le voyant batterie reste allumé"] * 6
    pannes = C.FaultClassifier(C.build_pipeline().fit(textes, ["batterie_hs", "alternateur_hs"] * 6), "fault", "v1")
    pieces = C.FaultClassifier(C.build_pipeline().fit(textes + ["bip"] * 6, ["batterie", "alternateur"] * 6 + ["autre"] * 6), "part", "v2")
    piece_de = {"batterie_hs": "batterie", "alternateur_hs": "alternateur"}
    assert set(C.part_proba(pieces, "bip", piece_de)) == {"batterie", "alternateur"}
    for nom, m in (("a", pannes), ("b", pieces)):
        joblib.dump({"pipeline": m.pipeline, "target": m.target, "version": m.version}, tmp_path / f"{nom}.joblib")
    M.assembler([(tmp_path / "a.joblib", 0.4), (tmp_path / "b.joblib", 0.6)], tmp_path / "sous" / "m.joblib", piece_de)
    m = C.load_classifier(tmp_path / "sous" / "m.joblib")
    p = m.predict_proba("la batterie est à plat")
    assert m.target == "part" and m.labels == ["alternateur", "batterie"] and "v1" in m.version and "v2" in m.version
    assert abs(sum(p.values()) - 1) < 1e-6 and p["batterie"] > p["alternateur"]


def test_melange_par_panne_et_selon_la_longueur(tmp_path):
    """Texte court : l'ancien modèle décide ; texte long : les élèves. Réponse directement en pannes."""
    class Fixe:
        def __init__(self, target, probs):
            self.target, self.probs, self.labels, self.version = target, probs, list(probs), target
        def predict_proba(self, text):
            return self.probs
    ancien = Fixe("fault", {"batterie_hs": 0.9, "alternateur_hs": 0.1})
    eleve = Fixe("part", {"batterie": 0.1, "alternateur": 0.6, "autre": 0.3})
    m = C.BlendedClassifier([ancien, eleve], [0.2, 0.8], {"batterie_hs": "batterie", "alternateur_hs": "alternateur"},
                            short=(1.0, 8, 30), part_fault={"batterie": "batterie_hs", "alternateur": "alternateur_hs"})
    assert m.target == "fault" and m.labels == ["alternateur_hs", "batterie_hs"]
    assert m.weights_for("mot " * 5) == [1.0, 0.0] and m.weights_for("mot " * 60) == pytest.approx([0.2, 0.8])
    assert m.weights_for("mot " * 19) == pytest.approx([0.6, 0.4])
    court, long = m.predict_proba("mot " * 5), m.predict_proba("mot " * 60)
    assert court["batterie_hs"] > 0.85 and long["alternateur_hs"] > long["batterie_hs"]
    # une panne que l'ancien modèle n'a jamais vue n'est pas étouffée par lui dans un long message ; court, il décide seul
    eleve2 = Fixe("part", {"batterie": 0.2, "neiman": 0.8})
    m = C.BlendedClassifier([ancien, eleve2], [0.2, 0.8], {}, short=(1.0, 8, 30),
                            part_fault={"batterie": "batterie_hs", "neiman": "neiman_hs"})
    assert m.unknown_to_first == {"neiman_hs"}
    assert m.predict_proba("mot " * 60)["neiman_hs"] > 0.75 and m.predict_proba("mot " * 5)["neiman_hs"] < 0.01


def test_melange_garde_l_ancien_modele_pour_la_darija():
    """Phrase courte en français : les élèves pèsent ; venue de la darija ou de l'arabe : l'ancien modèle décide seul."""
    class Fixe:
        def __init__(self, probs):
            self.target, self.probs, self.labels, self.version = "fault", probs, list(probs), "f"
        def predict_proba(self, text):
            return self.probs
    a, b = Fixe({"x": 0.9, "y": 0.1}), Fixe({"x": 0.1, "y": 0.9})
    m = C.BlendedClassifier([a, b], [0.05, 0.95], {}, short=(0.3, 8, 30), part_fault={"p": "x"}, short_dialect=(1.0, 8, 30))
    assert m.weights_for("mot " * 5) == pytest.approx([0.3, 0.7]) and m.weights_for("mot " * 5, dialect=True) == [1.0, 0.0]
    assert m.weights_for("mot " * 60) == pytest.approx(m.weights_for("mot " * 60, dialect=True))
    assert m.predict_proba("mot mot")["y"] > 0.5 and m.predict_proba("mot mot", dialect=True)["x"] == pytest.approx(0.9, abs=0.001)


def test_chaque_piece_a_une_panne_pour_le_melange():
    from pipeline.taxonomy_map import taxonomy
    assert set(M.pannes_des_pieces()) == set(taxonomy()["parent"])


def test_le_jeu_de_l_eleve_ignore_les_cas_mis_de_cote(tmp_path, monkeypatch, capsys):
    """« controle », jeux de test et résumés qui nomment la pièce n'entrent jamais dans l'entraînement."""
    disc, out = tmp_path / "d", tmp_path / "o"
    disc.mkdir()
    ecrire = lambda p, rows: p.write_text("\n".join(json.dumps(r, ensure_ascii=False) for r in rows), encoding="utf-8")  # noqa: E731
    q = ["Ma voiture ne démarre plus le matin quand il gèle", "Le volant vibre très fort quand je freine en descente",
         "Un voyant rouge reste allumé après le démarrage du moteur"]
    ecrire(disc / "index.jsonl", [{"n": i, "id": f"f:{i}", "question": t, "controle": i == 1} for i, t in enumerate(q)])
    ecrire(disc / "index_en.jsonl", [{"n": 1_000_000, "id": "en:0", "vehicule": ""}])
    ecrire(disc / "a_lire.jsonl", [{"n": i, "t": t} for i, t in enumerate(q)])
    ecrire(tmp_path / "v.jsonl", [])
    ecrire(tmp_path / "ex.jsonl", [])
    ecrire(tmp_path / "e.jsonl", [
        {"n": 0, **avis("batterie"), "symptomes": "Ma batterie est vide le matin."}, {"n": 1, **avis("disques-frein")},
        {"n": 2, **avis("alternateur"), "symptomes": "Un voyant rouge reste allumé en roulant."},
        {"n": 1_000_000, **avis("cardans"), "symptomes": "Ça claque quand je tourne à fond."}])
    monkeypatch.setattr(P, "DISCUSSIONS", disc)
    monkeypatch.setattr(P, "OUT", out)
    monkeypatch.setattr(P, "VERIFIES", tmp_path / "v.jsonl")
    monkeypatch.setattr(P, "EXEMPLES", tmp_path / "ex.jsonl")
    monkeypatch.setattr(sys, "argv", ["x", str(tmp_path / "e.jsonl")])
    P.main()
    textes = {r["texte"]: r for nom in ("train", "val") for r in P.lire(out / f"{nom}.jsonl")}
    assert q[0] in textes and q[2] in textes and q[1] not in textes
    assert "Ma batterie est vide le matin." not in textes
    assert textes["Ça claque quand je tourne à fond."]["origine"] == "resume_en"
    assert textes["Ça claque quand je tourne à fond."]["poids"] < textes[q[0]]["poids"]
    import gzip
    assert q[1] not in gzip.open(out / "corpus.txt.gz", "rt", encoding="utf-8").read()


def test_causes_autre_rattrapees_par_nom_exact():
    assert P.rattraper({"piece": "autre", "autre": "Support-moteur"})["piece"] == "support-moteur"
    assert P.rattraper({"piece": "autre", "autre": "Débitmètre d'air"})["piece"] == "debitmetre"
    # un mot en commun ne suffit pas : une durite d'air n'est pas une durite d'eau
    assert P.rattraper({"piece": "autre", "autre": "durite d'air"})["piece"] == "durite-air-turbo"
    assert P.rattraper({"piece": "autre", "autre": "durite de retour d'huile du turbo"})["piece"] == "autre"
    assert P.rattraper({"piece": "batterie", "autre": "support moteur"})["piece"] == "batterie"
    from pipeline.taxonomy_map import taxonomy
    assert set(P.RATTRAPAGE) | {p for p, _ in P.NOUVELLES} <= set(taxonomy()["parent"])


@pytest.mark.parametrize("nom,piece", [
    ("Neiman", "neiman"), ("contacteur de démarrage", "neiman"), ("comodo de phare", "commodo"), ("servo-frein", "servofrein"),
    ("contacteur de feux stop", "contacteur-frein"), ("contacteur de frein à main", "autre"), ("bloc ABS", "bloc-abs"),
    ("tête de Delco", "allumeur"), ("interrupteur", "autre"), ("capteur de niveau d'huile", "autre"),
    ("géométrie du train avant", "autre"), ("poussoirs hydrauliques", "moteur-interne"), ("poulie d'alternateur", "autre"),
    ("électrovanne de pompe", "autre"), ("calculateur de direction assistée", "direction-electrique"),
    ("ampoule tableau de bord", "autre"), ("autoradio", "autre")])
def test_pieces_ajoutees_retrouvees_dans_autre(nom, piece):
    assert P.rattraper({"piece": "autre", "autre": nom})["piece"] == piece


def test_textes_courts_utiles_seulement():
    q = "Bruit de claquement au freinage. Bonjour, j'ai une Clio qui claque"
    assert P.courts(q, "Ma voiture claque au freinage avant, et le volant vibre fort en descente.") == [
        "Bruit de claquement au freinage", "Ma voiture claque au freinage avant"]
    assert P.courts("Problème Clio 2. Bonjour, elle cale", "") == []       # rien sur la panne
    assert P.courts("Elle cale au feu rouge", "Elle cale.") == []            # pas de titre : la question est déjà courte


def test_fautes_simulees_gardent_la_phrase():
    import ast
    import random
    import re
    import unicodedata
    arbre = ast.parse((ROOT / "ml" / "kaggle" / "eleve.py").read_text(encoding="utf-8"))   # sans charger torch
    f = [n for n in arbre.body if getattr(n, "name", "") == "bruiter"]
    espace = {"re": re, "unicodedata": unicodedata}
    exec(compile(ast.Module(f, []), "eleve", "exec"), espace)
    rnd, texte = random.Random(1), "Ma voiture démarre difficilement à froid, le voyant clignote."
    sorties = [espace["bruiter"](texte, rnd) for _ in range(40)]
    assert len(set(sorties)) > 5 and all(len(s.split()) == len(texte.split()) for s in sorties)


def test_portions_gardent_le_lot_entier_et_tiennent_en_memoire():
    import ast
    arbre = ast.parse((ROOT / "ml" / "kaggle" / "eleve.py").read_text(encoding="utf-8"))   # sans charger torch
    espace = {}
    exec(compile(ast.Module([n for n in arbre.body if getattr(n, "name", "") == "portions"], []), "eleve", "exec"), espace)
    for longueur, attendu in ((40, 32), (256, 32), (300, 23), (512, 8)):
        parts = espace["portions"](list(range(32)), [longueur] * 32)
        assert [i for p in parts for i in p] == list(range(32)) and max(map(len, parts)) == attendu
        assert max(map(len, parts)) * max(longueur, 256) ** 2 <= 32 * 256 ** 2


def test_piece_nommee_pese_moins_dans_un_long_message():
    from app.services.diagnosis import pipeline
    assert pipeline.sign_weight("le neiman est bloqué") == 1.0
    assert pipeline.sign_weight("mot " * 60) == pipeline.SIGN_LONG
    assert pipeline.SIGN_LONG < pipeline.sign_weight("mot " * 19) < 1.0


def test_resume_sans_symptome_reconnu():
    assert P.SANS_SYMPTOME.search("L'auteur ne décrit pas les symptômes, il parle de la réparation.")
    assert not P.SANS_SYMPTOME.search("Le voyant moteur s'allume par intermittence sans aucun symptôme de conduite.")


def test_questions_coupees_avant_la_solution():
    import preparer_questions as Q
    lignes = ["VÉHICULE : Clio", "QUESTION : elle cale", "MÉCANICIEN : c'est la pompe. À froid ou à chaud ? Essaie.",
              "AUTEUR : seulement à chaud", "MÉCANICIEN : change le capteur", "AUTEUR : c'était bien le capteur PMH, merci", "AUTEUR : bye"]
    suite = Q.couper_avant_solution(lignes, ["C'était bien le capteur PMH"])
    assert suite == lignes[2:5]
    t = Q.texte(lignes[0], "elle cale", suite)
    assert "À froid ou à chaud ?" in t and "seulement à chaud" in t
    assert "pompe" not in t and "capteur" not in t   # ni l'hypothèse du mécanicien, ni la solution
    assert "[châssis]" in Q.texte("", "ma voiture est VF1AB2C00512345678 merci", [])   # 18 caractères : faute de copie
    assert "SUITE" not in Q.texte("", "elle cale", ["MÉCANICIEN : à froid ou à chaud ?"])   # question sans réponse


def test_reponses_relevees_verifiees():
    import json
    import re
    espace = {"re": re, "json": json}
    exec((ROOT / "ml" / "kaggle" / "questions_tpu.py").read_text(encoding="utf-8"), espace)
    banque = [{"id": "a", "text": "A ?", "options": ["oui", "non"]}, {"id": "b", "text": "B ?", "options": ["x", "y", "z"]}]
    v = espace["verifier_reponses"]
    assert v('Voici {"debut": {"1": 2}, "suite": {"2": 3, "1": 1, "9": 1}}', banque) == {"debut": {"a": 1}, "suite": {"b": 2}}
    assert v('{"debut": {"1": 5, "x": 1}, "suite": []}', banque) == {"debut": {}, "suite": {}}
    assert v("rien", banque) is None
    assert "2. B ? 1 = x ; 2 = y ; 3 = z" in espace["consignes_questions"](banque)


def test_banque_de_questions_candidates():
    import json
    qs = json.loads((ROOT / "ml" / "questions_candidates.json").read_text(encoding="utf-8"))["questions"]
    assert len({q["id"] for q in qs}) == len(qs) and all(2 <= len(set(q["options"])) == len(q["options"]) <= 8 for q in qs)


def test_question_la_plus_utile_et_reclassement():
    import apprendre_questions as A
    banque = [{"id": "froid", "options": ["à froid", "à chaud"]}, {"id": "vide", "options": ["oui", "non"]}]
    cas = [{"piece": "bougies", "reponses": {"froid": 0, "vide": i % 2}} for i in range(60)]
    cas += [{"piece": "capteur", "reponses": {"froid": 1, "vide": i % 2}} for i in range(60)]
    t = A.apprendre(cas, banque, {"bougies": "a", "capteur": "b", "rare": "a"})
    assert all(abs(sum(f) - 1) < 0.01 for q in t.values() for f in q.values())
    assert t["froid"]["bougies"][0] > 0.9 and t["froid"]["rare"][0] > 0.5   # pièce jamais vue : suit son système
    p = {"bougies": 0.5, "capteur": 0.5}
    assert A.choisir(p, t, set(), 1.0) == "froid" and A.choisir(p, t, {"froid", "vide"}, 1.0) is None
    assert A.haut(A.maj(p, t["froid"], 1, 1.0), 1) == ["capteur"]
    assert 0.5 < A.maj(p, t["froid"], 1, 0.3)["capteur"] < A.maj(p, t["froid"], 1, 1.0)["capteur"]
