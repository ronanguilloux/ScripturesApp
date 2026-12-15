# TODO — travaux en attente

**Statut : backlog, au 13 décembre 2026.** Liste à reprendre de session en session, avec un agent ou à la main. Chaque tâche est autonome : contexte, fichiers, critère de fin. Cochez ou supprimez une tâche quand elle est faite.

## Règles à respecter dans toutes les tâches

- **Droits d'auteur.** Ce dépôt est **public**. Aucun texte ni aucune note d'une Bible sous droits (TOB, BJ, NAV, NRSV/Oxford) ne doit y entrer. Les jeux Text-Fabric vont dans `~/text-fabric-data/<SOURCE>/1.0/`, les notes dans `~/text-fabric-data/<SOURCE>/notes/`. `src/references_db.py` lit `~/text-fabric-data/*/notes/references_*.json` (`USER_NOTES_GLOB`). Les index de recherche BJ/TOB vont dans `~/text-fabric-data/indexes/`. `.gitignore` bloque `data/references_*_tob.json`, `data/references_*_noab.json`, `data/cross_refs_by_book/`, `data/french_index.json` et `data/bible_vectors.pkl*`.
- **Tests.** `.venv/bin/python -m pytest -q` (environ 3 minutes, 119 tests au 15/12/2026). Les tests n'ont pas accès à `~/text-fabric-data/*/notes/` (`extra_glob` non passé) : il faut le préserver.
- **Commits.** Pas de commit direct sur `main` sans demande explicite de l'utilisateur. Ne jamais pousser ni réécrire l'historique sans son accord.
- **Contexte NRSV.** Voir [ADD_SOURCES.md, section 4](../usage/ADD_SOURCES.md#4-the-new-oxford-annotated-bible-nrsv-updated-edition-nrsv) et `scripts/converters/convert_nrsv_epub.py` : NRSV = NRSV Updated Edition, tirée de *The New Oxford Annotated Bible*, 6e éd., avec ses notes d'étude, source de renvois `noab`.

---

## 0. À faire par l'utilisateur

### 0.1 Demander au support GitHub de purger les anciens commits
- Le 14/12/2026, l'historique a été réécrit (`git filter-repo --invert-paths`, puis push forcé) pour retirer `tob_tf/`, `data/tob.txt`, `tob_errors_list.txt`, `data/references_{nt,ot}_tob.json`, `data/cross_refs_by_book/tob/`, `data/french_index.json` et `data/bible_vectors.pkl.gz`. Une sauvegarde locale de l'ancien historique est dans `~/ScripturesApp-backup-2026-12-14.git` : elle contient ces fichiers, ne jamais la pousser.
- GitHub garde `refs/pull/3/head` (PR #3, fusionnée), qui pointe vers les anciens commits, ainsi que leurs vues en cache. Seul le support peut les supprimer : formulaire « Removing sensitive data » (docs.github.com, *Removing sensitive data from a repository*), en citant le dépôt `ronanguilloux/ScripturesApp` et la PR #3.
- **Fini quand :** `git ls-remote origin` n'affiche plus `refs/pull/3/head`.

---

## 2. Affichage des renvois

### 2.1 Renvois TOB (FR) et Oxford (EN) mélangés sans `-s`
- Depuis `--study` (13/12/2026), le texte des notes Oxford n'est plus dans `references_*_noab.json`, qui ne garde que leurs renvois : `-c` ne mélange plus de notes anglaises aux notes TOB. Restent les renvois, agrégés sans indication de source. Piste : préfixer chaque renvoi par sa source, ou filtrer selon la langue affichée.
- `biblecli intertext` (`src/application/use_cases/intertext.py`, `load_all(scope='nt')`) charge aussi les renvois Oxford. Vérifier que c'est voulu : l'analyse était pensée pour la TOB.
- L'app propose TOB / OpenBible / Toutes comme source des renvois, pas `noab` (voir 3.1).

### 2.2 Longues plages dans un même chapitre avec `-f`
- Une plage entre deux chapitres n'affiche que son premier verset suivi de « … » (15/12/2026). Une plage dans un même chapitre s'affiche en entier : `Genesis 5:1-28` donne 28 versets. Appliquer le même plafond si c'est gênant.

## 3. NRSV ailleurs que dans `biblecli`

### 3.1 App macOS et API
- Non vérifié. Le code commun gère `NRSV` (adaptateur, use cases), mais l'interface Swift a peut-être une liste de traductions écrite en dur (`macos/Sources/BibleApp/Views/ReadView.swift`, `SettingsView.swift`). Il faut aussi vérifier les sources de renvois proposées (`crossRefSource`).
- **Fini quand :** on peut lire la NRSV et filtrer les renvois `noab` depuis l'app, et que l'API renvoie la NRSV pour `translations=nrsv`.

### 3.2 Recherche plein texte en anglais
- `biblecli find` ne cherche qu'en grec ou en français (`french_worker.py`, `choices=["bj", "tob"]`). L'index sémantique (`scripts/maintenance/semantic_indexer.py`) ne couvre que TOB et BJ.
- **À faire :** ajouter un index anglais NRSV, stocké hors du dépôt dans `~/text-fabric-data/indexes/`, comme `french_index.json`.

### 3.3 Proposer la NRSV comme traduction anglaise partout, à la place des gloses Berean
- **Décision du 14/12/2026 :** la traduction anglaise proposée doit être la NRSV, et non plus la Berean Interlinear Bible (`N1904_EN`, des gloses mot à mot du grec, NT seulement : pour l'AT, `-t en` n'affiche rien). Cela vaut pour le CLI, l'app Swift et l'API.
- Où `en` est relié à `N1904_EN` :
  - CLI et use cases : `src/application/use_cases/search.py` (construction de `candidates`, vers les lignes 220, 266 et 447), `src/application/use_cases/find.py:81`, et le texte d'aide de `src/cli.py`, qui liste « English Berean Interlinear Bible ».
  - Adaptateur : `src/adapters/text_fabric_adapter.py` (`version="N1904_EN"`, vers les lignes 267, 366, 898 et 1000). Vérifier si ces gloses servent ailleurs, par exemple pour l'analyse des mots grecs, avant de les retirer.
  - App Swift : `macos/Sources/BibleApp/Views/ReadView.swift:72` (`Toggle("EN")`).
  - API : `src/api/main.py`, paramètre `tr`.
- **Décision du 15/12/2026 :** la NRSV est sous droits, donc absente chez qui ne l'a pas installée. Dans ce cas, revenir à la Berean (`N1904_EN`) quand `~/text-fabric-data/NRSV/` n'existe pas.
- **Fini quand :** `-t en` (CLI), le bouton EN (app) et `tr=en` (API) affichent la NRSV, pour l'AT comme pour le NT, et la Berean quand la NRSV n'est pas installée. Les noms de livres suivent déjà : `SearchBibleUseCase` passe en anglais dès que `en` ou `nrsv` est demandé sans `fr`.

## 4. Données et petites corrections

### 4.1 Finir d'aligner les noms français sur la TOB 2010
- Fait le 15/12/2026 dans `data/bible_books.json` et sa copie `macos/Sources/BibleApp/Resources/bible_books.json`, d'après les tableaux TOB/BJ fournis par l'utilisateur (non vérifiés sur l'imprimé). Libellés `Tobit` et `Siracide`. Sigle `Pr Man`. Néhémie : sigle BJ `Né` en premier, pour les marges, et `Ne` (TOB) accepté en saisie. Formes TOB acceptées en saisie : `Es`, `Nahoum`, `Habaquq`, `Qohélet`, ainsi que `Tobie` et `Ecclésiastique`. Test : `tests/test_book_normalizer.py::test_tob_2010_names`.
- **Table de référence :** `docs/reference/book_names_editions.json` (82 entrées, fournie par l'utilisateur le 15/12/2026). Elle donne pour chaque livre ses noms BJ, TOB 2010 et NRSVue, et ses codes BJ, TOB, USFM et OSIS. `tests/test_book_normalizer.py::test_every_name_of_the_reference_table_resolves` vérifie que chacun de ces noms et codes mène au bon livre.
- Fait aussi le 15/12/2026 : `normalize_reference` essaie d'abord le nom le plus long, sans limite de mots (« Cantique des cantiques 1:1 », « 1re lettre aux Corinthiens 2:3 »). Formes ajoutées en saisie : noms BJ (Isaïe, L'Ecclésiaste, L'Ecclésiastique, La Sagesse), « Maccabées », titres des lettres du NT (« Épître aux… », « Lettre aux… »), noms NRSVue (« Wisdom of Solomon », « Additions to Esther »), codes OSIS (`Matt`, `Phlm`, `1John`-`3John`, `AddPs`) et USFM (`EZK`, `JOL`, `NAM`).
- **Reste à faire :**
  - Libellés anglais différents de la NRSVue : `Esther (Greek)` contre « Additions to Esther », `Wisdom` contre « Wisdom of Solomon ». Le libellé anglais sert aussi de clé interne (`code_to_n1904`, recherche de livres dans la LXX) : vérifier ces usages avant de le changer.
  - « Macchabées » devient « Maccabées » (orthographe de la BJ et de la TOB). Ces livres ne sont pas dans le jeu TOB installé, on peut donc changer ce libellé sans attendre la régénération.
  - Le champ `bj` de `bible_books.json` reproduit les titres de l'EPUB BJ (« Premier livre de Samuel », « Epître », « Théssaloniciens ») pour `convert_bj_epub.py`. Ne pas le corriger d'après la table.
  - Libellés des livres présents dans le jeu TOB installé : `Ésaïe` est juste ; `Habacuc` devient `Habaquq`, `Nahum` devient `Nahoum`, `Ecclésiaste` devient `Qohélet`, `Lamentations de Jérémie` devient `Lamentations`, `Cantique des Cantiques` devient `Cantique des cantiques`. Ces libellés servent de clés dans `book.tf` (`_get_tob_verse`) : les changer en même temps que la régénération du jeu (4.2), pas avant.
  - La TOB a un seul livre « Daniel grec » (`Dn gr`). Le code découpe ces ajouts comme la NRSV, avec les codes USFM `S3Y` (`Az`, OSIS `PrAzar`), `SUS` (`Suz`, OSIS `Sus`) et `BEL` (`Bel`, OSIS `Bel`). USFM a aussi `DAG` (OSIS `AddDan`) pour Daniel grec d'un seul tenant. Au moment de régénérer la TOB (4.2), il faut choisir : charger `Dn gr` en `DAG` ou le découper en `S3Y`/`SUS`/`BEL`. Vérifier d'abord la numérotation des chapitres de `Dn gr` dans la TOB.
  - Esdras, déjà en place : la TOB suit la Vulgate (`3 Esd`, `4 Esd`), USFM et OSIS suivent l'usage anglais (`1ES`/`1Esd`, `2ES`/`2Esd`). `1ES` s'affiche « 3 Esdras » et `2ES` « 4 Esdras » (`test_apocrypha_references`).
  - Psaume 151 : le sigle TOB est `Ps 151`. La saisie `Ps 151:1` marche déjà (cas particulier dans `BookNormalizer`), mais la marge affiche `Ps151 1:1`.
  - Sigles différents de ceux de la BJ : la TOB écrit `Es` (BJ : `Is`) et `Jude` (BJ : `Jd`). Les marges gardent la convention BJ (`code_to_fr_abbr`).

### 4.2 `Sir 1:1 -t fr` ne renvoie rien
- **Cause (15/12/2026) :** la TOB 2010 contient bien le Siracide, les autres deutérocanoniques catholiques et les six livres orthodoxes. C'est le jeu Text-Fabric TOB installé (`~/text-fabric-data/TOB/1.0/`) qui est incomplet : 65 livres seulement, sans aucun deutérocanonique et sans Nahum. Il a sans doute été produit à partir d'une édition ou d'une extraction réduite. Le code n'y est pour rien. `epubs/input/TOB/` est vide : il faut l'EPUB de la TOB complète pour régénérer le jeu.
- **Attention avant de relancer `scripts/converters/convert_tob_epub.py` :** il écrit des codes (`GEN`) dans `book.tf`, alors que `TextFabricAdapter._get_tob_verse` cherche les noms français (« Genèse »). Le jeu installé ne vient donc pas de ce script tel quel. Corriger le script (noms français tirés de `data/bible_books.json`) avant de l'utiliser. Ajouter aussi à `TOB_PREFIX_TO_CODE` les livres orthodoxes et les suppléments grecs (Lettre de Jérémie, Esther grec, Daniel grec, 3-4 Esdras, 3-4 Maccabées, Prière de Manassé, Ps 151), selon les préfixes de fichiers de l'EPUB.
- **Fini quand :** `biblecli "Sir 1:1" -t fr` et `biblecli "Na 1:1" -t fr` affichent le texte TOB.

### 4.3 Qualité des notes Oxford (faible priorité)
Le rapport de `convert_nrsv_epub.py` donne les chiffres. Défauts connus :
- 46 renvois ou débuts de note visent un verset absent de la NRSVue (coquilles de l'édition, numérotation hébraïque). Notamment `PS2.151.x` : les notes du Ps 151 citent « 151.1 », alors que le livre `PS2` n'a qu'un chapitre 1.
- Environ 60 sous-lemmes sans gras dans l'EPUB (Psaumes, Genèse, Marc…) restent dans le texte de leur note parente. Il faudrait les découper sur le motif `. N: ` dans le texte.
- Environ 280 renvois écrits en texte brut, sans lien, ne sont pas extraits.
- 7 lemmes sans verset (étiquettes de chiasme en Lévitique, « The shorter ending: » en Marc, « [36]: » en Luc).
- Non extraits : introductions des livres, encadrés (`div.hr`), articles généraux (Ch86–93). On pourrait les ajouter avec `kind: "intro"` ou `"essay"`.

### 4.4 Codes de livres non USFM : `EZE`, `JOE`, `NAH`
- `data/bible_books.json` utilise `EZE`, `JOE` et `NAH` là où USFM dit `EZK`, `JOL` et `NAM`. Les convertisseurs (TOB notamment) produisent, eux, les codes USFM. `BookNormalizer.OT_BOOKS` accepte les deux formes pour éviter les erreurs, mais un renvoi `EZK.1.1` ne trouve ni son nom ni son rang canonique (`code_to_*`, `book_order`).
- Les anciens codes apparaissent dans 7 à 8 fichiers (`data/`, `src/`, `tests/`, `macos/Sources/`), dont les fichiers de renvois `data/references_*.json` et ceux de `~/text-fabric-data/*/notes/`.
- **À faire :** passer aux codes USFM partout, renvois compris, puis retirer les alias de `OT_BOOKS`.
- **Fini quand :** `grep -rE '"(EZE|JOE|NAH)[."]'` ne trouve plus rien, et les tests passent.

### 4.5 Raccourci `bin/nrsv` (optionnel)
- Sur le modèle de `bin/bj`, avec `-t nrsv` au lieu de `-b bj`. À faire seulement si l'utilisateur s'en sert souvent.

## 5. Veille

### 5.1 Étudier le projet Testimonia
- Dépôt : https://github.com/sammyboi1801/testimonia. Ajouté au TODO le 14/12/2026, pas encore lu.
- **À faire :** faire l'inventaire de ses fonctionnalités, les comparer à celles de `biblecli`, de l'app et de l'API, et repérer ce qu'on pourrait reprendre. Vérifier sa licence avant de reprendre du code ou des données, et ne rien importer de sous droits (voir les règles en tête de ce fichier).
- **Fini quand :** une liste des fonctionnalités à reprendre est rédigée, chacune avec son intérêt et une estimation d'effort, et les plus utiles sont ajoutées à ce TODO comme tâches à part entière.

### 5.2 Pistes de sources pour le texte grec du NT
Pistes exploratoires notées le 14/12/2026, aucune n'est vérifiée. Pour chacune, lire la licence avant toute intégration : le texte NA28/UBS5 est sous droits.
- **Reconstituer le NA28/UBS5 :** jeu de données TAGNT de [STEPBible/STEPBible-Data](https://github.com/STEPBible/STEPBible-Data). Chaque ligne indique dans quelles éditions le mot apparaît. Filtrer sur les balises NA28 donnerait le texte exact avec son analyse grammaticale. Vérifier si la licence de TAGNT (CC BY) permet de redistribuer ce texte, ou seulement de le reconstituer localement dans `~/text-fabric-data/`.
- **Script ou application rapide :** [morphgnt/sblgnt](https://github.com/morphgnt/sblgnt) ou [eliranwong/OpenGNT](https://github.com/eliranwong/OpenGNT). Leurs formats tabulaires sont propres, bien documentés et se lisent directement en Python ou en JavaScript. Une copie Text-Fabric de la SBLGNT existe déjà localement (`~/text-fabric-data/github/CenterBLC/SBLGNT/`), mais le code ne s'en sert pas.
- **Analyse linguistique avancée (Python, Pandas) :** le format Text-Fabric de CenterBLC, conçu pour les requêtes syntaxiques et statistiques. Le projet charge déjà la Nestle 1904 sous ce format (`use("CenterBLC/N1904")` dans `src/adapters/text_fabric_adapter.py`). La piste consiste donc à exploiter davantage ses traits syntaxiques, pas à ajouter une nouvelle source.
- **Fini quand :** chaque piste est retenue ou écartée, avec sa raison, et celles qui sont retenues deviennent des tâches.
