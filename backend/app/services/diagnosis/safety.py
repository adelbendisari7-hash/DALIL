"""Règles de sûreté (section 6.1)."""
from __future__ import annotations

import re

from .normalize import strip_accents

DISCLAIMER = (
    "DALIL est une aide au diagnostic, pas un diagnostic certifié. "
    "Faites confirmer la panne par un mécanicien avant d'acheter une pièce."
)
TOO_SHORT = (
    "Votre description est trop courte pour trouver la panne. Précisez quand cela arrive (au freinage, au démarrage, "
    "en virage, à froid…) et ce que vous remarquez (bruit, voyant, fumée, odeur, vibration)."
)
DO_NOT_DRIVE = "Ne roulez pas avec ce véhicule : le problème touche un organe de sécurité. Faites-le remorquer ou examiner sur place."
# Feu et carburant : le conseil général (« faites-le remorquer ») arriverait trop tard ou serait dangereux.
FIRE = ("Arrêtez-vous tout de suite, coupez le contact, faites sortir tout le monde et éloignez-vous de la voiture. "
        "Appelez la Protection civile : 14.")
FIRE_LATER = "Mettez-vous d'abord en sécurité. Ensuite, un mécanicien devra examiner la voiture avant de la redémarrer."
FUEL = ("Odeur ou fuite de carburant : risque d'incendie. Ne démarrez pas, n'allumez ni flamme ni cigarette, aérez et "
        "éloignez-vous. Faites remorquer la voiture.")
UNKNOWN = (
    "Je ne sais pas identifier cette panne avec assez de confiance. "
    "Décrivez le symptôme autrement (quand, où, quel bruit) ou consultez un mécanicien."
)

# --- Règles de danger ---------------------------------------------------------------------------
# Lues sur le texte de l'utilisateur (en français, ou traduit de la darija), sans accents ni synonymes ajoutés : le
# lexique de la recherche transforme « chauffe » en « surchauffe », ce qui alertait pour un chauffage en panne.
# En cas de doute, on alerte : une fausse alerte gêne, une alerte manquante met quelqu'un en danger.
CARB = r"(?:essence|gasoil|gazoil|gas oil|gaz oil|mazout|mazot|carburant|diesel)"


def _gap(n: int, *stop: str) -> str:
    """De 0 à n mots entre deux termes ; `stop` : mots qui coupent le lien (« pédale d'embrayage molle »)."""
    ahead = rf"(?!(?:{'|'.join(stop)})\b)" if stop else ""
    return rf"(?:\W+{ahead}\w+){{0,{n}}}?\W+"


_FIRE = [r"\b(?:prend|prends|prendre|pris|prit)\W+feu\b", r"\ben feu\b", r"\bil y a le feu\b", r"\bfeu\W+(?:a pris|prend)\b",
         r"\bfeu\W+(?:dans|sous)\W+(?:le|la|ma|mon|l)\W+(?:voiture|moteur|capot|habitacle)\b", r"\bflammes?\b",
         r"\bca\W+brule\b(?!\W+(?:de l\W?)?(?:huile|essence|du))", r"\bincendie\b",
         r"\b(?:voiture|moteur|capot)\W+(?:est en train de )?brule\b(?!\W+(?:de l\W?)?(?:huile|essence|du))",
         r"\b(?:voiture|moteur|capot)\W+(?:est en train de|commence a|se met a|va)\W+bruler?\b"]
_TANK = "refroidissement|eau|lave|huile|expansion|frein|direction|liquide"
_FUEL = [rf"\b(?:odeurs?|sens(?!\W+que)|sent|sentent|pue|puent|empeste)\b{_gap(4, 'pas', 'plus')}{CARB}\b",
         rf"\b(?:fuites?|fuit|perds?|perte|coule|goutte)\W+(?:d|de|du|de l|des|l)?\W*{CARB}\b",
         rf"\b{CARB}\W+(?:qui\W+)?(?:coule|fuit|goutte|s'ecoule|par terre|sous la voiture)",
         rf"\breservoir{_gap(3, _TANK)}(?:fuit|fuite|perce|percee?|goutte|coule)\b"]
