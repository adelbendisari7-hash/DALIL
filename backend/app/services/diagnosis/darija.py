"""Étape 1 de la chaîne (section 6.1) : darija en lettres latines ou arabes -> français.

Les automobilistes d'Oran écrivent souvent « el moteur ysakhen bezaf » ou « الموتور يسخن بزاف ». Le reste de la
chaîne (recherche, classifieur, garde-fou, règles de sûreté) travaille en français : on remplace ici les tournures et
les mots courants par leur équivalent français. Les mots français déjà présents sont gardés tels quels ; les mots
arabes non reconnus sont retirés (le garde-fou décide ensuite s'il reste assez de sens).

Lexique écrit par l'équipe (propriétaire DALIL), à faire relire et enrichir par des locuteurs d'Oran. Mesure :
`ml/evaluate.py --test data/test/audit_ecriture_oran.jsonl` (réglage) et `audit_ecriture_oran_controle.jsonl`
(contrôle, jamais utilisé pour écrire ce lexique).
"""
from __future__ import annotations

import re
import unicodedata

from .normalize import strip_accents

# --- Darija en lettres latines -----------------------------------------------------------------
# Tournures (plusieurs mots) d'abord : la négation « ma …ch » change le sens du verbe.
LATIN_PHRASES: dict[str, str] = {
    # démarrage
    "ma tdemarich": "ne demarre pas", "ma ydemarich": "ne demarre pas", "ma tdemarrich": "ne demarre pas",
    "ma tdemarach": "ne demarre pas", "ma demaratch": "ne demarre pas", "ma theza9ch": "ne demarre pas",
    "ma tqela3ch": "ne demarre pas", "ma tkela3ch": "ne demarre pas", "ma tqlaach": "ne demarre pas",
    # allumage d'un feu ou d'un voyant
    "ma ycha3elch": "ne s allume pas", "ma tcha3elch": "ne s allume pas", "ma ych3elch": "ne s allume pas",
    "ma yche3elch": "ne s allume pas", "ma ycha3lch": "ne s allume pas",
    # climatisation, chauffage
    "ma tberredch": "ne refroidit pas", "ma yberredch": "ne refroidit pas", "ma tbarredch": "ne refroidit pas",
    "ma ybarredch": "ne refroidit pas", "ma tbardch": "ne refroidit pas",
    "ma ysakhanch": "ne chauffe pas", "ma tsakhanch": "ne chauffe pas", "ma ysakhench": "ne chauffe pas",
    # vitesses, freins, montée, charge
    "ma tedkhelch": "ne rentre pas", "ma yedkhelch": "ne rentre pas", "ma tdkhelch": "ne rentre pas",
    "ma dkhaltch": "ne rentre pas",
    "ma yechedch": "freine mal", "ma tchedch": "freine mal", "ma ychedch": "freine mal", "ma yched": "freine mal",
    "ma tetla3ch": "ne monte pas", "ma tla3ch": "ne monte pas", "ma tetlaach": "ne monte pas",
    "ma tcharjich": "ne charge pas", "ma tchargich": "ne charge pas", "ma ycharjich": "ne charge pas",
    # circonstances
    "ki ndir contact": "en tournant la cle", "ki ndir el contact": "en tournant la cle",
    "ki nfreini": "au freinage", "ki nfrini": "au freinage", "ki nfreiner": "au freinage",
    "ki ndour": "en tournant le volant", "ki ndor": "en tournant le volant",
    "ki nemchi": "en roulant", "ki nsog": "en roulant", "ki nsou9": "en roulant",
    "ki nbeddel": "en changeant de vitesse", "ki nbedel": "en changeant de vitesse", "ki nbadel": "en changeant de vitesse",
    "ki nchaal": "au demarrage", "ki nche3el": "au demarrage",
    "yakel zit": "consomme de l huile", "takel zit": "consomme de l huile", "yakoul zit": "consomme de l huile",
    "yakol zit": "consomme de l huile",
    "el ma": "liquide de refroidissement", "l ma": "liquide de refroidissement", "el maa": "liquide de refroidissement",
    "kol sbah": "le matin", "f sbah": "le matin", "fi sbah": "le matin",
    "tak tak": "claquement", "tek tek": "claquement", "tac tac": "claquement", "tok tok": "claquement",
    "ta3 l essence": "d essence", "ta3 lessence": "d essence", "ta3 essence": "d essence",
    "sbah lkhir": "bonjour", "sba7 lkhir": "bonjour",
}

