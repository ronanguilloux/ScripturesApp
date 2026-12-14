# TODO — travaux en attente

**Statut : backlog, au 13 décembre 2026.** Liste à reprendre de session en session, avec un agent ou à la main. Chaque tâche est autonome : contexte, fichiers, critère de fin. Cochez ou supprimez une tâche quand elle est faite.

## Règles à respecter dans toutes les tâches

- **Droits d'auteur.** Ce dépôt est **public**. Aucun texte ni aucune note d'une Bible sous droits (TOB, BJ, NAV, NRSV/Oxford) ne doit y entrer. Les jeux Text-Fabric vont dans `~/text-fabric-data/<SOURCE>/1.0/`, les notes dans `~/text-fabric-data/<SOURCE>/notes/`. `src/references_db.py` lit `~/text-fabric-data/*/notes/references_*.json` (`USER_NOTES_GLOB`). Les index de recherche BJ/TOB vont dans `~/text-fabric-data/indexes/`. `.gitignore` bloque `data/references_*_tob.json`, `data/references_*_noab.json`, `data/cross_refs_by_book/`, `data/french_index.json` et `data/bible_vectors.pkl*`.
- **Tests.** `.venv/bin/python -m pytest -q` (environ 3 minutes, 115 tests au 13/12/2026). Les tests n'ont pas accès à `~/text-fabric-data/*/notes/` (`extra_glob` non passé) : il faut le préserver.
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

### 2.1 Noms des livres en anglais quand on lit la NRSV
- `SearchBibleUseCase._localize_ref` (`src/application/use_cases/search.py`, vers la ligne 55) affiche toujours le nom TOB (« Genèse 2:4-6 »), même avec `-t nrsv` ou `-s noab`. L'en-tête du verset gère déjà l'anglais (`src/cli.py`, `is_english_active`).
- **Fini quand :** `biblecli "Gen 1:1" -t nrsv -c -s noab` affiche « Genesis 2:4-6 », et que l'affichage français ne change pas.

### 2.2 Plages entre deux chapitres non récupérées avec `-f`
- Dans `search.py` (vers la ligne 397), le mode `crossref_full` ne récupère le texte que si `c_s == c_e`. Les notes Oxford produisent beaucoup de cibles `GEN.1.1-GEN.2.3`.
- **À faire :** gérer les plages entre chapitres, avec un plafond de versets affichés pour éviter les pavés (par exemple : premier verset suivi de « … »).

### 2.3 Renvois TOB (FR) et Oxford (EN) mélangés sans `-s`
- Depuis `--study` (13/12/2026), le texte des notes Oxford n'est plus dans `references_*_noab.json`, qui ne garde que leurs renvois : `-c` ne mélange plus de notes anglaises aux notes TOB. Restent les renvois, agrégés sans indication de source. Piste : préfixer chaque renvoi par sa source, ou filtrer selon la langue affichée.
- `biblecli intertext` (`src/application/use_cases/intertext.py`, `load_all(scope='nt')`) charge aussi les renvois Oxford. Vérifier que c'est voulu : l'analyse était pensée pour la TOB.
- L'app propose TOB / OpenBible / Toutes comme source des renvois, pas `noab` (voir 3.1).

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
  - `src/application/services.py` contient du code mort qui duplique ces correspondances (voir 4.3) : le supprimer plutôt que le modifier.
- **À trancher :** la NRSV est sous droits, et donc absente chez qui ne l'a pas installée. Faut-il alors revenir à la Berean, ou ne rien afficher en indiquant comment installer la NRSV ?
- **Fini quand :** `-t en` (CLI), le bouton EN (app) et `tr=en` (API) affichent la NRSV, pour l'AT comme pour le NT. Les noms de livres suivent alors (voir 2.1).

## 4. Données et petites corrections

### 4.1 Vérifier les noms français des apocryphes
- Ajoutés le 13/12/2026 dans `data/bible_books.json` (copie identique dans `macos/Sources/BibleApp/Resources/bible_books.json`). Les noms français ont été choisis sans source de référence : `3 Esdras`/`3 Esd` pour 1 Esdras, `4 Esdras`/`4 Esd` pour 2 Esdras, `Lt Jr`, `Az`, `Suz`, `Pr Ma`, `Est gr`, `3 M`, `4 M`.
- **À faire :** les confronter aux abréviations de la TOB 2010, puis corriger les deux copies et `tests/test_book_normalizer.py::test_apocrypha_references`.

### 4.2 `Sir 1:1 -t fr` ne renvoie rien
- La TOB ne renvoie aucun verset du Siracide, et sans doute pas d'autres deutérocanoniques non plus. Le problème est antérieur à la NRSV. À regarder dans `TextFabricAdapter._get_tob_verse` (correspondance des noms de livres TOB).

### 4.3 Code mort dans `src/application/services.py`
- Seul `AdapterFactory` est encore importé (`src/cli.py`, `scripts/maintenance/semantic_indexer.py`, `scripts/build/build_greek_index.py`). Le reste duplique `use_cases/search.py` et `find.py`. À supprimer après vérification de chaque appelant.

### 4.4 Qualité des notes Oxford (faible priorité)
Le rapport de `convert_nrsv_epub.py` donne les chiffres. Défauts connus :
- 46 renvois ou débuts de note visent un verset absent de la NRSVue (coquilles de l'édition, numérotation hébraïque). Notamment `PS2.151.x` : les notes du Ps 151 citent « 151.1 », alors que le livre `PS2` n'a qu'un chapitre 1.
- Environ 60 sous-lemmes sans gras dans l'EPUB (Psaumes, Genèse, Marc…) restent dans le texte de leur note parente. Il faudrait les découper sur le motif `. N: ` dans le texte.
- Environ 280 renvois écrits en texte brut, sans lien, ne sont pas extraits.
- 7 lemmes sans verset (étiquettes de chiasme en Lévitique, « The shorter ending: » en Marc, « [36]: » en Luc).
- Non extraits : introductions des livres, encadrés (`div.hr`), articles généraux (Ch86–93). On pourrait les ajouter avec `kind: "intro"` ou `"essay"`.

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
