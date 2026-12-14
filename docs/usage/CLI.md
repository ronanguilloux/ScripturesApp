# biblecli — command-line reference

Full reference for the `biblecli` command line (and the `tob` / `bj` shortcuts). Back to the [README](../../README.md).

## Example

Display Genesis 1:1-3 with
- the Masoretic Hebrew (Biblia Hebraica Stuttgartensia),
- the Greek *Septuaginta* (LXX),
- the French TOB,
- the Arabic NAV:

```sh
biblecli "Gn 1:1-3" --tr fr --tr gr --tr hb --tr ar -k
```

Output:
```
Gn 1:1-3
v1. בְּ רֵאשִׁ֖ית בָּרָ֣א אֱלֹהִ֑ים אֵ֥ת הַ שָּׁמַ֖יִם וְ אֵ֥ת הָ אָֽרֶץ
ἐν ἀρχῇ ἐποίησεν ὁ θεὸς τὸν οὐρανὸν καὶ τὴν γῆν 
Au commencement, Dieu créa le ciel et la terre.
فِي الْبَدْءِ خَلَقَ اللهُ السَّمَاوَاتِ وَالأَرْضَ،
v2. וְ הָ אָ֗רֶץ הָיְתָ֥ה תֹ֨הוּ֙ וָ בֹ֔הוּ וְ חֹ֖שֶׁךְ עַל פְּנֵ֣י תְהֹ֑ום וְ ר֣וּחַ אֱלֹהִ֔ים מְרַחֶ֖פֶת עַל פְּנֵ֥י הַ מָּֽיִם
ἡ δὲ γῆ ἦν ἀόρατος καὶ ἀκατασκεύαστος καὶ σκότος ἐπάνω τῆς ἀβύσσου καὶ πνεῦμα θεοῦ ἐπεφέρετο ἐπάνω τοῦ ὕδατος 
La terre était déserte et vide, et la ténèbre à la surface de l'abîme; le souffle de Dieu planait à la surface des eaux,
وَإِذْ كَانَتِ الأَرْضُ مُشَوَّشَةً وَمُقْفِرَةً وَتَكْتَنِفُ الظُّلْمَةُ وَجْهَ الْمِيَاهِ، وَإِذْ كَانَ رُوحُ اللهِ يُرَفْرِفُ عَلَى سَطْحِ الْمِيَاهِ،
v3. וַ יֹּ֥אמֶר אֱלֹהִ֖ים יְהִ֣י אֹ֑ור וַֽ יְהִי אֹֽור
καὶ εἶπεν ὁ θεός γενηθήτω φῶς καὶ ἐγένετο φῶς 
et Dieu dit: «Que la lumière soit!» Et la lumière fut.
أَمَرَ اللهُ: «لِيَكُنْ نُورٌ». فَصَارَ نُورٌ،
```

## Usage