LATIN_WORDS: dict[str, str] = {
    # véhicule
    "tomobil": "voiture", "tonobil": "voiture", "tomobile": "voiture", "tomobila": "voiture", "siyara": "voiture",
    "sayara": "voiture", "loto": "voiture", "lauto": "voiture", "tomobiltek": "voiture",
    # bruits et symptômes
    "ysoni": "fait du bruit", "tsoni": "fait du bruit", "ysonni": "fait du bruit", "tsonni": "fait du bruit",
    "ysouni": "fait du bruit",
    "ysafar": "siffle grince", "ysaffar": "siffle grince", "tsaffar": "siffle grince", "tsafar": "siffle grince",
    "ysafro": "sifflent grincent", "tsafro": "sifflent grincent", "ysaffro": "sifflent grincent",
    "ysakhen": "chauffe surchauffe", "tsakhen": "chauffe surchauffe", "sakhen": "chauffe", "sakhna": "chauffe",
    "ysekhen": "chauffe surchauffe", "tsekhen": "chauffe surchauffe",
    # autres graphies de « il/elle chauffe » (audit du 24/12/2026 : « loto teskhon bezaf » ne donnait aucune alerte)
    "teskhon": "chauffe surchauffe", "tskhon": "chauffe surchauffe", "yeskhon": "chauffe surchauffe",
    "yskhon": "chauffe surchauffe", "teskhen": "chauffe surchauffe", "yeskhen": "chauffe surchauffe",
    # feu (danger immédiat)
    "nar": "flammes", "ennar": "flammes", "yahra9": "prend feu", "tahra9": "prend feu", "yetahra9": "prend feu",
    "tetahra9": "prend feu", "7re9": "prend feu", "hra9et": "prend feu", "7er9et": "prend feu",
    # voyants, odeur, fumée
    "lampa": "voyant", "lamba": "voyant", "hamra": "rouge", "7amra": "rouge", "hmer": "rouge", "7mer": "rouge",
    "lessence": "essence", "lisans": "essence", "lisance": "essence",
    "teskhoun": "chauffe surchauffe", "yeskhoun": "chauffe surchauffe",
    "tfargh": "se decharge", "yfargh": "se decharge", "tfregh": "se decharge", "tferegh": "se decharge",
    "tetfa": "cale s eteint", "ytfa": "cale s eteint", "tfat": "cale s eteint", "tetfi": "cale s eteint",
    "yertajef": "vibre", "tertajef": "vibre", "yerjef": "vibre", "terjef": "vibre",
    "tdegdeg": "cogne tape", "ydegdeg": "cogne tape", "ydagdag": "cogne tape",
    "ytertek": "cliquette", "tertek": "cliquette",
    "ytirri": "tire d un cote", "tjebed": "tire d un cote", "yjebed": "tire d un cote",
    "t3ayi": "peine perte de puissance", "y3ayi": "peine perte de puissance",
    "dkhan": "fumee", "dokhan": "fumee", "dokhkhan": "fumee",
    "k7el": "noire", "ke7el": "noire", "kahel": "noire", "khal": "noire", "ka7la": "noire", "k7la": "noire", "ke7la": "noire",
    "zra9": "bleue", "zre9": "bleue", "zer9a": "bleue", "zar9a": "bleue", "abyad": "blanche", "bida": "blanche",
    "k7al": "noire", "kahla": "noire", "k7ala": "noire",
    "byed": "blanche", "bayda": "blanche", "beyda": "blanche", "byad": "blanche",
    "ri7a": "odeur", "riha": "odeur", "re7a": "odeur", "ri7et": "odeur de", "rihet": "odeur de", "re7et": "odeur de",
    "l7ri9": "brule", "lahri9": "brule", "7ri9": "brule",
    "zit": "huile",
    "yan9as": "baisse", "tan9as": "baisse", "yan9es": "baisse", "tan9es": "baisse", "yna9es": "baisse", "yen9es": "baisse",
    "cha3el": "allume", "ycha3el": "allume", "mcha3el": "allume", "yche3el": "allume", "che3el": "allume",
    "mkesser": "casse", "mkasser": "casse", "fini": "use",
    "yokhrej": "sort", "tokhrej": "sort",
    # organes
    "roda": "roue", "rouda": "roue", "fran": "frein", "franat": "freins",
    "lambriyage": "embrayage", "lambrayage": "embrayage", "lombriyage": "embrayage", "lembrayage": "embrayage",
    "yezla9": "patine", "tezla9": "patine", "yzla9": "patine", "yezleg": "patine", "netla3": "monte", "tetla3": "monte",
    # mots outils
    "bezaf": "beaucoup", "bzaf": "beaucoup", "bzzaf": "beaucoup", "ghir": "seulement",
    "kayen": "il y a", "kayn": "il y a", "f": "dans", "fi": "dans", "ta3": "de", "ki": "quand", "w": "et",
    "men": "de", "el": "le", "sbah": "matin", "kol": "chaque",
    # autres appareils : ce n'est pas une voiture (signs.py)
    "tilifoun": "telephone", "telifoun": "telephone", "telefon": "telephone", "tilifon": "telephone", "telifon": "telephone",
    "frigidar": "frigo", "tellaja": "frigo", "thallaja": "frigo", "motocycle": "moto",
    # hors sujet courant (aide le garde-fou à reconnaître une question sans panne)
    "chhal": "combien", "9edach": "combien", "soum": "prix", "soume": "prix", "lyoum": "aujourd hui",
    "win": "ou", "nelga": "trouver", "nechri": "acheter", "nbi3": "vendre", "nbie": "vendre", "jdida": "neuve",
    "jdid": "neuf", "nheb": "je veux", "wach": "est ce que", "labas": "ca va", "khouya": "mon frere",
    "mlih": "bien", "ydir": "faire",
}

