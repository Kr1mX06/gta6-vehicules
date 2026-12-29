# Vraies voitures dans GTA VI (PS5)

**English:** 11 real cars rebuilt for GTA VI on a jailbroken PS5 (`PPSA38500` 01.002.001), based on sainsaji's VI-VehicleMods. This repository holds the scripts, the method and the credits, not the game files or the 3D models. Work in progress, documentation in French.

| | |
|---|---|
| ![Lamborghini Aventador Ultimae](docs/img/en_jeu/lamborghini.jpg) | ![Audi RS6 Avant GT](docs/img/en_jeu/rs6.jpg) |
| ![BMW M5 Touring](docs/img/en_jeu/m5.jpg) | ![Ferrari SF90 XX](docs/img/en_jeu/sf90.jpg) |

Captures en jeu, sur PS5.

Travail de Krimo, construit sur [VI-VehicleMods](https://github.com/sainsaji/VI-VehicleMods) de **sainsaji**. Tout son historique est gardé dans ce dépôt, et son mode d'emploi est dans [README_VI-VehicleMods.md](README_VI-VehicleMods.md).

| Voiture | Remplace | Modèle 3D |
|---|---|---|
| BMW i8 2015 | Coquette | [JaDin854040565, d'après vecarz](https://sketchfab.com/3d-models/95fba3ee763a4bb286ed30a5c1650326) |
| Porsche 911 Carrera S Cabriolet 2019 | Comet S2 Cabrio | [Ddiaz Design](https://sketchfab.com/3d-models/7d3b9ae0f8014d58a9e8547b5c29aef9) |
| Lamborghini Aventador Ultimae 2022 | Vitello | [Ddiaz Design](https://sketchfab.com/3d-models/714a8795e58442258f96bd364b9096b1) |
| Lamborghini Huracán Performante 2018 | Tempesta | [Ddiaz Design](https://sketchfab.com/3d-models/eb4e7f5e580d4cd298851ca67f6e284e) |
| Ferrari F8 Tributo 2020 | Furia | [Ddiaz Design](https://sketchfab.com/3d-models/8a86c4d634f64f8b8ee836bc93fa6ac8) |
| Ferrari SF90 XX Stradale 2023 | Itali RSX | [Ddiaz Design](https://sketchfab.com/3d-models/2c80c667232544649328cf3589921bcd) |
| Pagani Huayra BC 2016 | Zorrusso | [Ddiaz Design](https://sketchfab.com/3d-models/013a102992cb4dda9035e018b7a6addb) |
| McLaren Senna 2019 | Emerus | [Ddiaz Design](https://sketchfab.com/3d-models/6924eb7b4dde44b19d87c8c31edc74b4) |
| Bugatti Divo 2019 | Thrax | [Ddiaz Design](https://sketchfab.com/3d-models/7849e9f9cf2347c28fb5e41b1629991c) |
| Audi RS6 Avant GT 2024 | Jugular | [Ddiaz Design](https://sketchfab.com/3d-models/e74dce0d5b294381a979627513ca9f30) |
| BMW M5 Touring G99 2025 | Schafter V12 | [Ddiaz Design](https://sketchfab.com/3d-models/2a9a46b0d2a34dd4947be27ce6c98d3d) |

**Refaire une voiture de zéro : [METHODE.md](METHODE.md)** · Évolution : [JOURNAL.md](JOURNAL.md)

## Ajouté ici

| Où | Quoi |
|---|---|
| `tools/import/` | ajustement des pièces, faces visibles, jours fermés, retouches i8, os et pièces, intérieurs |
| `tools/import/models/`, `profiles/` | fiches des modèles et des voitures remplacées |
| `tools/patches/openrage/0004-…` | correctif openrage |
| `tools/console/pose_*.sh` | pose sur la PS5 et retour arrière. Adresse à donner : `PS5_HOST=... sh pose_...` |
| `outils/porsche`, `outils/i8`, `outils/i8v12` à `i8v14` | fabrication de la 911 et de l'i8 (lettres, blasons, feux, plaque, vitres, rendus) |
| `outils/super` | les autres : `voiture.py <nom> tout`, puis `outils/finit.sh <super, hyper ou sport>` ; `tout_refaire.sh` refait tout |
| `outils/jantes` | vraies jantes |
| `outils/plaques_krm` | plaque KRM 06 (i8, 911, RS6, M5, Huracán), et réparations dans une archive finie : auvent, éclats, ordre des sommets |
| `outils/*.sh`, `openrage-wsl.cmd` | compiler les outils sous WSL, sans Docker |
| `menu/ch_vraies.h` | page « Vraies voitures », déjà dans le [menu CHAMPION](https://github.com/Kr1mX06/gta6-menu-champion) |
| `voitures-europe/` | suite : plan et 321 modèles de France et d'Europe |
| `liste_vraies_voitures.md` | 51 modèles repérés pour la suite |

Les scripts de `outils/` attendent le projet dans `C:\ps5-autoloader\krims-menu\vimod` et leurs fichiers dans `game/custom/`.
Dans le projet, `outils/i8` s'appelle `game/custom/i8v11/outils`, `outils/porsche` s'appelle `game/custom/porsche/outils`, `outils/plaques_krm` s'appelle `plaques_krm` à la racine, les autres gardent leur nom.

## Défauts connus

- Une lame noire apparaît par moments près des essuie-glaces. Cause pas encore trouvée.
- Audi RS6 : les couleurs du logo et de la plaque sortent grises.

## Pas dans ce dépôt

Archives et données du jeu, modèles 3D (liens ci-dessus), logos et textures des marques, programmes compilés.

Licence [MIT](LICENSE) sur mon travail : garde mon nom, Rim-K06510. Le reste : [CREDITS.md](CREDITS.md)
