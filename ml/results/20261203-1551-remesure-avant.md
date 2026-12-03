# Résultats 20261203-1551 remesure-avant

Modèle de langage : `none`. Jeux : dev_fr_synthetique, demo_cases, audit_ecriture_oran, audit_ecriture_oran_controle, largus_test, largus_controle, techniconnexion_controle.

| Variante | Modèle | Jeu | n | Top-1 | Top-3 | Abstention | Hors sujet refusé | ms (moy. / p95) |
| --- | --- | --- | ---: | ---: | ---: | ---: | ---: | ---: |
| EnService / D (chaîne complète) | tfidf-lr-fault-reels-20261127+familles-largus+techniconnexion-fort-a0.25-20261127 | dev_fr_synthetique | 50 | 96% | 98% | 2% | 100% | 3851.9 / 5015.0 |
| EnService / D (chaîne complète) | tfidf-lr-fault-reels-20261127+familles-largus+techniconnexion-fort-a0.25-20261127 | demo_cases | 17 | 94% | 100% | 0% | 100% | 2518.8 / 2922.7 |
| EnService / D (chaîne complète) | tfidf-lr-fault-reels-20261127+familles-largus+techniconnexion-fort-a0.25-20261127 | audit_ecriture_oran | 45 | 89% | 91% | 7% | 100% | 2902.0 / 3620.5 |
| EnService / D (chaîne complète) | tfidf-lr-fault-reels-20261127+familles-largus+techniconnexion-fort-a0.25-20261127 | audit_ecriture_oran_controle | 16 | 94% | 100% | 0% | 100% | 2868.7 / 4038.1 |
| EnService / D (chaîne complète) | tfidf-lr-fault-reels-20261127+familles-largus+techniconnexion-fort-a0.25-20261127 | largus_test | 104 | 43% | 64% | 4% | – | 3351.1 / 3987.2 |
| EnService / D (chaîne complète) | tfidf-lr-fault-reels-20261127+familles-largus+techniconnexion-fort-a0.25-20261127 | largus_controle | 43 | 42% | 65% | 12% | – | 3264.8 / 3634.0 |
| EnService / D (chaîne complète) | tfidf-lr-fault-reels-20261127+familles-largus+techniconnexion-fort-a0.25-20261127 | techniconnexion_controle | 39 | 46% | 67% | 5% | – | 3536.1 / 4120.9 |

## Erreurs (pièce attendue absente du top-3, ou hors sujet accepté)

### EnService / D (chaîne complète) | dev_fr_synthetique (1)
- `dev025` 'la troisième craque et refuse parfois de rentrer' : attendu ['boite-vitesses', 'kit-embrayage'], obtenu unknown

### EnService / D (chaîne complète) | demo_cases (0)
- aucune

### EnService / D (chaîne complète) | audit_ecriture_oran (4)
- `aud31` "kayen ri7a ta3 l'essence" : attendu ['injecteurs', 'pompe-carburant', 'filtre-carburant'], obtenu unknown
- `aud32` 'ki ndour el volant tsoni tak tak' : attendu ['cardans'], obtenu ['rotules-direction', 'pompe-direction']
- `aud36` 'tomobil tetfa wahedha f la route' : attendu ['capteur-vilebrequin', 'pompe-carburant', 'filtre-carburant', 'alternateur'], obtenu unknown
- `aud42` 'الطوموبيل ما تديماريش في الصباح' : attendu ['batterie', 'demarreur'], obtenu unknown

### EnService / D (chaîne complète) | audit_ecriture_oran_controle (0)
- aucune