# --- Arabe (darija ou arabe standard, en lettres arabes) ----------------------------------------
AR_PHRASES: dict[str, str] = {
    "ما تديماريش": "ne demarre pas", "ماتديماريش": "ne demarre pas", "ما تقلعش": "ne demarre pas",
    "ماتقلعش": "ne demarre pas", "ما يقلعش": "ne demarre pas", "ما تخدمش": "ne demarre pas",
    "ما يبردش": "ne refroidit pas", "ما تبردش": "ne refroidit pas", "مايبردش": "ne refroidit pas",
    "ماتشارجيش": "ne charge pas", "ما تشارجيش": "ne charge pas", "ما يشارجيش": "ne charge pas",
    "ما يشعلش": "ne s allume pas", "ما تشعلش": "ne s allume pas",
    "كي نفريني": "au freinage", "كي نفرين": "au freinage",
    "صباح الخير": "bonjour",
    "يخرج من المحرك": "sort du moteur", "يخرج من الموتور": "sort du moteur", "خارج من الموتور": "sort du moteur",
    "يخرج من الكابو": "sort du capot", "خارج من الكابو": "sort du capot",
    # phrases courtes de tous les jours (01/01/2027 : « السيارة لا تعمل » était refusé)
    "السيارة لا تعمل": "voiture ne demarre pas", "السيارة ما تمشيش": "voiture ne roule pas",
    "لا تشتغل": "ne demarre pas", "لا يشتغل": "ne fonctionne pas", "لا تقلع": "ne demarre pas",
    "لا تدور": "ne tourne pas", "لا يدور": "ne tourne pas", "ما تدورش": "ne tourne pas", "ما يدورش": "ne tourne pas",
    "لا تعمل": "ne fonctionne pas", "لا يعمل": "ne fonctionne pas", "ما يخدمش": "ne fonctionne pas",
    "ما يخدموش": "ne fonctionnent pas", "ما تمشيش": "ne fonctionne pas", "ما يمشيش": "ne fonctionne pas",
    "لا يبرد": "ne refroidit pas", "لا تبرد": "ne refroidit pas", "لا يسخن": "ne chauffe pas", "ما يسخنش": "ne chauffe pas",
    "لا تشحن": "ne charge pas", "لا يشحن": "ne charge pas", "لا تضيء": "ne s allume pas", "لا يضيء": "ne s allume pas",
    "ما يدخلوش": "ne passent pas", "ما يدخلش": "ne passe pas", "ما تدخلش": "ne passe pas", "لا تدخل": "ne passe pas",
    "ما تجبدش": "manque de puissance", "ما فيهاش القوة": "manque de puissance", "ما عندهاش القوة": "manque de puissance",
    "ما يحبسش": "ne freine pas", "ما تحبسش": "ne freine pas", "ما يشدش": "ne freine pas", "ما يشدوش": "ne freinent pas",
    "لا تفرمل": "ne freine pas", "لا تتوقف": "ne s arrete pas",
    "ما يهبطش": "ne descend pas", "ما يطلعش": "ne monte pas", "لا ينزل": "ne descend pas", "لا يصعد": "ne monte pas",
    "ما يتحلش": "ne s ouvre pas", "ما يتغلقش": "ne se ferme pas", "لا يفتح": "ne s ouvre pas", "لا يغلق": "ne se ferme pas",
    "كي نحبس": "quand je m arrete", "عند التوقف": "quand je m arrete", "تتوقف عند": "cale quand je m arrete", "كي نديماري": "au demarrage", "عند التشغيل": "au demarrage", "عند الفرملة": "au freinage",
    "عند السرعة": "a grande vitesse", "كي ندور": "en tournant", "عند الدوران": "en tournant",
    "تاع الماء": "eau", "الما": "eau", "ناقل الحركة": "boite de vitesses", "علبة السرعة": "boite de vitesses",
    "علبة السرعات": "boite de vitesses", "ضوء المحرك": "voyant moteur", "ضو الموتور": "voyant moteur",
    "ضوء البطارية": "voyant batterie", "ضوء الزيت": "voyant huile", "ضوء الفرامل": "voyant frein",
    "عمود التوجيه": "direction", "للجهة اليمنى": "a droite", "للجهة اليسرى": "a gauche",
}

