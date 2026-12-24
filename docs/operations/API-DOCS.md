# Generated API reference

The portfolio builds one browsable API reference from both repositories. Python and Swift use
incompatible generators, so no single tool produces it: `scripts/build-docs.sh` runs Sphinx over
the server docstrings and DocC over the client catalogs, then assembles both static sites behind
one landing page.

| Source | Generator | Output |
|---|---|---|
| Python docstrings (`strength_coach`, `tools`) | Sphinx autodoc | `strength-training-app/dist/python-api/`, linked as `dist/python-api/` |
| Swift `///` comments and `.docc` catalogs | DocC | `dist/swift-api/` |
| — | `scripts/build-docs.sh` | `dist/index.html` |

Generated output is never committed: `dist/` and `strength-training-app/dist/` are ignored.

## Prerequisites

- The server virtualenv with its documentation extra:
  `cd strength-training-app && .venv/bin/python -m pip install -e '.[docs]'`
- **Xcode 27.3.** The `StrengthCore` package targets iOS 27.3, so an older Xcode fails with
  `the range of supported deployment target versions is 15.0 to 27.2.x`. On the owner's MacBook
  the 27.3 toolchain is `/Applications/Xcode.app`; the script finds it, or honours
  `DEVELOPER_DIR`. `StrengthApp/scripts/require-xcode-27.3.sh` enforces the same rule.
  This is only needed for the Swift half; see [Skipping the Swift half](#skipping-the-swift-half).

## Build and serve

```bash
./scripts/build-docs.sh            # build both halves and the landing page
./scripts/build-docs.sh --serve    # build, then serve http://127.0.0.1:8791/
```

The script logs each step to `StrengthApp/StrengthCore/.build/docc/build.log` and prints the last
lines of that log on failure. Builds are incremental; only the symbol graphs and archives are
cleared between runs.

To build the API reference and then render the combined PDF in one command, use
[`scripts/build-all-docs.sh`](../../scripts/build-all-docs.sh); see
[DOCUMENTATION-PDF.md](DOCUMENTATION-PDF.md).

## Skipping the Swift half

On a machine without Xcode, pass `--python-only` or set `SKIP_SWIFT_DOCS=1` to build only the
Python API reference and the landing page:

```bash
SKIP_SWIFT_DOCS=1 ./scripts/build-docs.sh
./scripts/build-docs.sh --python-only --serve
```

The Xcode lookup and every DocC step are skipped, and the landing page omits the Swift link. An
existing `dist/swift-api/` is left untouched rather than deleted.

## How the Swift half works

`xcodebuild doc` is unavailable for this package — Xcode answers `Unknown build action 'doc'` for
a SwiftPM package workspace, and `Package.swift` declares no `swift-docc-plugin`. The script
therefore drives the individual DocC commands:

1. `xcodebuild build … OTHER_SWIFT_FLAGS='$(inherited) -emit-symbol-graph -emit-symbol-graph-dir …'`
   emits one `*.symbols.json` per compiled module.
2. `xcrun docc convert Sources/<Target>/<Target>.docc --additional-symbol-graph-dir …` builds one
   archive per module.
3. `xcrun docc merge` combines the archives; `xcrun docc process-archive transform-for-static-hosting`
   turns the result into the static site served under `/swift-api`.

Each module converts against **its own** symbol graph. A shared graph directory puts every module
into every archive, and `docc merge` then rejects the set with
`Error: Input archives contain overlapping data`.

Four details keep the builder correct:

- **Symbol graphs need a compiling build.** An up-to-date `DerivedData` compiles nothing and emits
  nothing, which leaves the later steps with no input; when a graph is missing the script clears
  the doc build's `DerivedData` and rebuilds that module once.
- **`--hosting-base-path` needs its leading slash.** With `swift-api` instead of `/swift-api` DocC
  writes `baseUrl = "/"` into every page, the browser then asks the server root for `/js/…` and
  `/data/…`, and the page renders empty.
- **DocC's own root `index.html` is replaced.** It is generated with `baseUrl = "/"` and is not
  usable under a subdirectory, so the script writes a small redirect instead.
- **Link to `/swift-api/documentation/`, never `…/documentation/index.html`.** DocC's router strips
  the base path and reads the rest as a topic path, so `index.html` becomes a topic name and the
  page fetches `data/documentation/index.html.json`. The server answers that with its own 404
  (`code 404, message File not found`) and DocC renders "The page you're looking for can't be
  found." The directory URL resolves to the documentation root.

## Component sources

- Server: [`docs/PYTHON-API.md`](https://github.com/georgesdib/strength-training-app/blob/development/docs/technical/reference/PYTHON-API.md)
  owns the Python recipe; the Sphinx configuration is `docs/api/conf.py` and the builder is
  `tools/build_api_docs.py` (also available as `make api-docs`).
- Client: [`README.md`](https://github.com/georgesdib/StrengthApp/blob/development/README.md) owns the
  DocC catalog descriptions, under `StrengthCore/Sources/{StrengthCore,StrengthIntents,StrengthIntelligence}/*.docc`.

The rendered pages are also bundled into the combined documentation PDF
([`DOCUMENTATION-PDF.md`](DOCUMENTATION-PDF.md)): Sphinx module pages as HTML, and the DocC catalog
articles and topic lists rendered from the site's JSON.

Docstrings and DocC comments are the source of truth; regenerate the reference after changing
either. Component build procedures stay in the component repository — this page documents only the
combined build.

## Verification

Built 2026-12-05 with Xcode 27.3 (27C5035i) and Sphinx 8.2.3: 268 Python pages, 3,045 StrengthCore,
181 StrengthIntents and 3,395 StrengthIntelligence pages, no unresolved symbol references, and every
route returning HTTP 200 from `python3 -m http.server` — including the JavaScript bundle, the
stylesheet and the per-module `data/documentation/*.json` payload the DocC pages render from.