### EnService / D (chaîne complète) | largus_test (38)
- `lar001` (texte privé) : attendu ['courroie-accessoires'], obtenu ['batterie', 'pompe-direction', 'alternateur']
- `lar004` (texte privé) : attendu ['papillon-motorise'], obtenu ['kit-embrayage', 'boite-vitesses', 'filtre-air']
- `lar005` (texte privé) : attendu ['demarreur'], obtenu ['batterie', 'alternateur', 'courroie-accessoires']
- `lar006` (texte privé) : attendu ['catalyseur'], obtenu ['turbocompresseur', 'injecteurs', 'pompe-carburant']
- `lar008` (texte privé) : attendu ['durite-refroidissement'], obtenu ['thermostat', 'pompe-eau', 'ventilateur-radiateur']
- `lar010` (texte privé) : attendu ['vanne-egr'], obtenu ['bobine-allumage', 'pompe-carburant', 'bougies-prechauffage']
- `lar012` (texte privé) : attendu ['filtre-carburant'], obtenu ['vanne-egr', 'debitmetre', 'pompe-carburant']
- `lar015` (texte privé) : attendu ['galet-tendeur'], obtenu ['turbocompresseur', 'boite-vitesses', 'pompe-carburant']
- `lar022` (texte privé) : attendu ['filtre-air'], obtenu unknown
- `lar036` (texte privé) : attendu ['capteur-vilebrequin'], obtenu ['alternateur']
- `lar038` (texte privé) : attendu ['capteur-vilebrequin'], obtenu ['injecteurs', 'pompe-carburant', 'batterie']
- `lar042` (texte privé) : attendu ['coupelles'], obtenu ['rotules-direction', 'pompe-carburant']
- `lar046` (texte privé) : attendu ['huile-moteur'], obtenu ['bougies-prechauffage', 'bougies-allumage', 'bobine-allumage']
- `lar047` (texte privé) : attendu ['pompe-carburant'], obtenu ['batterie', 'demarreur', 'injecteurs']
- `lar049` (texte privé) : attendu ['debitmetre'], obtenu ['pompe-carburant', 'boite-vitesses', 'bougies-allumage']
- `lar050` (texte privé) : attendu ['injecteurs'], obtenu ['batterie', 'bobine-allumage', 'demarreur']
- `lar051` (texte privé) : attendu ['bougies-allumage'], obtenu ['pompe-carburant', 'injecteurs', 'filtre-air']
- `lar053` (texte privé) : attendu ['pompe-carburant'], obtenu unknown
- `lar055` (texte privé) : attendu ['sonde-temperature'], obtenu ['ventilateur-radiateur', 'thermostat', 'injecteurs']
- `lar057` (texte privé) : attendu ['capteur-pression-admission'], obtenu ['turbocompresseur', 'pompe-carburant', 'vanne-egr']
- `lar060` (texte privé) : attendu ['silentblocs'], obtenu unknown
- `lar061` (texte privé) : attendu ['sonde-temperature'], obtenu ['pompe-carburant']
- `lar062` (texte privé) : attendu ['papillon-motorise'], obtenu ['injecteurs', 'capteur-vilebrequin', 'pompe-carburant']
- `lar065` (texte privé) : attendu ['turbocompresseur'], obtenu ['vanne-egr', 'pompe-carburant', 'injecteurs']
- `lar066` (texte privé) : attendu ['bougies-allumage'], obtenu ['batterie', 'alternateur', 'demarreur']
- `lar069` (texte privé) : attendu ['papillon-motorise'], obtenu ['batterie', 'pompe-carburant', 'demarreur']
- `lar070` (texte privé) : attendu ['pompe-carburant'], obtenu ['batterie', 'bobine-allumage', 'bougies-allumage']
- `lar073` (texte privé) : attendu ['sonde-temperature'], obtenu ['bougies-prechauffage', 'batterie']
- `lar075` (texte privé) : attendu ['capteur-vilebrequin'], obtenu ['bougies-prechauffage', 'bobine-allumage', 'batterie']
- `lar080` (texte privé) : attendu ['capteur-vilebrequin'], obtenu ['demarreur', 'pompe-carburant', 'batterie']
- `lar081` (texte privé) : attendu ['support-moteur'], obtenu ['batterie', 'bobine-allumage', 'plaquettes-avant']
- `lar088` (texte privé) : attendu ['courroie-accessoires'], obtenu ['pompe-direction']
- `lar089` (texte privé) : attendu ['maitre-cylindre'], obtenu ['flexible-frein', 'plaquettes-avant', 'disques-frein']
- `lar091` (texte privé) : attendu ['cardans'], obtenu unknown
- `lar096` (texte privé) : attendu ['silentblocs'], obtenu ['amortisseurs', 'alternateur', 'ampoules']
- `lar097` (texte privé) : attendu ['bougies-allumage'], obtenu ['pompe-carburant', 'injecteurs', 'bobine-allumage']
- `lar100` (texte privé) : attendu ['injecteurs'], obtenu ['bougies-prechauffage', 'thermostat', 'demarreur']
- `lar104` (texte privé) : attendu ['capteur-vilebrequin'], obtenu ['bougies-allumage', 'bobine-allumage', 'pompe-carburant']

