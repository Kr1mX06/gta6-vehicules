# Vraies voitures dans GTA VI (PS5)

Travail de Krimo, construit sur [VI-VehicleMods](https://github.com/sainsaji/VI-VehicleMods) de **sainsaji**. Tout son historique est gardé dans ce dépôt, et son mode d'emploi est dans [README_VI-VehicleMods.md](README_VI-VehicleMods.md).

| Voiture | Remplace | Modèle 3D |
|---|---|---|
| BMW i8 2015 | Coquette | [JaDin854040565, d'après vecarz](https://sketchfab.com/3d-models/95fba3ee763a4bb286ed30a5c1650326) |
| Porsche 911 Carrera S Cabriolet 2019 | Comet S2 Cabrio | [Ddiaz Design](https://sketchfab.com/3d-models/7d3b9ae0f8014d58a9e8547b5c29aef9) |

## Ajouté ici

| Où | Quoi |
|---|---|
| `tools/import/` | ajustement des pièces, faces visibles, jours fermés, retouches i8, os et pièces |
| `tools/import/models/`, `profiles/` | fiches i8 et 911, voitures Coquette et Comet S2 |
| `tools/patches/openrage/0004-…` | correctif openrage |
| `tools/console/pose_*.sh` | pose sur la PS5 et retour arrière. Adresse à donner : `PS5_HOST=... sh pose_...` |
| `outils/porsche`, `outils/i8` | scripts de fabrication (lettres, blasons, feux, plaque, rendus) |
| `outils/*.sh`, `openrage-wsl.cmd` | compiler les outils sous WSL, sans Docker |
| `menu/vraies.patch` | page « Vraies voitures » du [menu CHAMPION](https://github.com/Kr1mX06/gta6-menu-champion) |
| `liste_vraies_voitures.md` | 51 modèles repérés pour la suite |

Les scripts de `outils/` attendent le projet dans `C:\ps5-autoloader\krims-menu\vimod` et leurs fichiers dans `game/custom/`.
Copie du 24/12/2026 : les intérieurs sont encore en cours.

## Pas dans ce dépôt

Archives et données du jeu, modèles 3D (liens ci-dessus), logos et textures des marques, programmes compilés.

Auteurs : [CREDITS.md](CREDITS.md)
