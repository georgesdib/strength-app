# Combined documentation PDF

The portfolio owns the tool that renders all three documentation sets:
[scripts/docs_pdf.py](../../scripts/docs_pdf.py). It builds one searchable PDF
from the portfolio repository, the Python/Rust server repository
(`strength-training-app/`) and the iOS/watchOS repository
(`StrengthApp/`).

The previous server-only tool lived at
`strength-training-app/tools/docs_pdf.py`. It moved to the portfolio
because the bundle now spans repositories; do not duplicate it in a component
repository.

## Included documents

| Repository | Default root documents | Additional Markdown |
|---|---|---|
| Portfolio (strength-app) | `README.md`, `AGENTS.md` | every file below `docs/`, plus `private/docs/` when present |
| Server (strength-training-app) | `README.md`, `USER-GUIDE.md`, `ROADMAP.md`, `AGENTS.md`, `CHANGELOG.md`, `rust/README.md` | every file below `docs/`, plus `private/docs/` when present |
| iOS client (StrengthApp) | `README.md`, `USER-GUIDE.md`, `DEVICE-ACCEPTANCE.md`, `WATCH-ACCEPTANCE.md`, `AGENTS.md` | every file below `docs/`, plus `private/docs/` when present |

Use `--list` to print the exact set without rendering, or
`--include PATH` to add another Markdown file below the checkout root.
`--repo portfolio`, `--repo server` and
`--repo ios` can be repeated to render a subset.

## Generated API reference

When the rendered reference sites exist, the bundle also carries their pages, after each
repository's Markdown documents:

| Source | Pages included |
|---|---|
| `strength-training-app/dist/python-api/generated/*.html` | every Sphinx module page, with navigation, search and permalink markers removed |
| `strength-training-app/rust/target/doc/*/**.html` | every rustdoc page for each workspace crate (`resolver_core`, `resolver_cli`), with rustdoc navigation, source links and permalinks removed |
| `dist/swift-api/data/documentation/` | each DocC catalog article and each module's topic list |

Build those sites first with [`scripts/build-docs.sh`](../../scripts/build-docs.sh), which calls
each repository's own generator and links its output under `dist/` (see
[`API-DOCS.md`](API-DOCS.md)). When a site is absent its pages are simply skipped.

DocC's served HTML is a JavaScript shell with no content, so its pages are rendered from the
RenderNode JSON behind the site rather than from the HTML. Symbol pages are excluded by default —
the package has thousands, and they would dominate the printed bundle — and can be added with
`--api-symbols`. `--no-api-reference` leaves the generated pages out entirely.

Sphinx module pages include private members, exactly as the HTML reference does, so adding them
roughly doubles the size of the PDF.

Rustdoc pages are parsed from the HTML `cargo doc` writes. Every rustdoc page is included by
default (crate, module and item pages); `--api-symbols` only affects DocC. Links between rustdoc
pages become internal PDF links too, and rustdoc's automatic/blanket trait-implementation
boilerplate is omitted. Both this tool and the standalone Rust PDF utility below share the same
rustdoc collector, so their page selection cannot drift apart.

## Install dependencies

Run from the portfolio repository root. The dependencies are optional; the
server and iOS applications do not need them.

~~~bash
python3 -m venv .venv
.venv/bin/pip install -r scripts/requirements-docs.txt
~~~

`Markdown` converts the source files and `WeasyPrint`
renders the HTML to PDF. WeasyPrint also needs its native Pango, HarfBuzz and
font libraries; if the import fails, follow its first-steps installation guide.
The requirements file is the canonical Python dependency list for this tool.

## Run

~~~bash
# Default PDF: dist/strength-app-docs.pdf
python3 scripts/docs_pdf.py

# Full option list and examples
python3 scripts/docs_pdf.py --help

# Inspect what would be included
python3 scripts/docs_pdf.py --list

# Render only the server and iOS documentation
python3 scripts/docs_pdf.py --repo server --repo ios

# Exclude local private notes
python3 scripts/docs_pdf.py --no-private

# Choose an output path and title
python3 scripts/docs_pdf.py -o build/strength-app-docs.pdf --title "Strength App docs"
~~~

## Standalone Rust API PDF

