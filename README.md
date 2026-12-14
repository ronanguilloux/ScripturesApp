# Scriptures

A native macOS menu-bar app for reading and studying the Bible in its original languages — Greek (Nestle 1904, Septuagint), Hebrew (BHSA) — side by side with French (TOB, Bible de Jérusalem), English (Berean Interlinear) and Arabic (NAV), with margin cross-references and a Greek/French concordance.

It is backed by a local Python engine built on [Text-Fabric](https://github.com/annotation/text-fabric), also usable on its own from the terminal through the `biblecli` command.

![Reading Genesis 1 in Hebrew, Greek, French and Arabic](docs/screenshots/read.png)

## The macOS app

Click the 🐟 icon in the menu bar (or Cmd+Space → "Scriptures") and type a reference.

### Read

![Mark 1 with TOB cross-references in the margin](docs/screenshots/read-crossrefs.png)

- **Any reference**: `Mc 7:8`, `Gn 1:1-3`, `Jn 3` — French and English book names and abbreviations.
- **Languages side by side**: toggle FR (TOB or BJ), GR, HB, EN, AR. Old Testament passages default to Hebrew + Septuagint + French, New Testament ones to Greek + French.
- **Display modes**: Classic, Compact, Text Only.
- **Cross-references in the margin**, the way the Bible de Jérusalem prints them, from TOB notes, OpenBible, or both. Click one to jump to it; Back / Forward buttons keep a reading history.
- **Detailed list** of cross-references with their full text below the passage.
- **One-click copy** of verses or cross-references to the clipboard.
- **Resizable** popover; the size is remembered.

### Find

![Concordance search for ἀγαπάω](docs/screenshots/find.png)

- **Greek concordance by lemma**: `ἀγαπάω` finds every inflected form, in the NT, the LXX, or both.
- **French search** in TOB or BJ, case- and accent-insensitive, exact expressions (`Fils de l'homme`).
- Results shown with the translations of your choice.

The app starts the local API server (uvicorn) and, if installed, an `ngrok http 8000` tunnel on launch, and stops them on quit; the ↻ button restarts everything.

## Installation

### Requirements

- macOS 12 (Monterey) or later
- **Xcode** (the full app, not only the Command Line Tools — see [Troubleshooting](#build-fails-on-state-with-swiftuimacros-not-found))
- Python 3.11+ and [uv](https://github.com/astral-sh/uv)

### Install

```sh
git clone https://github.com/ronanguilloux/ScripturesApp.git
cd ScripturesApp
make install       # Python environment, dependencies, tests
make build-index   # Greek concordance indexes (NT + LXX), needed by Find
make app           # builds Scriptures.app into ~/Applications
```

Then Cmd+Space → "Scriptures". The 🐟 icon appears in the menu bar.

`make app` is a no-op when no Swift source changed (`make app-status` tells you). Python changes (`src/`) are not bundled: restart the app to pick them up.

### Bible data

- **Greek NT, Septuagint, Hebrew Bible** ([N1904](https://github.com/CenterBLC/N1904), [LXX](https://github.com/CenterBLC/LXX), [BHSA](https://github.com/ETCBC/bhsa)): downloaded automatically by Text-Fabric to `~/text-fabric-data/` on first use.
- **TOB, Bible de Jérusalem, Arabic NAV, NRSV Updated Edition**: copyrighted, so not distributed. From a personal DRM-free EPUB (TOB, BJ, *The New Oxford Annotated Bible* for the NRSV and its study notes) or the Zefania XML file (NAV) you can build your own dataset — see [docs/usage/ADD_SOURCES.md](docs/usage/ADD_SOURCES.md). Their notes (TOB, Oxford) are kept outside the repository too, in `~/text-fabric-data/<SOURCE>/notes/`.

## Command line

Everything the app does is also available in the terminal. Add `bin/` to your `$PATH`:

```sh
export PATH=$PATH:/path/to/ScripturesApp/bin
```

```sh
biblecli "Gn 1:1-3" --tr fr --tr gr --tr hb --tr ar   # several languages
biblecli "Mc 7:8" -f -s tob                           # cross-references with full text
biblecli find "ἀγαπάω" -v all                         # Greek concordance, NT + LXX
bj "Mc 1:1"                                           # shortcut for -b bj
```

The CLI also goes further than the app:

- `biblecli find septantism -i "Mc 1"` — detects Septuagint text reuse in the NT (lemmatization with [OdyCy](https://github.com/centre-for-humanities-computing/odycy), Jaccard similarity).
- `biblecli intertext "Mc 16"` — classifies each NT → OT link as explicit/non-explicit and literal/non-literal.
- `biblecli add …` — saves your own cross-references and notes in a personal collection.

Full reference: [docs/usage/CLI.md](docs/usage/CLI.md), or `biblecli --help`.

## Development

| Command | What it does |
| :--- | :--- |
| `make macos` | Debug build and run of the app (starts the server too) |
| `make rebuild` | Wipes `macos/.build` and rebuilds — after a toolchain or SDK change |
| `make test` | Python test suite (`pytest`) |
| `make build-index` | Rebuilds the Greek concordance indexes `data/greek_index_{nt,lxx}.pkl.gz` |
| `make app-status` | Tells whether `make app` has anything to rebuild |
| `make icon` | Regenerates `macos/AppIcon.icns` |

### Layout

- `src/` — Python engine: CLI (`biblecli`), Text-Fabric loading, search, cross-references, and the FastAPI server (`src/api/main.py`).
- `macos/` — SwiftUI app (Swift Package): `App/` menu bar and server lifecycle, `Views/` Read, Find and Settings.
- `docs/` — [API](docs/api/api_usage.md) and [OpenAPI schema](docs/api/openapi.json), [architecture decisions](docs/architecture_decision_records/), [roadmap](docs/roadmap/).

### API

The app talks to a local JSON API, which you can run on its own:

```sh
.venv/bin/uvicorn src.api.main:app --port 8000
```

Endpoints: `GET /api/v1/search` (verses), `GET /api/v1/find` (concordance), `GET /health`. Regenerate the schema with `biblecli generate-openapi -o docs/api/openapi.json`.

### Troubleshooting

#### Build fails on `@State` with "SwiftUIMacros not found"

```text
error: external macro implementation type 'SwiftUIMacros.StateMacro' could not be
found for macro 'State()'; plugin for module 'SwiftUIMacros' not found
```

Since the macOS 26 SDK, SwiftUI's `@State` is a macro whose compiler plugin ships only inside `Xcode.app`, not with the Command Line Tools. No source change fixes it — point the toolchain at Xcode:

```sh
sudo xcode-select -s /Applications/Xcode.app/Contents/Developer
sudo xcodebuild -license accept
xcode-select -p   # must print the Xcode path
```

Or, without `sudo`, for a single build: `DEVELOPER_DIR=/Applications/Xcode.app/Contents/Developer swift build`.

## Sources

- Greek New Testament: Nestle 1904 ([CenterBLC/N1904](https://github.com/CenterBLC/N1904)), with Berean Interlinear English glosses.
- Septuagint: Rahlfs 1935 ([CenterBLC/LXX](https://github.com/CenterBLC/LXX)).
- Hebrew Bible: Biblia Hebraica Stuttgartensia ([ETCBC/bhsa](https://github.com/ETCBC/bhsa)).
- Cross-references: [OpenBible.info](https://www.openbible.info/labs/cross-references/), a cleaned-up, de-duplicated descendant of the *Treasury of Scripture Knowledge* (~345,000 references), and the TOB notes.