_STOP = [
    # freins (toute mention, sauf « les freins vont bien », « pas au freinage »... retirés avant, voir _BENIGN)
    r"\bfr[ae]in",
    rf"\bpedale{_gap(4, 'embrayage', 'accelerateur')}(?:molle|s'enfonce|enfonce|plancher|spongieuse)",
    # direction, roues, pneus
    rf"\bdirection\b{_gap(4)}(?:dure|bloque|bloquee|lache|coincee|(?:ne\W+)?repond (?:plus|pas))\b",
    rf"\bvolant(?!\W+moteur){_gap(4)}(?:bloque|bloquee|coince|dur|lache|(?:ne\W+)?repond (?:plus|pas))\b",
    r"\b(?:voiture|auto|vehicule)\W+(?:ne\W+)?s'arrete\W+(?:plus|pas)\b",
    r"\b(?:voiture|auto|elle)\W+(?:part|accelere|devie)\W+(?:toute\W+)?seule\b",
    r"\baccelere\W+sans\W+(?:que|appuyer|toucher)\b", rf"\baccelerateur{_gap(3)}(?:coince|bloque)e?\b",
    rf"\broues?\b{_gap(6, 'secours')}(?:se\W+)?(?:detach\w+|deviss\w+|barre|tombe|tombee|tomber|partir|sauter|sortir|bouge|bougent|branle|branlent|desserr\w+)\b",
    rf"\b(?:roue|jante)s?\b{_gap(3)}chauffe\b",
    rf"\bpneus?\b{_gap(5)}(?:eclat\w+|crev\w+|dechir\w+|a plat|hernie)", r"\bcrevaison\b",
    # surchauffe
    r"\bsurchauff", r"\bbouillonn", rf"\bvapeur{_gap(4)}(?:capot|moteur|radiateur)\b",
    rf"\b(?:capot|moteur|radiateur){_gap(12, 'pot', 'echappement')}vapeur\b", r"\btrop chaude?\b",
    r"\b(?<!au )(?:eau|liquide)(?:\W+(?!au\b)\w+){0,3}?\W+bout\b(?!\W+(?:de|du|d)\b)",
    r"\b(?:moteur|voiture|auto|elle|ca)(?:\W+(?!ne\b|n\b)\w+){0,2}?\W+chauffe\b(?!\W+(?:pas|jamais|bien|normalement|correctement))",
    r"\btemperature(?:\W+(?!ne\b|n\b)\w+){0,4}?\W+(?:monte|rouge|max|maximum|elevee|trop haute)\b",
    r"\baiguille(?:\W+(?!ne\b|n\b|essence|carburant|tours)\w+){0,5}?\W+(?:rouge|max|maximum)\b", r"\bfumee blanche epaisse",
    # fumée qui sort du capot, du moteur ou du tableau de bord (pas de l'échappement)
    r"\bfum\w*(?:\W+(?!echappement)\w+){0,5}?\W+(?:du|de|le|dans l|sort du|sous le)\W*(?:capot|habitacle|tableau de bord)",
    rf"\bcapot{_gap(3)}fum", r"\bfumee\W+(?:qui\W+)?sort\W+du\W+moteur\b",
    # pression d'huile (burette rouge) : rouler casse le moteur ; pas le rappel d'entretien « vidange » (clé)
    r"\bpression (?:d'|de )?huile", rf"\b(?:voyant|temoin|lampe){_gap(4, 'vidange', 'entretien')}huile\b",
    r"\bhuile\W+(?:voyant|temoin|lampe)\b", r"\bburette",
]
# Formules qui citent un organe pour dire qu'il va bien ou qu'il n'est pas en cause : (motif, système innocenté).
_BENIGN = [
    (r"\bfreins?\W+(?:(?:vont|va|marchent?|fonctionnent?|sont|est)\W+)(?:tres\W+|tout a fait\W+)?(?:biens?|bons?|ok|nickel)\b(?!\W+(?:a|pour)\b)", "freinage"),
    (r"\b(?:meme\W+)?sans\W+(?:(?:que je|toucher(?: aux?| les?)?)\W+frein\w*|freiner\b)", "freinage"),
    # sauf « ne s'arrête pas quand je freine », « ralentit pas quand je freine »
    (r"(?<!arrete )(?<!ralentit )(?<!repond )(?<!marche )(?<!fonctionne )(?<!tient )\b(?:pas|jamais)\W+(?:au|en|quand je|lorsque je|si je)\W+frein\w*", "freinage"),
    (r"\b(?:change|changer|remplace|remplacer|refait)\W+(?:les|mes|le|tous les)\W+freins?\b", None),
    (r"\bfrein\W+moteur\b", None),
]
# Moteur qui reste froid ou chauffage de l'habitacle : ce n'est pas une surchauffe (thermostat bloqué ouvert).
_COLD = re.compile(r"\bchauffage\b|\bsiege chauffant|\b(?:longtemps|du temps|du mal|lent|lente|lentement)\W+(?:a|avant de)\W+chauffer\b"
                   r"|\bne\W+(?:chauffe|monte)\W+(?:pas|plus|jamais)\b|\baiguille\W+reste\W+(?:en bas|froide|a zero)\b")


# « ne ... pas quand je freine » : la négation porte sur la voiture, pas sur le freinage
_NEGATED = re.compile(r"\bn(?:e\W+|')(?:\w+\W+){1,2}(?:pas|jamais)\W+(?:au|en|quand je|lorsque je|si je)\W+frein")
_LEAK = re.compile(r"\b(?:liquide|eau|fuites?|fuit|niveau|radiateur|vapeur)\b")


def _plain(text: str) -> str:
    t = strip_accents((text or "").lower()).replace("’", "'")
    return re.sub(r"\s+", " ", t).strip()


def _without_benign(t: str) -> tuple[str, set[str]]:
    cleared: set[str] = set()
    if _NEGATED.search(t):
        return t, cleared
    for pattern, system in _BENIGN:
        t, n = re.subn(pattern, " ; ", t)
        if n and system:
            cleared.add(system)
    return t, cleared


def _any(patterns: list[str], t: str) -> bool:
    return any(re.search(p, t) for p in patterns)


def danger_kind(text: str) -> str | None:
    """« fire » (feu), « fuel » (odeur ou fuite de carburant), « stop » (autre danger) ou rien."""
    t, _ = _without_benign(_plain(text))
    return "fire" if _any(_FIRE, t) else "fuel" if _any(_FUEL, t) else "stop" if _any(_STOP, t) else None


def text_is_dangerous(text: str) -> bool:
    return danger_kind(text) is not None


def danger_message(kind: str | None) -> str:
    return {"fire": FIRE, "fuel": FUEL}.get(kind or "", DO_NOT_DRIVE)


def cleared_systems(text: str) -> set[str]:
    """Systèmes que le texte met hors de cause : une panne de ce système, proposée quand même par le classement, ne
    déclenche pas à elle seule « Ne roulez pas ». Un signe de danger écrit dans le texte l'emporte toujours."""
    t = _plain(text)
    rest, cleared = _without_benign(t)
    if re.search(r"\bfr[ae]in", rest):
        cleared.discard("freinage")
    if _COLD.search(t) and not _LEAK.search(t):   # chauffage froid et liquide qui manque : la surchauffe est proche
        cleared.add("refroidissement")
    return cleared
