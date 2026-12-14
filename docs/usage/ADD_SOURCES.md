# Adding a New Translation to an Existing Text-Fabric Project

This document describes the way to add a new translation to an existing Text-Fabric-based project, such as the `biblecli` command.
Typically, to add your personal copy of the 'Bible de Jérusalem' or 'Bible Segond', the Peshita or any other source, you'll follow these steps in order to complete the ancient greek or the ancient hebrew text this current `biblecli` project already depends on.

# How to Add a New Translation

**The principles:**

Adding a translation from paid digital copy of the TOB or BJ consists in transforming the related EPUB to a Text-Fabric compatible format.

The EPUB digital copies of these Bibles you can acquire online are DRM-free, so good to work with - they're not encrypted. 
Use the CLI version of `unzip` as macOS native unzip from the UI won't help.


We provide scripts in the `scripts/converters/` directory to convert these unzipped EPUB to a compatible format. These scripts leverage the fact that EPUBs unzipped contents are well structured into books, chapters and verses so that the TF Walker API can parse and transform it into a Text-Fabric compatible format (*[explain me what is that](#tf)*).


The expected input structure, at first, should look like this:
```
./epubs/input/TOB/
    └── tob.epub.zip
./epubs/input/BJ/
    └── bj.epub.zip
./epubs/input/NAV
    └── ar-Aranav-New-Arabic-Ketab-el-hayat.xml
./epubs/input/NRSV/
    └── noab.epub.zip
```

The expected input structure, after unzipping, should look like this:

**For TOB:**
```
./epubs/input/TOB/
├── tob.epub.zip
├── mimetype
├── META-INF/
│   └── container.xml
└── OPS/
    ├── css/
    ├── images/
    ├── epb.ncx
    ├── toc.xml
    └── [Book].xml (e.g., Gen.xml, Gen-1.xml...)
```

**For BJ:**
```
./epubs/input/BJ/
├── BJ.epub.zip
├── mimetype
├── META-INF/
│   ├── container.xml
│   └── calibre_bookmarks.txt
└── OEBPS/
    ├── content.opf
    ├── toc.ncx
    ├── Images/
    ├── Styles/
    └── Text/
        └── [Page].xhtml (e.g., PL1.xhtml, Section0001.xhtml...)
```

The expected output structure for all TOB, BJ or NAV once converted should all look like this (TOB example):
```
./epubs/output/TOB/1.0/
    ├── otype.tf
    ├── book.tf
    ├── chapter.tf
    ├── verse.tf
    ├── text.tf
    └── ...
```

> [!TIP]
> For hackers: the converter scripts make the "slot" (the smallest unit) a **word**, obtained by splitting each verse on whitespace, punctuation included. There is no linguistic tokenization: `biblecli` only needs book, chapter and verse nodes, and rebuilds a verse's text from its words.

## 1. Traduction Œcumenique de la Bible (TOB)

Due to copyright, you must provide your own copy.

1. **Acquire a TOB Bible EPUB version** [here](https://e-librairie.leclerc/product/9782853002011_9782853002011_2/la-traduction-oecumenique-de-la-bible-tob-a-notes-essentielles) as your personal digital copy for private usage.
2. **Rename** the EPUB file so that its extension becomes `.zip` - like: from `tob.epub` to `tob.zip`. These EPUBs are usually DRM-free.
3. **Unzip** the EPUB archive in the same place. Note that unzipping from macOS using the native right-click tool won't help here. You'll need to use the command line tool `unzip`.
    *  `unzip [EPUB_FILE]`
    *  This extracts all files in the same directory as the ZIP file: `./epubs/input/TOB/`
4. **Convert**:
    * Run the provided script `scripts/converters/convert_tob_epub.py` - The script assumes the unzipping of the EPUB has already created a `epubs/input/TOB/OPS` folder.
    *   The script generates files in: `./epubs/output/TOB/1.0/`
5. **Install**:
    *   Manually copy, or move, the generated files to their final destination `~/text-fabric-data/TOB/1.0/`.
6. **Notes (optional)**: the TOB notes feed `biblecli -c -s tob` and `biblecli intertext`. They are copyrighted, so they are not in this repository either. Keep them in `~/text-fabric-data/TOB/notes/`:
    ```
    ~/text-fabric-data/TOB/notes/
    ├── by_book/                    per-book note dumps (GEN_notes.min.json, ...)
    ├── references_nt_tob.json      read by biblecli
    └── references_ot_tob.json      read by biblecli
    ```
    The per-book dumps (`*_notes.min.json`) are not produced by a script in this repository. From them, `python3 scripts/tob_fixies/build_tob_references.py` rebuilds the two `references_*_tob.json` files.

## 2. Bible de Jérusalem (BJ)

Exact same process, follow all steps as above, with the following differences:

- **Acquire a Bible de Jerusalem EPUB version** [here](https://www.fnac.com/livre-numerique/a7929034/CTAD-LA-BIBLE-DE-JERUSALEM) as your personal digital copy for private usage.
- **Use the proper converter script**: `scripts/converters/convert_bj_epub.py`
- **The output directory is** `./epubs/output/BJ/1.0/` and the final destination is `~/text-fabric-data/BJ/1.0/`.

### Search indexes for the TOB and the BJ (optional)

Two indexes hold the full text of both Bibles, so they are not in this repository either. Build them once the TOB and the BJ are installed. Both scripts write to `~/text-fabric-data/indexes/`:

| File | Used by | Build with |
|---|---|---|
| `french_index.json` | `biblecli find "Dieu" -b tob` (or `-b bj`) | `python3 scripts/build/build_french_index.py` |
| `bible_vectors.pkl.gz` | `POST /search` in `src/api/semantic_search.py` | `python3 scripts/maintenance/semantic_indexer.py` (encodes about 64,000 verses, takes a while) |

## 3. New Arabic Version (NAV), 'Ketab El Hayat' (كتاب الحياة)

The Arabic Bible®, under NAV Copyright (1988 Biblica), called the New Arabic Version™ (NAV), is commonly known as Ketab El Hayat (كتاب الحياة). It is available for personal use. The copyright holder, Biblica, has made the text [widely available for personal study, reading, and devotion](https://thebible.org/gt/notices/nav.html)

We provide a converter script for the Zefania XML version of it, found on Github.

1.  **Download**: The XML file `SF_2012-01-07_ARA_ARANAV_(NEW ARABIC VERSION (KETAB EL HAYAT)).xml` is [made available online here](https://raw.githubusercontent.com/kohelet-net-admin/zefania-xml-bibles/master/Bibles/ARA/New%20Arabic%20Version%20(Ketab%20El%20Hayat)/SF_2012-01-07_ARA_ARANAV_(NEW%20ARABIC%20VERSION%20(KETAB%20EL%20HAYAT)).xml).
2.  **Convert**:
    *   Place the XML file in `epubs/input/NAV/`.
    *   Rename it to `ar-Aranav-New-Arabic-Ketab-el-hayat.xml`.
    *   Run `python3 scripts/converters/convert_nav_xml.py`.
3.  **Install**:
    *   Move the output directory content from `epubs/output/NAV/1.0` into `~/text-fabric-data/NAV/1.0`.

## 4. The New Oxford Annotated Bible, NRSV Updated Edition (NRSV)

Due to copyright, you must provide your own copy of *The New Oxford Annotated Bible: New Revised Standard Version with the Apocrypha*, 6th edition (Oxford University Press; Michael D. Coogan, Marc Z. Brettler et al., eds.). Despite the title, this edition prints the **NRSV Updated Edition** (NRSVue, 2021), with the Apocrypha. The dataset is still called `NRSV`.

The same converter extracts the Bible text **and** the edition's notes (study notes and textual notes), each tied to its verse. See [Study notes and textual notes](#study-notes-and-textual-notes) below.

### Which EPUB file to use

Shops do not all deliver the same file. Kobo, or a copy that went through Calibre, can give you a **Kobo "kepub"**. It holds the same text, but each sentence is wrapped in a `<span class="koboSpan">`, and the archive gains `js/kobo.js`, `rights.xml` (only a Kobo timestamp, not DRM) and `META-INF/calibre_bookmarks.txt`. Use the **plain EPUB**: it is half the size, and it is the file the converter was written and checked against. The kepub has not been tested.

Check before you start:
```sh
unzip -l your-file.epub | grep -E 'kobo.js|rights.xml|encryption.xml'
```
- No output: plain EPUB, use it.
- `kobo.js` / `rights.xml`: Kobo kepub, look for the plain EPUB instead.
- `META-INF/encryption.xml`: the file is DRM-encrypted and cannot be converted.

### Steps

1. **Copy** the EPUB to `epubs/input/NRSV/noab.epub.zip`.
2. **Unzip** it in place, with the command-line `unzip`:
    ```sh
    cd epubs/input/NRSV && unzip noab.epub.zip && cd -
    ```
    Expected structure:
    ```
    ./epubs/input/NRSV/
    ├── noab.epub.zip
    ├── mimetype
    ├── META-INF/
    │   └── container.xml
    └── OEBPS/
        ├── content.opf
        ├── images/
        ├── A000_Cover.xhtml … A013_FM_halftitle.xhtml   (front matter)
        ├── Ch00_Coogan_Bible.xhtml … Ch93_Coogan_Bible.xhtml
        └── EM01_Coogan_Bible.xhtml … EM04_Coogan_Bible.xhtml
    ```
3. **Convert**, from the project root:
    ```sh
    python3 scripts/converters/convert_nrsv_epub.py
    ```
    It runs in a few seconds and checks its own output: 84 books, known verses, note counts, references. It stops with an `AssertionError` if the EPUB does not have the layout it expects. It then prints a report and writes:
    ```
    ./epubs/output/NRSV/1.0/     Text-Fabric dataset (otype.tf, text.tf, book.tf, ...)
    ./epubs/output/NRSV/notes/   noab_notes.json, references_ot_noab.json, references_nt_noab.json
    ```
4. **Install**:
    ```sh
    mkdir -p ~/text-fabric-data/NRSV/1.0 ~/text-fabric-data/NRSV/notes
    cp epubs/output/NRSV/1.0/* ~/text-fabric-data/NRSV/1.0/
    cp epubs/output/NRSV/notes/* ~/text-fabric-data/NRSV/notes/
    ```
5. **Use**:
    ```sh
    biblecli "Ps 23" -t nrsv              # NRSV only
    biblecli "Gen 1:1" -t hb -t nrsv      # beside the Hebrew
    biblecli "Gen 1:3" -t nrsv --study    # Oxford study notes and textual notes
    biblecli "Gen 1:1" -c -s noab         # cross-references found in those notes
    biblecli "Gen 1:1" -c -f -s noab      # same, with the text of each reference
    ```
    The books that TOB and BJ do not have are typed with these abbreviations (English / French): `Add Esth` or `Gk Esth` / `Est gr` (Greek Esther, Vulgate chapters 11–16 for the Additions), `Let Jer` / `Lt Jr`, `Pr Azar` / `Az`, `Sus` / `Suz`, `Bel`, `1 Esd` / `3 Esd`, `2 Esd` / `4 Esd`, `Pr Man` / `Pr Ma`, `3 Macc` / `3 M`, `4 Macc` / `4 M`, and `Ps 151:1` for Psalm 151.

### How the converter reads this edition

For maintainers. This is what `scripts/converters/convert_nrsv_epub.py` relies on:

- **One biblical book per `ChNN_Coogan_Bible.xhtml` file**, mapped to a book code by `FILE_TO_CODE`. The files titled "INTRODUCTION TO …" also hold the first book of their section (Ch01 Genesis, Ch06 Joshua, Ch18 Job, Ch23 Isaiah, Ch40 Tobit, Ch59 Matthew, Ch64 Romans, Ch73 1 Timothy). Ch00, Ch47 (introduction to the Additions to Daniel), Ch58a, Ch85a and Ch86–Ch93 (articles, tables) hold no biblical text.
- **Every verse carries an anchor** `id="ChNN_Coogan_Bible_fn{chapter}_{verse}"`, with an underscore. Book, chapter and verse come from these anchors, never from the numbers printed in the text.
- **`<!--startfn/-->`**, once per book, marks the end of the Bible text. What follows is study notes.
- **Not part of the verse text**: book introductions, headings, Psalm superscriptions (*A Psalm of David…*), centred labels ("Addition B", "Heb adds:"), boxed essays and figures, textual-note calls. `LORD` (small caps in the book) is written in capitals.
- **Versification** is the NRSVue's English one: Ps 3:1 is "O LORD, how many are my foes!".
- Special cases handled by the script:
  - **Greek Esther** prints its Additions (chapters 11–16) inside chapters 1–10. Text-Fabric chapters must be contiguous, so the book is stored in numeric (Vulgate/KJV) order.
  - **John 7:53 / 8:1** and **Revelation 12:18 / 13:1**: the EPUB has no anchor where the new chapter starts, so the script splits these two verses on their known first words (`STRADDLE`).
  - **Verses the NRSVue omits**, which keep an empty anchor (Sir 11:15, Greek Esther 5:1 and 11:1), are left out.

### Study notes and textual notes

The same run extracts:
- **18,379 study notes**, the Oxford annotations, e.g. *"1.1–2.3: Creation culminating in Sabbath. This Priestly account…"*;
- **6,136 textual notes**, the NRSVue footnotes, e.g. *"[a] 1.1 Or In the beginning God created"*;
- **33,663 cross-references** found in them.

**Where they are kept.** These notes are copyrighted and this repository is public, so they never go into `data/`. The script writes them to `epubs/output/NRSV/notes/` (ignored by git), and you install them in `~/text-fabric-data/NRSV/notes/`, next to the text. `src/references_db.py` reads every `~/text-fabric-data/*/notes/references_*.json` in addition to `data/references_*.json`. The TOB notes live there too (see [section 1](#1-traduction-œcumenique-de-la-bible-tob)), and so can any other copyrighted source.

**Two files, two uses:**
- `references_ot_noab.json` / `references_nt_noab.json` hold only the cross-references found in the notes, in the same format as the TOB notes, without the note text. `biblecli -c` shows them, and `-s noab` filters them. Without `-s`, they are mixed with the other sources (TOB, OpenBible, personal collections).
- `noab_notes.json` keeps everything. `biblecli --study`, the API (`study=true`) and the macOS app read it through `src/adapters/noab_notes_adapter.py`:
    ```json
    {"id": "GEN.sn.0004", "kind": "study", "book": "GEN",
     "start": "GEN.1.1", "end": "GEN.1.1", "title": null, "label": null,
     "text": "1.1: As indicated in the NRSVue translation and text note *1, scholars differ…",
     "refs": ["GEN.2.4-6", "2MA.7.28"]}
    ```
    `kind` is `study` or `textual` (with `label`, the footnote letter). A note applies to every verse from `start` to `end`, and nesting (1.1–11.26 ⊃ 1.1–6.4 ⊃ 1.1–2.3 ⊃ 1.1) follows from the same two fields: `--study` prints the widest note first. A range within a chapter is written `GEN.5.1-28`, and a range across chapters `GEN.1.1-GEN.2.3`.

**How notes are tied to verses.** Each study note opens with a bold lemma (`1.1–2.3:`), and every reference in it is a hyperlink to a verse anchor. Nothing is guessed from abbreviations. The **link targets, however, are unreliable**: the publisher's link generator tracks a "current chapter" and often gets it wrong. "v. 4" points to chapter 4 verse 1, sometimes in another book; sub-lemma "24:" in Proverbs 6 points to 24:1; a run of 1 Samuel 11 notes points into chapter 10. The **link text** is always right, so the script reads it as a reader would:
- a "C.V" sets the chapter;
- a book name, taken from the link target, sets the book;
- a bare number is a verse in the current chapter;
- "v./vv. N" is a verse of the note's own chapter;
- a bare sub-lemma lower than the previous one has moved on to the next chapter.

Candidate positions are checked against the verses that actually exist. The report counts the lemmas re-targeted this way (188), and the references that still point at a verse the NRSVue does not have (46, from typos or Hebrew numbering in the notes themselves).

**Known limits:**
- About 60 sub-lemmas are not bold in the EPUB (some Psalms, Genesis, Mark). They stay inside their parent note's text, but their references are re-targeted.
- 7 lemmas have no verse (chiasm labels A:, B:… in Leviticus, "The shorter ending:" in Mark, "[36]:" in Luke). Their text stays in the previous note.
- Book introductions, boxed essays and the general articles are not extracted. The same parser could pick them up later.

# <a name="tf">Explain me Text-Fabric</a>

Text-Fabric is a specialized Python-based research environment designed specifically for "text-as-data." Unlike a standard text editor or a flat PDF, Text-Fabric treats a corpus—like the Hebrew Bible or the Septuagint—as a richly annotated graph. In this model, every word, phrase, and verse is a unique "node," and every piece of information about those nodes (the Greek lexeme, the morphological case, or the actual text string) is a "feature" tied to it. This allows scholars to perform complex linguistic queries, such as "Find all occurrences of a specific verb in the Septuagint that are translated with a specific noun in a French version."

Adding an additional translation to an existing Text-Fabric project is a powerful way to conduct comparative and intertextual research. Since Text-Fabric datasets for the Bible (like the bhsa or LXX) use a standardized system of "slots" (representing the base units of the text), you can "map" your own translation—like a French JSON file—onto these existing structures. By converting your JSON into a new TF dataset, you essentially create a parallel track that lives alongside the original Hebrew or Greek. This enables you to use Text-Fabric's search and display tools to view the ancient and modern texts side-by-side, perfectly synchronized by their chapter and verse markers.