### EnService / D (chaîne complète) | largus_controle (15)
- `ctl001` (texte privé) : attendu ['capteur-vilebrequin'], obtenu ['batterie', 'demarreur', 'alternateur']
- `ctl008` (texte privé) : attendu ['triangles'], obtenu unknown
- `ctl009` (texte privé) : attendu ['debitmetre'], obtenu ['batterie', 'alternateur', 'bobine-allumage']
- `ctl012` (texte privé) : attendu ['alternateur'], obtenu unknown
- `ctl015` (texte privé) : attendu ['pompe-carburant'], obtenu ['batterie', 'bougies-prechauffage', 'bobine-allumage']
- `ctl018` (texte privé) : attendu ['injecteurs'], obtenu ['kit-embrayage', 'cable-embrayage']
- `ctl019` (texte privé) : attendu ['pompe-carburant'], obtenu ['sonde-lambda', 'capteur-vilebrequin', 'bobine-allumage']
- `ctl020` (texte privé) : attendu ['capteur-vilebrequin'], obtenu ['injecteurs', 'pompe-carburant', 'bougies-prechauffage']
- `ctl021` (texte privé) : attendu ['capteur-vilebrequin'], obtenu ['batterie', 'alternateur', 'bobine-allumage']
- `ctl022` (texte privé) : attendu ['papillon-motorise'], obtenu ['alternateur', 'batterie']
- `ctl025` (texte privé) : attendu ['filtre-carburant'], obtenu ['bougies-allumage', 'bougies-prechauffage', 'injecteurs']
- `ctl030` (texte privé) : attendu ['turbocompresseur'], obtenu ['injecteurs', 'pompe-carburant', 'vanne-egr']
- `ctl031` (texte privé) : attendu ['turbocompresseur'], obtenu unknown
- `ctl038` (texte privé) : attendu ['cardans'], obtenu unknown
- `ctl039` (texte privé) : attendu ['debitmetre'], obtenu unknown

### EnService / D (chaîne complète) | techniconnexion_controle (13)
- `tecc002` (texte privé) : attendu ['papillon-motorise'], obtenu ['vanne-egr', 'alternateur', 'batterie']
- `tecc004` (texte privé) : attendu ['ventilateur-radiateur'], obtenu ['joint-culasse', 'radiateur', 'thermostat']
- `tecc007` (texte privé) : attendu ['injecteurs'], obtenu ['bougies-prechauffage', 'bobine-allumage', 'turbocompresseur']
- `tecc009` (texte privé) : attendu ['bougies-allumage'], obtenu ['kit-distribution', 'injecteurs', 'batterie']
- `tecc011` (texte privé) : attendu ['support-moteur'], obtenu ['injecteurs', 'bobine-allumage']
- `tecc013` (texte privé) : attendu ['capteur-vilebrequin'], obtenu ['bobine-allumage']
- `tecc014` (texte privé) : attendu ['ventilateur-radiateur'], obtenu ['compresseur-clim']
- `tecc021` (texte privé) : attendu ['papillon-motorise'], obtenu ['injecteurs', 'pompe-carburant', 'bobine-allumage']
- `tecc024` (texte privé) : attendu ['biellette-stabilisatrice'], obtenu unknown
- `tecc026` (texte privé) : attendu ['capteur-vilebrequin'], obtenu ['injecteurs', 'pompe-carburant', 'batterie']
- `tecc027` (texte privé) : attendu ['courroie-accessoires'], obtenu ['alternateur', 'demarreur', 'catalyseur']
- `tecc029` (texte privé) : attendu ['sonde-lambda'], obtenu unknown
- `tecc030` (texte privé) : attendu ['capteur-vilebrequin'], obtenu ['batterie', 'pompe-carburant', 'alternateur']
