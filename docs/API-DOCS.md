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
  the 27.3 toolchain is `~/Downloads/Xcode-beta.app`; the script finds it, or honours
  `DEVELOPER_DIR`. `StrengthApp/scripts/require-xcode-27.3.sh` enforces the same rule.

## Build and serve

```bash
./scripts/build-docs.sh            # build both halves and the landing page
./scripts/build-docs.sh --serve    # build, then serve http://127.0.0.1:8791/
```

The script logs each step to `StrengthApp/StrengthCore/.build/docc/build.log` and prints the last
lines of that log on failure. Builds are incremental; only the symbol graphs and archives are
cleared between runs.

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

## Component sources

- Server: [`docs/PYTHON-API.md`](https://github.com/georgesdib/strength-training-app/blob/development/docs/PYTHON-API.md)
  owns the Python recipe; the Sphinx configuration is `docs/api/conf.py` and the builder is
  `tools/build_api_docs.py` (also available as `make api-docs`).
- Client: [`README.md`](https://github.com/georgesdib/StrengthApp/blob/development/README.md) owns the
  DocC catalog descriptions, under `StrengthCore/Sources/{StrengthCore,StrengthIntents,StrengthIntelligence}/*.docc`.

Docstrings and DocC comments are the source of truth; regenerate the reference after changing
either. Component build procedures stay in the component repository — this page documents only the
combined build.

## Verification

Built 2026-12-05 with Xcode 27.3 (27C5035i) and Sphinx 8.2.3: 268 Python pages, 3,045 StrengthCore,
181 StrengthIntents and 3,395 StrengthIntelligence pages, no unresolved symbol references, and all
site routes returning HTTP 200 from `python3 -m http.server`.