[strength-training-app/tools/rustdocs_pdf.py](https://github.com/georgesdib/strength-training-app/blob/development/tools/rustdocs_pdf.py)
renders the rustdoc pages on their own. It lives with the Rust code because the rustdoc HTML
parser and page selection are Rust-specific; [scripts/docs_pdf.py](../../scripts/docs_pdf.py)
imports its collector so the combined PDF and standalone output cannot drift apart. The
standalone PDF uses its own print stylesheet:

~~~bash
cd strength-training-app

# Write dist/rustdocs.pdf from the default rustdoc output
python3 tools/rustdocs_pdf.py

# Inspect the pages, or render one crate
python3 tools/rustdocs_pdf.py --list
python3 tools/rustdocs_pdf.py --crate resolver_core

# Choose another rustdoc directory or output path
python3 tools/rustdocs_pdf.py --rustdoc-dir rust/target/doc -o build/rust.pdf
~~~

It accepts `--root PATH`, `--rustdoc-dir PATH`, `--output PATH`/`-o PATH`, `--title TEXT`,
`--crate NAME` (repeatable) and `--list`. `--root` defaults to the server checkout and also
accepts the portfolio root. The input comes from
`cargo doc --manifest-path strength-training-app/rust/Cargo.toml --no-deps --locked`; the
utility never builds rustdoc itself. `scripts/build-docs.sh` runs that command for the combined
docs site and PDF so the bundled Rust API reference is regenerated rather than stale.

The script accepts these options:

| Option | Purpose |
|---|---|
| `--root PATH` | Use a different portfolio checkout root. |
| `--output PATH`, `-o PATH` | Write the PDF to this path. |
| `--title TEXT` | Set the cover and PDF title. |
| `--repo KEY` | Include only `portfolio`, `server` or `ios`; repeatable. |
| `--include PATH` | Add a Markdown file below the root; repeatable. |
| `--no-private` | Exclude `private/docs/` notes. |
| `--no-api-reference` | Omit the generated Python, Rust and Swift API reference pages. |
| `--api-symbols` | Include every DocC symbol page, not just the catalog articles. |
| `--list` | Print the repository-grouped document list and exit. |
| `--help` | Show usage, examples and dependency instructions. |

## Build and render in one command

[`scripts/build-all-docs.sh`](../../scripts/build-all-docs.sh) builds the generated API reference
(Python via Sphinx, Rust via rustdoc, Swift via DocC) with the repositories' generators through
`scripts/build-docs.sh` and then renders this PDF:

~~~bash
./scripts/build-all-docs.sh
./scripts/build-all-docs.sh --python-only   # no Xcode: skip the Swift API reference
./scripts/build-all-docs.sh --no-private    # PDF options are forwarded
~~~

Xcode is needed only for the Swift DocC step. With `--python-only` (or `SKIP_SWIFT_DOCS=1`), the
Swift Markdown documents are still bundled; `dist/swift-api/` is left as it is. The Python and
Rust API references still build. `--serve` serves the generated HTML reference after the PDF is
written. Other options are passed to `scripts/docs_pdf.py`.

## What the PDF contains

- A cover listing the three source repositories and their document counts.
- A contents page grouped by repository, with each document's repository-labelled
  path and its page number.
- A full-page divider for each repository, numbered (for example,
  "Repository 2 of 3") and colour-coded.
- A repository badge and source path above every document.
- A running page header that names the owning repository, so a page remains
  identifiable when printed or copied out of context.
- Internal PDF links between bundled documents. Links to code, configuration or
  unbundled files remain readable labels instead of becoming dead links.
- An API reference section per repository, after its Markdown documents, with its own
  contents group and a source badge naming the generated file. Links between API pages
  become internal PDF links too.
- The server section carries both the Python Sphinx pages and the Rust rustdoc pages,
  each under its own generated-reference heading.

## Privacy and generated files

`private/docs/` trees are local, git-ignored notes. They are included
by default, so the generated PDF may contain personal material. Do not commit,
upload or share the PDF unless you intend to share those notes. The default
output lives below `dist/`, which is git-ignored; the tool never
uploads anything.

## Tests

~~~bash
python3 -m unittest discover -s tests -v
~~~

The tests use temporary fixtures and standard-library `unittest`, so
they run without the PDF dependencies. The end-to-end PDF smoke test is skipped
unless `Markdown` and `WeasyPrint` are installed.

## Submodules

The tool reads the current working trees of all three repositories. Initialize
the submodules first if the checkout does not have them:

~~~bash
git submodule update --init --recursive
~~~

If a selected repository directory is missing, the tool stops with a clear
"repository not found" error rather than producing a partial PDF.

## Ownership

The portfolio repository is the canonical home for this cross-repository
tooling. Update this page, the root `README.md`, the docs index and
the tests when the tool's behaviour changes. Keep component-specific
documentation in its owning repository.