AR_WORDS: dict[str, str] = {
    "سياره": "voiture", "طوموبيل": "voiture", "طونوبيل": "voiture", "لوطو": "voiture", "طوموبيلتي": "voiture",
    "فرامل": "freins", "فران": "frein", "فرانات": "freins", "فرين": "frein", "مكابح": "freins",
    "تصفر": "siffle grince", "يصفر": "siffle grince", "يصفرو": "sifflent grincent",
    "موتور": "moteur", "محرك": "moteur",
    "يسخن": "chauffe surchauffe", "تسخن": "chauffe surchauffe", "سخن": "chauffe",
    "بطاريه": "batterie", "باطري": "batterie", "باتري": "batterie", "بطري": "batterie",
    "تفرغ": "se decharge", "يفرغ": "se decharge",
    "صوت": "bruit", "حس": "bruit", "يصوني": "fait du bruit", "تصوني": "fait du bruit",
    "روضه": "roue", "عجله": "roue", "رويده": "roue",
    "قدام": "avant", "قداميه": "avant", "لور": "arriere",
    "دخان": "fumee", "كحل": "noire", "كحله": "noire", "اسود": "noire", "سودا": "noire", "سوداء": "noire", "اكحل": "noire",
    "ازرق": "bleue", "زرق": "bleue", "زرقا": "bleue", "زرقاء": "bleue", "بيضا": "blanche", "بيضاء": "blanche", "ابيض": "blanche", "بيضه": "blanche",
    "ريحه": "odeur", "رائحه": "odeur", "زيت": "huile",
    "شكمان": "echappement", "اشابمون": "echappement",
    "كليماتيزور": "climatisation", "كليم": "climatisation", "مكيف": "climatisation",
    "ليسانس": "essence", "ليصانص": "essence", "بنزين": "essence", "مازوت": "gasoil",
    "فيتاس": "vitesse", "ضو": "phare", "فار": "phare", "فوليون": "volant", "فولون": "volant",
    # danger : feu, température, direction
    "نار": "flammes", "تحترق": "prend feu", "تتحرق": "prend feu", "يتحرق": "prend feu", "احترقت": "prend feu",
    "حراره": "temperature", "طالعه": "monte", "حمره": "rouge", "حمرا": "rouge", "احمر": "rouge", "لامبه": "voyant",
    "فولان": "volant", "ثقيل": "dur",
    "امبرياج": "embrayage", "امورتيسور": "amortisseur", "راديتور": "radiateur",
    "طريق": "route", "صباح": "matin", "بزاف": "beaucoup", "كاين": "il y a", "في": "dans", "كي": "quand",
    "سيارتي": "voiture", "كرهبة": "voiture", "عجلات": "roues", "بنو": "pneu", "عجال": "roues",
    "لمبة": "voyant", "لمبه": "voyant", "لمبات": "voyants", "مضيئة": "allume", "شاعل": "allume", "شاعلة": "allume", "شاعلين": "allumes",
    "فارغة": "a plat", "فارغ": "a plat", "ميتة": "a plat", "ضعيفة": "faible", "مشحونة": "chargee",
    "يرجف": "vibre", "ترجف": "vibre", "تهتز": "vibre", "يهتز": "vibre", "اهتزاز": "vibration",
    "تنطفئ": "cale s eteint", "ينطفئ": "cale s eteint", "تطفى": "cale s eteint", "يطفى": "cale s eteint", "انطفأت": "a cale",
    "يزلق": "patine", "تزلق": "patine", "تجبد": "tire d un cote", "يجبد": "tire d un cote",
    "بيدال": "pedale", "دواسة": "pedale", "طايحة": "molle", "رخوة": "molle", "قاصحة": "dure", "قاصح": "dur",
    "تسرب": "fuite", "تسريب": "fuite", "يسيل": "fuit", "تسيل": "fuit", "يقطر": "goutte", "تقطر": "goutte",
    "ماء": "eau", "ينقص": "baisse", "تنقص": "baisse", "ناقص": "bas",
    "تستهلك": "consomme", "يستهلك": "consomme", "تصرف": "consomme", "وقود": "carburant", "ديزل": "gasoil",
    "زجاج": "vitre", "زجاجة": "vitre", "باب": "porte", "كابو": "capot", "مرآة": "retroviseur",
    "دقة": "claquement", "يدق": "cogne tape", "تدق": "cogne tape", "تاكتاك": "cliquetis", "تكتك": "cliquetis", "طقطقة": "cliquetis",
    "سيسبونسيون": "suspension", "دودان": "dos d ane", "ممهل": "dos d ane", "ممهلات": "dos d ane",
    "ديمارور": "demarreur", "ديماراج": "demarrage", "يدور": "tourne", "الترناتور": "alternateur", "بوجي": "bougie", "بوجيات": "bougies",
    "رادياتور": "radiateur", "مشع": "radiateur", "بلاكات": "plaquettes", "ديسك": "disque", "ديسكات": "disques",
    "كوروا": "courroie", "تيربو": "turbo", "انجكتور": "injecteur", "انجكتورات": "injecteurs", "بواط": "boite de vitesses",
    "قابض": "embrayage", "كلتش": "embrayage", "مقود": "volant", "يمين": "droite", "يسار": "gauche", "خلفية": "arriere", "خلفي": "arriere",
    "امامية": "avant", "امامي": "avant", "تحت": "dessous", "فجأة": "soudain", "باردة": "froid", "بارد": "froid", "سخونة": "chaud",
    "و": "et",
    # autres appareils (signs.py)
    "تيليفون": "telephone", "تلفون": "telephone", "هاتف": "telephone", "ثلاجه": "frigo", "فريجيدار": "frigo", "غساله": "machine a laver",
    "تلفزيون": "television", "تلفاز": "television", "دراجه": "moto", "موطو": "moto",
    # hors sujet courant
    "نحب": "je veux", "نبيع": "vendre", "بيع": "vendre", "مطعم": "restaurant", "نشري": "acheter", "شحال": "combien", "سوم": "prix", "كيراك": "ca va",
}
# --- Fautes et écriture SMS du français ----------------------------------------------------------
# Seulement des formes qui n'existent pas en français : le reste du texte n'est jamais touché.
TYPOS: dict[str, str] = {
    "bizar": "bizarre", "bizzare": "bizarre", "avan": "avant", "ariere": "arriere", "arier": "arriere", "arrier": "arriere",
    "kan": "quand", "kand": "quand", "qd": "quand", "pa": "pas", "fé": "fait", "voitur": "voiture", "vwature": "voiture",
    "voitture": "voiture", "moter": "moteur", "motor": "moteur", "moteure": "moteur", "brui": "bruit", "bruis": "bruit",
    "frin": "frein", "frins": "freins", "frains": "freins", "frene": "freine", "freinaje": "freinage", "frenage": "freinage",
    "demare": "demarre", "demar": "demarre", "demarage": "demarrage", "demarer": "demarrer", "demarrre": "demarre",
    "baterie": "batterie", "batrie": "batterie", "batri": "batterie", "bateri": "batterie", "alternater": "alternateur",
    "ambrayage": "embrayage", "anbrayage": "embrayage", "embreyage": "embrayage", "embreillage": "embrayage",
    "amortiseur": "amortisseur", "amortiseurs": "amortisseurs", "plaket": "plaquette", "plakettes": "plaquettes",
    "grinse": "grince", "grins": "grince", "vibr": "vibre", "tranble": "tremble", "tramble": "tremble",
    "chofe": "chauffe", "choffe": "chauffe", "chaufe": "chauffe", "surchaufe": "surchauffe", "surchofe": "surchauffe",
    "chofage": "chauffage", "chaufage": "chauffage", "essance": "essence", "gasoile": "gasoil", "fumé": "fumée",
    "leguille": "l'aiguille", "laiguille": "l'aiguille", "volan": "volant", "vitess": "vitesse", "vitese": "vitesse",
    "acelere": "accelere", "aceleration": "acceleration", "clignotte": "clignote", "voyan": "voyant", "voillant": "voyant",
    "clim'": "clim", "pneux": "pneus", "huil": "huile", "tourn": "tourne", "bcp": "beaucoup", "clak": "clac",
}
_TYPO_RE = re.compile(r"(?<![\w'])(" + "|".join(sorted(map(re.escape, TYPOS), key=len, reverse=True)) + r")(?!\w)", re.IGNORECASE)
# « sa chauffe » pour « ça chauffe » : seulement devant un verbe de panne
_SA_RE = re.compile(r"\bsa(?= (?:chauffe|surchauffe|br[uû]le|fume|fuit|grince|fait|sent|vibre|claque|siffle|cogne|cale)\b)", re.IGNORECASE)


