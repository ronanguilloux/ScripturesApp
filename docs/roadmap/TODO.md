# TODO — travaux en attente

**Statut : backlog, au 13 décembre 2026.** Liste à reprendre de session en session, avec un agent ou à la main. Chaque tâche est autonome : contexte, fichiers, critère de fin. Cochez ou supprimez une tâche quand elle est faite.

## Règles à respecter dans toutes les tâches

- **Droits d'auteur.** Ce dépôt est **public**. Aucun texte ni aucune note d'une Bible sous droits (TOB, BJ, NAV, NRSV/Oxford) ne doit y entrer. Les jeux Text-Fabric vont dans `~/text-fabric-data/<SOURCE>/1.0/`, les notes dans `~/text-fabric-data/<SOURCE>/notes/`. `src/references_db.py` lit `~/text-fabric-data/*/notes/references_*.json` (`USER_NOTES_GLOB`). `.gitignore` bloque `data/references_*_tob.json`, `data/references_*_noab.json` et `data/cross_refs_by_book/`.
- **Tests.** `.venv/bin/python -m pytest -q` (environ 3 minutes, 115 tests au 13/12/2026). Les tests n'ont pas accès à `~/text-fabric-data/*/notes/` (`extra_glob` non passé) : il faut le préserver.
- **Commits.** Pas de commit direct sur `main` sans demande explicite de l'utilisateur. Ne jamais pousser ni réécrire l'historique sans son accord.
- **Contexte NRSV.** Voir [ADD_SOURCES.md, section 4](../usage/ADD_SOURCES.md#4-the-new-oxford-annotated-bible-nrsv-updated-edition-nrsv) et `scripts/converters/convert_nrsv_epub.py` : NRSV = NRSV Updated Edition, tirée de *The New Oxford Annotated Bible*, 6e éd., avec ses notes d'étude, source de renvois `noab`.

---

## 0. En cours : à terminer d'abord

### 0.1 Commiter et pousser le déplacement des notes TOB hors du dépôt
- **État au 13/12/2026 :** les notes TOB ont été copiées à l'identique dans `~/text-fabric-data/TOB/notes/` (`references_{nt,ot}_tob.json` et `by_book/*_notes.min.json`), puis retirées du dépôt avec `git rm`. Ces changements **ne sont pas commités** : vérifier avec `git status`. Les modifications vont avec : `.gitignore`, les 3 scripts de `scripts/tob_fixies/`, `ADD_SOURCES.md` (section TOB, étape 6), `README.md` et `docs/roadmap/INTERTEXTUALITE.md`.
- **Vérifié :** `-c -s tob` donne une sortie identique avec `PYTHONHASHSEED=0`. `intertext Mc` donne les mêmes lignes dans un autre ordre (ordre de chargement des fichiers). Les tests passent.
- **À faire :** demander à l'utilisateur, puis commiter (message `chore: Move TOB notes out of the public repository`) et pousser.
- **Fini quand :** `git ls-files data | grep -i tob` ne renvoie rien sur `origin/main`.

### 0.2 Retirer les données sous droits de l'historique git — **décision de l'utilisateur requise**
- Même retirés de `main`, ces fichiers restent dans l'historique public : `data/references_*_tob.json`, `data/cross_refs_by_book/tob/` et, si 0.3 est fait, `data/french_index.json` et `data/bible_vectors.pkl.gz`.
- Il faudrait `git filter-repo --path … --invert-paths`, puis un push forcé. C'est **irréversible** et cela casse les clones et forks existants. Les copies déjà indexées ou clonées par des tiers ne disparaissent pas pour autant.
- Ne rien faire sans un accord explicite de l'utilisateur pour cette opération précise.

### 0.3 Sortir du dépôt le texte intégral TOB/BJ
- `data/french_index.json` (21 Mo) contient le texte intégral de la BJ (34 671 versets) et de la TOB (31 094). `data/bible_vectors.pkl.gz` embarque le texte des versets TOB (champ `metadata[].text`), à côté des embeddings. Les deux fichiers sont suivis par git. C'est plus sensible que les notes.
- Fichiers concernés : `scripts/build/build_french_index.py` (sortie), `src/application/workers/french_worker.py:98` (lecture de `data/french_index.json`), `scripts/maintenance/semantic_indexer.py` et `src/application/semantic_search.py` / `src/api/semantic_search.py` (vecteurs).
- **À faire :** déplacer vers `~/text-fabric-data/<SOURCE>/` (ou `~/text-fabric-data/indexes/`), adapter les chemins avec un repli clair si le fichier manque, l'ajouter au `.gitignore`, documenter la régénération dans `ADD_SOURCES.md`.
- **Fini quand :** `biblecli find "Dieu" -b tob` et la recherche sémantique fonctionnent à partir du nouvel emplacement, les tests passent, et ces fichiers ne sont plus suivis.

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
- **À faire :** ajouter un index anglais NRSV, stocké hors du dépôt (voir 0.3).

### 3.3 `-t en` pour l'Ancien Testament
- `-t en` désigne la Berean Interlinear Bible (N1904_EN), qui ne couvre que le NT : pour l'AT, rien ne s'affiche. On pourrait basculer sur la NRSV pour l'AT quand elle est installée (`search.py`, construction de `candidates`).

## 4. Données et petites corrections

### 4.1 Vérifier les noms français des apocryphes
- Ajoutés le 13/12/2026 dans `data/bible_books.json` (copie identique dans `macos/Sources/BibleApp/Resources/bible_books.json`). Les noms français ont été choisis sans source de référence : `3 Esdras`/`3 Esd` pour 1 Esdras, `4 Esdras`/`4 Esd` pour 2 Esdras, `Lt Jr`, `Az`, `Suz`, `Pr Ma`, `Est gr`, `3 M`, `4 M`.
- **À faire :** les confronter aux abréviations de la TOB 2010, puis corriger les deux copies et `tests/test_book_normalizer.py::test_apocrypha_references`.

### 4.2 `Sir 1:1 -t fr` ne renvoie rien
- La TOB ne renvoie aucun verset du Siracide, et sans doute pas d'autres deutérocanoniques non plus. Le problème est antérieur à la NRSV. À regarder dans `TextFabricAdapter._get_tob_verse` (correspondance des noms de livres TOB).

### 4.3 Code mort dans `src/application/services.py`
- Seul `AdapterFactory` est encore importé (`src/cli.py`, `src/application/indexer.py`). Le reste duplique `use_cases/search.py` et `find.py`. À supprimer après vérification de chaque appelant.

### 4.4 Qualité des notes Oxford (faible priorité)
Le rapport de `convert_nrsv_epub.py` donne les chiffres. Défauts connus :
- 46 renvois ou débuts de note visent un verset absent de la NRSVue (coquilles de l'édition, numérotation hébraïque). Notamment `PS2.151.x` : les notes du Ps 151 citent « 151.1 », alors que le livre `PS2` n'a qu'un chapitre 1.
- Environ 60 sous-lemmes sans gras dans l'EPUB (Psaumes, Genèse, Marc…) restent dans le texte de leur note parente. Il faudrait les découper sur le motif `. N: ` dans le texte.
- Environ 280 renvois écrits en texte brut, sans lien, ne sont pas extraits.
- 7 lemmes sans verset (étiquettes de chiasme en Lévitique, « The shorter ending: » en Marc, « [36]: » en Luc).
- Non extraits : introductions des livres, encadrés (`div.hr`), articles généraux (Ch86–93). On pourrait les ajouter avec `kind: "intro"` ou `"essay"`.

### 4.5 Raccourci `bin/nrsv` (optionnel)
- Sur le modèle de `bin/bj`, avec `-t nrsv` au lieu de `-b bj`. À faire seulement si l'utilisateur s'en sert souvent.
