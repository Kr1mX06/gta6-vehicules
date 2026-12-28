# Refaire une voiture de zéro

Marche à suivre complète, sans les anciens fichiers. Remplace une voiture du jeu par une vraie voiture (GLB). En ajouter une en plus n'est pas possible avec cette méthode.

Jeu : GTA VI `PPSA38500`, version **01.002.001**. Autre version : autres positions et autres sommes, tout est à relever de nouveau.

## 1. Ce qu'il faut

- PS5 avec HEN, serveur FTP (port 2121), [ShadowMount+](https://github.com/drakmor/ShadowMountPlus) 1.7beta12 ou plus.
- Windows, Git Bash, WSL Ubuntu 24.04, Python avec `requirements.txt` et Pillow, Blender (5.3.1 utilisé), environ 10 Go libres.
- Le dépôt **dans `C:\ps5-autoloader\krims-menu\vimod`** : les scripts ont ce chemin écrit dedans. Ailleurs, le remplacer partout.

```sh
git clone https://github.com/Kr1mX06/gta6-vehicules /c/ps5-autoloader/krims-menu/vimod
cd /c/ps5-autoloader/krims-menu/vimod
bash outils/installe.sh          # remet les scripts dans game/custom, bin, third_party
cp vimod.env.example vimod.env   # y mettre l'adresse de la PS5
export PS5_HOST=<adresse PS5>    # les scripts de pose et de copie la lisent aussi
export PYTHONUTF8=1 OPENRAGE=C:/ps5-autoloader/krims-menu/vimod/bin/openrage-wsl.cmd
unset VIMOD_RAW                  # même vide, elle compte comme active et casse l'import
```

Outils à compiler une fois :

| Outil | Comment |
|---|---|
| `bin/openrage-cli` (archives et images du jeu) | cloner openrage au commit écrit dans `tools/build-openrage.sh`, appliquer `tools/patches/openrage/*.patch`, puis `third_party/build_openrage_wsl.sh` dans WSL. Ou tout avec Docker : `tools/build-openrage.sh` |
| `bin/libSceAmpr.sprx` (fait lire nos fichiers au jeu) | pareil avec `tools/build-ampr-emu.sh` et `third_party/build_ampr_wsl.sh`, SDK dans `/opt/ps5-payload-sdk` |

**Compiler `libSceAmpr` sans journal** (`AMPR_DEBUG_LOG=0`). Avec le journal, GTA plantait au lancement, 5 fois sur 5. Le script Docker d'origine l'active : le changer.

Première installation sur la console (index et `libSceAmpr`) : [docs/importing-cars.md](docs/importing-cars.md), partie « One-time setup ».

## 2. Choisir la place

Une vraie voiture prend la place d'une voiture du jeu. Regarder, dans cet ordre :

1. **Empattement** : le modèle est mis à l'échelle de celui du jeu. Petite voiture sur grosse place = voiture géante.
2. **Forme** : même nombre de portes, moteur du même côté. Moteur arrière : dans le jeu l'os `boot` est le capot avant et `bonnet` le capot moteur. Cela se règle avec `ALIAS` dans `env`.
3. **Place** : nombre de sommets et de triangles de chaque emplacement.

Profils déjà faits (`tools/import/profiles/`), positions dans `levels_concat.rpf` :

| Archive | Position | Octets | Profils |
|---|---|---|---|
| `vehicles_cars_super` | 196638881904 | 92142992 | vitello, tempesta, furia |
| `vehicles_cars_c06c9f37` = `vehicles_cars_hyper` | 192432766768 | 90100560 | emerus, thrax, zorrusso |
| `vehicles_cars_sport` | 196090934608 | 370294544 | coquette, comet7, italirsx, rs6 (Jugular) |
| `vehicles_cars_sedan` | 195211042528 | 879892080 | m5 (Schafter V12) |
| `vehicles_cars_compact` | 191803837376 | 74723776 | aucun |
| `vehicles_wheels` | 201012267184 | 797232656 | jantes |

Le nom d'un fichier du jeu est caché sous un nombre : `tools/gta6hash.py` le calcule à partir du nom.

## 3. Copier les fichiers du jeu

Depuis ta propre console, **GTA lancé et en pause**. Une lecture en pleine partie a déjà planté la session.

```sh
python tools/import/import_car.py fetch --donor tempesta   # clés + archive, somme vérifiée
python outils/donneur.py tempesta                          # modèles et sections brutes
```

Archive sans profil : `python tools/console/copie_archive.py <position> <octets> <sortie.rpf>` (reprend si coupé).

Nouvelle place : copier le profil le plus proche, puis changer archive, `fragment` (modèle proche), `mid` (modèle moyen), `axles` (y avant, y arrière, hauteur) et les emplacements. Pour les trouver, `python game/custom/super/slots.py <archive> <proche> <moyen>` donne emplacement, matière, sommets et triangles.

## 4. Préparer le modèle

1. Télécharger le GLB (liens et auteurs : [CREDITS.md](CREDITS.md), [voitures-europe](voitures-europe/README.md)). Noter auteur et licence tout de suite.
2. Le mettre dans `game/custom/super/<nom>/src/`.
3. Écrire quatre petits fichiers, en partant d'une voiture ressemblante :

| Fichier | Rôle |
|---|---|
| `<nom>/env` | `GLB`, `FRAG` et `MID` (modèles du jeu, sans `hash_`), `ARC`, `ESSIEUX`, `ALIAS` |
| `<nom>/outil.json` | `carte`, puis `coupes` : « sommets:triangles » permis par groupe |
| `<nom>/reglages.json` | `profil`, volant, sièges, plafond, sol, position du conducteur, logos (`couleur`), `base` |
| `tools/import/models/<carte>.json` | échelle, sens, objets à jeter, roues, matières → rôles, boîtes des portes, capots et rétros |

- L'avant est vers +Y, le haut vers +Z, en mètres.
- Jeter les objets `Icosphere` : une sphère de 112 m qui bloque la découpe.
- `wheels.objects` doit citer **toutes** les roues et étriers, sinon ils restent soudés à la caisse (roues doubles).
- Portes déjà séparées : facile. Portes soudées à la caisse : voir `italirsx_portes_essai.py` et l'option `door_faces`.

## 5. Fabriquer

```sh
python game/custom/super/voiture.py <nom> tout    # reprend après la dernière étape réussie
python game/custom/super/voiture.py <nom> etat
```

| Étape | Ce qu'elle fait |
|---|---|
| analyse | relève pièces, panneaux, faces visibles, emplacements et matières du jeu |
| decoupe | Blender coupe le GLB en groupes (peinture, noir, verre, feux…) et l'allège |
| groupes | matières de l'habitacle, grain, volant |
| logos | place les écussons |
| limites | vérifie sommets, triangles et matières contre la voiture du jeu |
| assemble | écrit dans l'archive, charnières, volant, sièges, os |
| controle | relit l'archive finie : taille exacte et somme |
| rendu | images de contrôle dans `<nom>/rendu/planche.png` |

`limites` dit TROP : baisser `coupes`. Journaux : `<nom>/journal/`. Une seule fabrication à la fois : Blender et openrage remplissent la mémoire.

**Plusieurs voitures dans une archive** : `"base"` dans `reglages.json` donne l'archive finie de la voiture d'avant. Ordre utilisé : Aventador → F8 → Huracán ; Senna → Divo → Pagani. Refaire une base oblige à refaire les suivantes. Pour mélanger des archives déjà finies : `outils/porsche/greffe.py` (BMW + Porsche) et `outils/i8v13/greffe.py` (SF90 + Porsche + BMW).

**Finitions après chaque assemblage** : `game/custom/finit.sh super|hyper`, puis `laque.py <super|hyper> ecrit`. `sport_bmw.sh` pour l'archive sport, `super/tout_refaire.sh` pour tout. Environ 1 h 15.

La BMW i8 et la Porsche 911 ont été faites avant cet outil, en plusieurs étapes à la main (`outils/i8`, `outils/porsche`). Pour les refaire de zéro, passer par `voiture.py` avec les profils `coquette` et `comet7` : cela demande d'écrire leurs `env`, `outil.json` et `reglages.json`.

## 6. Logos, peinture, écrans : les `.ttpf`

Un `.ttpf` est un paquet d'images. Celui des voitures : `data/ttdb/vehicles/ttdb_vehicles.ttpf`, 554217472 octets, à copier du jeu par FTP dans `game/donor/`.

```sh
O="cmd //c bin\\openrage-wsl.cmd"
$O ttpf info   game/donor/ttdb_vehicles.ttpf                      # numéro, clé, taille, format
$O ttpf export game/donor/ttdb_vehicles.ttpf sortie --index 610   # image en PNG
$O ttpf replace game/donor/ttdb_vehicles.ttpf "#610" neuf.png -o neuf.ttpf --srgb
```

Sans copier les 554 Mo, une seule image à la fois, dans WSL : `python3 outils/remplace_image.py <paquet ou ftp://…> "#610" neuf.png sortie`. Il donne les octets à changer et leur position (`correctif.json`), et refuse si la taille bouge.

Règles :

- **Même largeur, même hauteur, même format** que l'original. Sinon tout le paquet bouge, et aucun jeu n'a été vu lire un tel paquet.
- `--srgb` pour une image normale. Format sans sRGB : `--linear`, après avoir converti les couleurs (`outils/super/textures_v10.py` le fait).
- Le fichier fini doit peser **exactement** le même nombre d'octets.
- Relire avec `export` et comparer les pixels.
- Vérifier quelles voitures partagent l'image : elles changent toutes.

| Voiture | Image | Couleurs |
|---|---|---|
| BMW i8 (Coquette) | 759 | sRGB |
| Porsche 911 (Comet S2) | 601 | sRGB |
| Aventador (Vitello) | 610 | sRGB |
| F8 (Furia) | 667 | sRGB |
| Huracán (Tempesta) | 392 | sRGB |
| Pagani (Zorrusso) | 758 | sRGB |
| Senna (Emerus) | 748 | linéaire |
| Divo (Thrax) | 591 | linéaire |
| SF90 (Itali RSX) | 180 | linéaire |

Logo invisible ou cassé en jeu : il est dans un emplacement sans image. Il faut une matière avec sa propre image (matière 120) et un os par sommet. `logos_couleur.py` place, `ecu_fin.py` branche l'image, `verif_ecu.py` et `verif_uv.py` contrôlent.

Autres images utiles : reliefs d'origine à aplatir, sinon l'ancien nom reste en creux (264 COQUETTE, 293 PFISTER/COMET, 627), et 435, intérieur de la Coquette, linéaire. Les logos de moyeu sont dans `ttdb_vehicles_loose_*`, pas encore lus.

**Caler le logo** : dans le profil, `ownuv=<emplacement>:<échelle u>,<échelle v>,<décalage u>,<décalage v>`, lu par `transplant_groups.py`. Exemple BMW : `ownuv=1.3:0.5,1,0,0`. Logo faux ou coupé : regarder ce réglage en premier.

La **peinture** n'est pas une image : elle garde la couleur choisie dans le jeu. Peinture terne : usure copiée au hasard, corrigée par `laque.py`. Reflets mous : `normales.py`.

## 7. Jantes

Archive `vehicles_wheels`, la même pour toutes les voitures : **changer une jante la change partout où elle sert**.

`catalogue.py` (voir les jantes) → `extrait.py` (Blender) → `separe.py` → `jante.py <voiture> <jante>` → `openrage rpf9 import` → `relit.py`.

Trop gros : `MARGE=0.98 python jante.py …`. La liste « quelle voiture, quelle jante » n'a pas été trouvée : reconnues sur photos, liste dans `relit.py`. La jante de la BMW n'a pas changé en jeu lors du premier essai.

## Plaque sur une archive finie

Dossier `plaques_krm`, après chaque assemblage : `images.py lit 405 101 392 759 601`, `compose.py`, `images.py neuf 405 101 392 759 601` (images de logos tassées, plaque ajoutée ; chaque `.bin` donne position, taille, puis octets à écrire dans une copie du paquet d'images), `pose_plaque.py <voiture> ecrit`, `base_plaque.py <voiture> ecrit` (recule la plaque du jeu, dans le modèle de base aussi : ailleurs, c'est sans effet), puis `controle.py` et `trous.py <voiture>`. Retour : `annule.py <voiture>`. Archives et images se posent ensemble.

Trois règles, apprises après des plantages :

- **Ordre des sommets** : dans un paquet, chaque nouveau sommet est cité dans l'ordre, sans saut. Un seul trou fige le jeu. `trous.py` doit rendre une liste vide ; `bourrage.py` répare l'i8 et la M5.
- **Jamais de triangle à trois sommets identiques** : le jeu n'en contient aucun. `egaux.py` les remplace.
- **Changer le format d'une image** change aussi ses deux mots de réglage. `entrees.py` montre les bonnes valeurs, `bc1b.py` les applique.

Pièce qui se lève avec le capot par erreur : `recoupe.py` (RS6, SF90), `f8_bord.py` (F8), `eclats.py` (Aventador).

## 8. Vérifier avant de poser

- [ ] Taille de l'archive identique à l'originale, à l'octet près
- [ ] Empattement : roues au centre des passages de roue, pas de triangles de roue restés sur la caisse
- [ ] Portes : chaque paquet de triangles suit un seul os (`tools/import/mots_os.py`), rendu portes ouvertes sans pièce étirée (`ouvre.py`, `ouvert9.py`)
- [ ] Capots : pas de morceau de moteur collé dessus (`capot_net.py`)
- [ ] Triangles : aucun ne cite un sommet à plus de 31 places en arrière (`tools/research/reuse_window.py`). Au-delà, **la puce graphique se bloque et le jeu gèle**
- [ ] Plaque : celle du jeu ne traverse pas la nôtre (`plaques_krm/base_plaque.py`)
- [ ] Planche de rendu regardée : avant, arrière, dedans

## 9. Poser et revenir en arrière

**GTA fermé.** Le script attend, envoie, relit la somme, met l'ancienne version de côté, puis échange.

```sh
bash tools/console/pose_voitures.sh pose 10 super=game/custom/super/tempesta/out/vehicles_cars_super.rpf tex=game/custom/super/tex/textures_v10.ttpf
bash tools/console/pose_voitures.sh retire super
```

`10` = heures d'attente maximum. Il reconnaît « GTA fermé » grâce à l'état écrit par FGNG (`/data/ps5-fg-ng/status.txt`) : sans FGNG, changer la fonction `ferme`.

Les anciens `pose_i8v2` à `v7` et `pose_porsche1`, `2` sont gardés comme historique : leurs archives n'existent plus. Utiliser `pose_voitures.sh`.

Fichiers servis : `/data/homebrew/backports/PPSA38500/`. Le jeu d'origine n'est jamais modifié. Archive jamais servie avant : son chemin et sa taille doivent être dans `ampr_emu.index` (le script l'ajoute).

Tout couper vite, GTA fermé : renommer le dossier `PPSA38500` ci-dessus et retirer `/data/shadowmount/fakelib/libSceAmpr.sprx`.

## 10. Pannes connues

| En jeu | Cause | Remède |
|---|---|---|
| Gel dès que la voiture apparaît | triangle à plus de 31 places | `fix_reuse_window.py`, ou openrage avec le correctif 0004 |
| Lames noires, triangle qui dépasse | pièces sans os | `retouches_i8.py`, `retouches_pieces.py` |
| Porte ou vitre étirée | plusieurs os dans un paquet, ou drapeau manquant | `mots_os.py`, `drapeau_os.py` |
| Capot élastique en roulant | pièce plus grande que sa cage | `fit_cells.py`, `fit_cells_bones.py` |
| Effet pâte à modeler | reflets lissés sur les arêtes, une seule matière | `normales.py`, `matiere.py` |
| Parties blanches ou argentées | matière 23, métal nu | `vraies_matieres.py` (105 dehors, 7 dessous) |
| Phare sans vitre | verre de feu sans reflet | 2e couche dans le verre du pare-brise (`assemble.py`) |
| Volant de travers | l'animation remet l'os `steeringwheel` à sa place | déplacer `steer_parent` avec `move_subtree.py` |
| Archive refusée, « past » ou « not taken back » | une pièce dépasse sa place | moins de triangles dans ce groupe |

De loin et pendant le chargement, le jeu montre la voiture d'origine tant qu'on ne l'a pas remplacée : `loin.py <archive> ecrit`, puis `bas.py <voiture>` et `bas_pose.py <archive>`. À refaire après chaque assemblage.

Certaines corrections ont été contrôlées sur PC mais pas toutes confirmées en jeu. Cette marche à suivre est tirée des scripts et des notes ; elle n'a pas encore été refaite en entier depuis un dossier vide. Essayés le 26/12/2026 : `installe.sh`, et les relevés `slots.py` et `mat.py`, qui redonnent ceux de la Tempesta.

## 11. À garder si tu fais de la place

**Pas dans ce dépôt, et à redessiner si perdu** : images de logos `game/custom/super/*/atlas.png`, `ecussons*.png`, `game/custom/i8v13/*.png`. Quelques Mo : à garder.

**Long à refaire** (environ 1 h 15 de calcul, plus les réglages) : dernières archives posées et dernier `textures_v*.ttpf`.

**Se récupère** : GLB (Sketchfab, tant que l'auteur les laisse), fichiers du jeu (`fetch`, depuis ta console), exports, rendus, dossiers `g_*`, `from`, `raw`, `fen`.

Auteurs des modèles et des outils : [CREDITS.md](CREDITS.md). Fichiers du jeu : ne pas les partager.