def fix_typos(text: str) -> str:
    return _SA_RE.sub("ça", _TYPO_RE.sub(lambda m: TYPOS[m.group(1).lower()], text))


AR_PREFIXES = ("وال", "فال", "بال", "لل", "ال", "و", "ف", "ب")
ARABIC_RE = re.compile(r"[؀-ۿ]")
AR_WORD_RE = re.compile(r"[؀-ۿ]+")


def _norm_ar(s: str) -> str:
    """Forme canonique : sans diacritiques ni tatouil, alifs unifiés, ة -> ه, ى -> ي."""
    s = "".join(c for c in unicodedata.normalize("NFKD", s) if unicodedata.category(c) != "Mn").replace("ـ", "")
    return re.sub("[أإآ]", "ا", s).replace("ة", "ه").replace("ى", "ي")


# « ماتقلعش », « وما تقلعش » -> « ما تقلعش » : une seule graphie de la négation à écrire dans le lexique
_AR_NEG_RE = re.compile(r"(?<!\w)و?ما\s*(?=[تينف]\w+ش(?!\w))")
_AR_PUNCT_RE = re.compile(r"[،؛؟٪-٭۔]+")
AR_WORDS = {_norm_ar(k): v for k, v in AR_WORDS.items()}
_AR_PHRASES = {_AR_NEG_RE.sub("ما ", _norm_ar(k)): v for k, v in AR_PHRASES.items()}