Run `make install` once (see the [README](../../README.md#install)), add `bin/` to your `$PATH`, then call `biblecli`.

Run `biblecli --help`, or `biblecli <command> --help`, for the options of each command.

### Commands

| Command | What it does |
| :--- | :--- |
| `biblecli "<REFERENCE>"` | Displays a passage (implicit `read` command). |
| `biblecli find <QUERY>` | Greek concordance by lemma, or French search in TOB/BJ. |
| `biblecli find septantism -i <BOOK>` | Detects Septuagint text reuse in a NT book or chapter. |
| `biblecli intertext <BOOK>` | Classifies NT → OT links as explicit/non-explicit and literal/non-literal. |
| `biblecli greek <WORD>` | Morphological and syntactic analysis of a Greek word or phrase (OdyCy). |
| `biblecli add …` | Saves a personal cross-reference or note. |
| `biblecli list books` | Lists the supported books. |
| `biblecli start` / `stop` / `restart` | Starts or stops the API server and a debug build of the macOS app. |
| `biblecli generate-openapi` | Regenerates `docs/api/openapi.json`. |

### Basic Commands

Display a New Testament verse from
- Greek New Testament (Nestle 1904),
- and Berean Interlinear Bible (English translation):
```sh
biblecli "Mk 1:1" --tr en --tr gr
```

Output:
```
Mark 1:1
Ἀρχὴ τοῦ εὐαγγελίου Ἰησοῦ Χριστοῦ (Υἱοῦ Θεοῦ). 
[The] beginning of the gospel of Jesus Christ Son of God
```

### Verses, Ranges, Chapters

Display a verse (Greek and French by default):
```sh
biblecli "Jn 1:1"
```

Display a verse range:
```sh
biblecli "Mt 5:1-10"
```

Display an entire chapter:
```sh
biblecli "Mc 5"
```

List all available books:
```sh
biblecli list books
```

### Translations

Use the `-t` or `--tr` option to choose the texts shown. Supported:
- `en`: Berean Interlinear Bible (English glosses, NT),
- `fr`: French, TOB by default, or BJ with `-b bj`,
- `gr`: Greek, Nestle 1904 for the NT, Septuagint for the OT,
- `hb`: Hebrew BHSA (OT),
- `ar`: Arabic NAV,
- `nrsv`: English NRSV Updated Edition, whole Bible with the Apocrypha (needs your own copy of *The New Oxford Annotated Bible*, see [ADD_SOURCES.md](ADD_SOURCES.md#4-the-new-oxford-annotated-bible-nrsv-updated-edition-nrsv)).

When no translation is given, the default depends on the book: Hebrew + Greek + French for the Old Testament, Greek + French for the New Testament.

Other display options:
- `-b tob|bj`: French version (default: TOB).
- `-v N1904|LXX|BHSA`: primary version used for the lookup (default: N1904).
- `-k`: compact display (`vX. Text`); `-K`: text only.

Show only English:
```sh
biblecli "Jn 3:16" -t en
```

Show Arabic (NAV):
```sh
biblecli "Gen 1:1" --tr ar
```

Show the NRSV, alone or beside the Hebrew:
```sh
biblecli "Ps 23" -t nrsv
biblecli "Gen 1:1" -t hb -t nrsv
```

Show English, French and ancient Greek:
```sh
biblecli "Jn 3:16" -t en -t fr -t gr
```

### Lifecycle Management (App & Server)

The macOS app manages its own stack: on launch it starts the API server (uvicorn) and, if installed, an `ngrok http 8000` tunnel, and it stops them on quit. The usual route is `make app`, then Cmd+Space → "Scriptures".

From the terminal, `biblecli` can also start the API server and a debug build of the app (`swift build` + `swift run`):

```sh
biblecli start            # add --detach to give the prompt back
biblecli stop
biblecli restart
```

### Cross-references

The tool supports verse-level cross-references from [OpenBible data](https://www.openbible.info/labs/cross-references/) and from the TOB notes.

Show cross-reference list:
```sh
biblecli "Mc 7:8" -c
```

Output:
```
Marc 7:8
ἀφέντες τὴν ἐντολὴν τοῦ Θεοῦ κρατεῖτε τὴν παράδοσιν τῶν ἀνθρώπων. 
Vous laissez de côté le commandement de Dieu et vous vous attachez à la tradition des hommes.»

  ––––––––––
  Other:
    Ésaïe 1:12
    Marc 7:3-4
```

Show cross-references with full verse text:
```sh
biblecli "Mc 7:8" -f
```

Output:
```
Marc 7:8
ἀφέντες τὴν ἐντολὴν τοῦ Θεοῦ κρατεῖτε τὴν παράδοσιν τῶν ἀνθρώπων. 
Vous laissez de côté le commandement de Dieu et vous vous attachez à la tradition des hommes.»

  ––––––––––
  Other:
    Ésaïe 1:12
       οὐδ᾿ ἐὰν ἔρχησθε ὀφθῆναί μοι τίς γὰρ ἐξεζήτησεν ταῦτα ἐκ τῶν χειρῶν ὑμῶν πατεῖν τὴν αὐλήν μου 
כִּ֣י תָבֹ֔אוּ לֵ רָאֹ֖ות פָּנָ֑י מִי בִקֵּ֥שׁ זֹ֛את מִ יֶּדְכֶ֖ם רְמֹ֥ס חֲצֵרָֽי
Quand vous venez vous présenter devant moi, qui vous demande de fouler mes parvis?
    Marc 7:3-4
       οἱ γὰρ Φαρισαῖοι καὶ πάντες οἱ Ἰουδαῖοι ἐὰν μὴ πυγμῇ νίψωνται τὰς χεῖρας οὐκ ἐσθίουσιν, ...
En effet, les Pharisiens, comme tous les Juifs, ne mangent pas sans s'être lavé soigneusement les mains, ...
```

Filter cross-references by source with `-s` (`tob`, `openbible`, `noab` for the references found in the New Oxford Annotated Bible notes, or the name of a personal collection). By default, references from all available sources are aggregated.
```sh
biblecli "Mk 1:1" -f -s tob
```

Output:
```
Marc 1:1
Ἀρχὴ τοῦ εὐαγγελίου Ἰησοῦ Χριστοῦ (Υἱοῦ Θεοῦ). 
Commencement de l'Evangile de Jésus Christ Fils de Dieu:

  ––––––––––
  Notes:
    • Evangile 1.14 ; 8.35 ; 10.29 ; 13.10 ; 14.9 ; 16.15 ; Rm 1.1 ; 15.19 ; 16.25. — Christ 8.29-30 ; 14.61-62. — Fils de Dieu 1.11 ; 3.11 ; 5.7 ; 9.7 ; 14.61-62 ; 15.39 ; voir Mt 14.33+.
  Parallel:
    Matthieu 14:33 (+)
       οἱ δὲ ἐν τῷ πλοίῳ προσεκύνησαν αὐτῷ λέγοντες Ἀληθῶς Θεοῦ Υἱὸς εἶ. 
Ceux qui étaient dans la barque se prosternèrent devant lui et lui dirent: «Vraiment, tu es Fils de Dieu!»
    Marc 1:11
       καὶ φωνὴ ἐγένετο ἐκ τῶν οὐρανῶν Σὺ εἶ ὁ Υἱός μου ὁ ἀγαπητός, ἐν σοὶ εὐδόκησα. 
Et des cieux vint une voix: «Tu es mon Fils bien-aimé, il m'a plu de te choisir.»
...
```

### Study Notes (New Oxford Annotated Bible)

With the NRSV installed (see [ADD_SOURCES.md, section 4](ADD_SOURCES.md#4-the-new-oxford-annotated-bible-nrsv-updated-edition-nrsv)), `--study` (`-n`) prints the Oxford study notes under each verse, widest first, then the lettered textual notes. A note covering several verses (1.1–2.3) is printed once, under the first verse of the passage it covers. Without the NRSV notes installed, the option prints nothing.

```text
biblecli "Gen 1:3" -t nrsv --study

Genesis 1:3
Then God said, “Let there be light,” and there was light.
  ▸ 1.1–11.26: The primeval history: from creation to the birth of Abraham. …
  ▸ 1.1–6.4: Creation and violence before the Flood.
  ▸ 1.1–2.3: Creation culminating in Sabbath. …
  ▸ 3: The first of eight acts of creation through decree. …
```

The API takes the same option as `study=true` and returns the notes in `verses[].study_notes`. The macOS app shows them with the notes button in its toolbar.

### Adding Personal References

You can add your own cross-references and notes to a personal collection (stored as a JSON file in `data/`).

Command syntax:
```sh
biblecli add -c [COLLECTION_NAME] -s [SOURCE_REF] -t [TARGET_REF] --type [TYPE] -n [NOTE]
```

**Parameters:**
- `-c, --collection`: Name of your collection (e.g., `my_notes`). The file is `references_nt_[collection].json` or `references_ot_[collection].json`, depending on the testament of the source verse.
- `-s, --source`: The source verse (e.g., "Jn 1:1").
- `-t, --target`: The target verse or note reference (e.g., "Gn 1:1").
- `--type`: Type of relation `(parallel, allusion, quotation, other)`. Default is `other`.
- `-n, --note`: Your personal note or comment.

**Example:**
Add a connection between John 1:1 and Genesis 1:1 with a note:
```sh
biblecli add -c personal -s "Jn 1:1" -t "Gn 1:1" --type parallel -n "Echoes of creation"
```

This creates or updates `data/references_nt_personal.json`. Show it with `-s personal`.

### Search (Concordance)

The `find` command searches for words or expressions in the texts. It shows 20 results by default; change it with `--limit` / `-k`.

**Script detection**:
The command detects whether you are searching for Greek (e.g., "λόγος") or Latin/French (e.g., "Dieu") text and routes the search accordingly.

#### Greek Search
Triggered by Greek characters. The Greek indexes must exist (`make build-index`).

**Find by Lemma (Dictionary Form):**
Find all forms of a word (e.g. "to love").
```sh
biblecli find "ἀγαπάω" # Searches Greek NT by default
```

Output (with `-k 2`):
```text
Matthieu 5:43
Ἠκούσατε ὅτι ἐρρέθη Ἀγαπήσεις τὸν πλησίον σου καὶ μισήσεις τὸν ἐχθρόν σου. 
----------------------------------------
Matthieu 5:44
ἐγὼ δὲ λέγω ὑμῖν, ἀγαπᾶτε τοὺς ἐχθροὺς ὑμῶν καὶ προσεύχεσθε ὑπὲρ τῶν διωκόντων ὑμᾶς· 
----------------------------------------
... and 108 more.

────────────────────────────────────────────────────────────
Lemma: ἀγαπάω
Total occurrences: 110
```

**Find in Septuagint (LXX):**
```sh
biblecli find "ἀρχή" -v lxx
```

**Find in All Greek Corpora (NT + LXX):**
```sh
biblecli find "καί" -v all
```

**With Translations:**
Display the search result with parallel translations (e.g. French BJ and English).
```sh
biblecli find "λόγος" -t fr -t en -b bj
```

#### French Search (TOB / BJ)
Triggered by Latin characters + `-b` flag.

**Features:**
- **Case-insensitive**: "Dieu", "dieu", "DIEU" match correctly.
- **Accent-insensitive**: "Élie" matches "elie".
- **Exact Expressions**: Finds exact phrases like "Fils de l'homme".

**Search in TOB:**
```sh
biblecli find "Dieu" -b tob
```

**Search in BJ:**
```sh
biblecli find "Fils de l'homme" -b bj
```

**Output:**
Matches are **highlighted in red** in the terminal.
```text
Matthieu 8:20
Jésus lui dit: "Les renards ont des tanières et les oiseaux du ciel ont des nids; le Fils de l'homme, lui, n'a pas où reposer la tête." 
----------------------------------------
...
Expression: Fils de l'homme
Total occurrences: 79
```

### Greek Word Analysis

`greek` runs the [OdyCy](https://github.com/centre-for-humanities-computing/odycy) model on a Greek word or phrase and prints, for each token, its lemma, part of speech, morphology (case, gender, number, tense, mood…) and syntactic dependency.

```sh
biblecli greek "ἀφέντες τὴν ἐντολὴν"
```

### Detecting Septuagintalisms

You can detect the influence of the Greek Old Testament (Septuagint / LXX) on the New Testament with `find septantism`.

```sh
biblecli find septantism -i "Mc 1" -t fr
```

This feature uses the [OdyCy NLP model](https://github.com/centre-for-humanities-computing/odycy) to scan the OT cross-references of a book or chapter and measure **text reuse**.

**Method:**
Because Ancient Greek is highly inflected (the same word can appear in dozens of forms), keyword matching is not enough to detect literary influence.
1. **Lemmatization**: The tool extracts the lemma of every word, linking NT and LXX vocabulary even when conjugations or declensions differ.
2. **Part-of-Speech Filtering**: It filters out conjunctions, prepositions and other function words, comparing only Nouns (`NOUN`), Verbs (`VERB`) and Adjectives (`ADJ`).
3. **Jaccard Similarity Index**: Each pair gets a lexical proximity score $\frac{|A \cap B|}{|A \cup B|}$. Add `--simil` to sort the findings from highest similarity to lowest.
4. **Translated Glosses**: The shared Greek lemmas come with their English gloss from the Text-Fabric dataset (e.g. `ἀρχή [beginning]`).

**Example Output:**
```text
Found 34 potential Septantisms in Mc 1:
[9 matches | Similarity: 0.90] Marc 1:3 -> Ésaïe 40:3
Shared lemmas (with OT words): ὁδός [way, road, journey] (ὁδὸν), εὐθύς [straight, immediately] (εὐθείας), φωνή [sound, voice] (φωνὴ), ...
 Marc 1:3: φωνὴ βοῶντος ἐν τῇ ἐρήμῳ Ἑτοιμάσατε τὴν ὁδὸν Κυρίου, εὐθείας ποιεῖτε τὰς τρίβους αὐτοῦ, 
   (FR) Une voix crie dans le désert: Préparez le chemin du Seigneur, rendez droits ses sentiers.
 Ésaïe 40:3: φωνὴ βοῶντος ἐν τῇ ἐρήμῳ ἑτοιμάσατε τὴν ὁδὸν κυρίου εὐθείας ποιεῖτε τὰς τρίβους τοῦ θεοῦ ἡμῶν 
   (FR) Une voix proclame: «Dans le désert dégagez un chemin pour le SEIGNEUR, nivelez dans la steppe une chaussée pour notre Dieu.
```

### Characterizing Intertextuality

To go further than detecting text reuse, the `intertext` command characterizes the relationship between New Testament texts and their Old Testament sources.

```sh
biblecli intertext "Mc 16" -t fr --simil -b bj
```

This command categorizes cross-references along two dimensions:
1. **[E] Explicit / [NE] Non-explicit**: Detects explicit citation markers (the lemmas `γράφω` "it is written", `πληρόω` "to fulfill", `λέγω`, `εἶπον`).
2. **[L] Literal / [NL] Non-literal**: If the Jaccard similarity index is $\ge 0.8$, the reuse is considered Literal.

**Example Output:**
```text
Found 22 intertextual relations in Mc 16:
[NE][NL] [3 matches | Similarity: 0.19] Marc 16:19 -> 2 Rois 2:11
Shared lemmas (with OT words): λαλέω [speak, say] (ἐλάλουν), οὐρανός [sky, heaven] (οὐρανόν), ἀναλαμβάνω [take up, raise] (ἀνελήμφθη)
...
[E][NL] [1 matches | Similarity: 0.08] Marc 16:6 -> Proverbes 8:17
...
```

### Shortcuts

For convenience, `tob` displays the TOB French translation. It is equivalent to `biblecli ... -b tob`.

```sh
tob "Mc 1:1" # equivalent to `biblecli "Mc 1:1" -b tob`
```

`bj` does the same for the Bible de Jérusalem:

```sh
bj "Mc 1:1" # equivalent to `biblecli "Mc 1:1" -b bj`
```

### Abbreviations

Many common abbreviations are supported in both English and French:
- `Gn`, `Gen`, `Genèse`, `Genesis`
- `Mt`, `Matt`, `Matthieu`, `Matthew`
- `Jn`, `Jean`, `John`
- etc.

## Lazy Loading

The datasets are:
- `N1904` (Greek New Testament)
- `LXX` (Greek Old Testament)
- `BHSA` (Hebrew Old Testament)
- `TOB` (Entire *TOB* Bible in French)
- `BJ` (Entire *Bible de Jérusalem* in French)
- `NAV` (Arabic Bible)

Only the datasets the query needs are loaded:

- `Mc 1:1` without flags → `N1904` + `TOB`. `LXX` and `BHSA` are skipped.
- `Mc 1:1 --tr fr` → `TOB` only.
- `Mc 1:1 --tr en` → `N1904` only (for the English glosses).
- `Mc 1:1 --tr en --tr fr` → `N1904` + `TOB`.
- `Gn 1:1` without flags → `LXX` + `BHSA` + `TOB`. `N1904` is skipped.
- `Gn 1:1 --tr fr` → `TOB` only.

## Performance

Wall-clock time of one command, Python startup included (M-series Mac, Python 3.14, Text-Fabric cache warm).

### New Testament (NT)
Measured using reference: **Mc 1:1**

| Command | Time | Notes |
| :--- | :--- | :--- |
| `tob "Mc 1:1"` (default) | **~3.1s** | N1904 + TOB |
| `tob "Mc 1:1" --tr fr` | **~0.3s** | TOB only |
| `tob "Mc 1:1" --tr gr` | **~3.1s** | N1904 only |

### Old Testament (OT)
Measured using reference: **Gn 1:1**

| Command | Time | Notes |
| :--- | :--- | :--- |
| `tob "Gn 1:1"` (default) | **~5.5s** | LXX + BHSA + TOB |
| `tob "Gn 1:1" --tr fr` | **~0.3s** | TOB only |
| `tob "Gn 1:1" --tr hb` | **~4.4s** | BHSA |
| `tob "Gn 1:1" --tr en --tr fr --tr gr --tr hb` | **~9.8s** | Full load |

Loading a Text-Fabric corpus dominates: a French-only query is ten times faster than any query that needs Greek or Hebrew.