def unknown_arabic(text: str) -> int:
    """Nombre de mots arabes que le lexique ne connaît pas."""
    t = _replace_phrases(_clean_ar(text), _AR_PHRASES)
    return sum(1 for w in AR_WORD_RE.findall(t) if _ar_word(w) is None)


def _clean_ar(text: str) -> str:
    return _AR_NEG_RE.sub("ما ", _norm_ar(_AR_PUNCT_RE.sub(" , ", text.lower())))


def _ar_word(w: str) -> str | None:
    if w in AR_WORDS:
        return AR_WORDS[w]
    for p in AR_PREFIXES:
        if w.startswith(p) and len(w) - len(p) >= 2 and w[len(p):] in AR_WORDS:
            return AR_WORDS[w[len(p):]]
    return None


def _replace_phrases(t: str, phrases: dict[str, str]) -> str:
    for k in sorted(phrases, key=len, reverse=True):
        t = re.sub(rf"(?<!\w){re.escape(k)}(?!\w)", f" {phrases[k]} ", t)
    return t


def to_french(text: str) -> tuple[str, str]:
    """Rend (texte en français, langue) ; langue : « fr », « dz » (darija en lettres latines) ou « ar »
    (lettres arabes). Un texte déjà en français ressort tel quel, fautes courantes corrigées."""
    raw = (text or "").strip()
    if not raw:
        return raw, "fr"
    if ARABIC_RE.search(raw):
        t = _replace_phrases(_clean_ar(raw), _AR_PHRASES)
        out = []
        for tok in re.split(r"(\s+)", t):
            if not AR_WORD_RE.fullmatch(tok or "x"):
                out.append(tok)  # mots latins, chiffres, codes OBD, tournures déjà traduites
                continue
            fr = _ar_word(tok)
            if fr:
                out.append(fr)  # mot arabe inconnu : retiré
        return re.sub(r"\s+", " ", "".join(out)).strip(), "ar"
    raw = fix_typos(raw)
    t = strip_accents(raw.lower()).replace("’", "'").replace("'", " ")
    t = re.sub(r"\s+", " ", t)
    phrased = _replace_phrases(t, LATIN_PHRASES)
    words = re.split(r"(\s+)", phrased)
    hits = 0
    for i, w in enumerate(words):
        if w in LATIN_WORDS:
            words[i] = LATIN_WORDS[w]
            hits += 1
    out = re.sub(r"\s+", " ", "".join(words)).strip()
    if phrased == t and hits <= _french_like_hits(t):
        return raw, "fr"  # français ordinaire : on rend le texte d'origine, accents compris
    return out, "dz"


# Mots du lexique latin qui existent aussi en français courant : leur seule présence ne fait pas d'un texte de la darija.
_FRENCH_HOMOGRAPHS = {"f", "fi", "w", "men", "el", "fini", "mlih", "win", "ki", "soum"}


def _french_like_hits(t: str) -> int:
    return sum(1 for w in t.split() if w in _FRENCH_HOMOGRAPHS)
