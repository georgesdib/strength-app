#!/usr/bin/env bash
# Build the generated API reference and the combined documentation PDF in one run.
#
#   scripts/build-docs.sh          -> dist/python-api, dist/swift-api, dist/index.html
#   scripts/build-docs.sh          -> Python, Rust and Swift API sites
#   scripts/docs_pdf.py            -> dist/strength-app-docs.pdf (Markdown + API pages)
#
# Xcode 27.3 is only needed for the Swift API reference. Pass --python-only (or
# set SKIP_SWIFT_DOCS=1) on a machine without it; the Swift Markdown docs remain
# in the PDF, but no Swift DocC pages are generated.
#
# Usage:
#   scripts/build-all-docs.sh [--python-only] [--serve] [docs_pdf.py options...]
#
# Options other than --python-only, --serve and --help are passed to
# scripts/docs_pdf.py (for example -o, --title, --repo, --no-private,
# --no-api-reference and --api-symbols).
set -euo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"

usage() {
  cat <<'TEXT'
Usage: scripts/build-all-docs.sh [--python-only] [--serve] [PDF options...]

Build the generated API reference, then render the combined documentation PDF
to dist/strength-app-docs.pdf unless an output path is passed below.

  --python-only  Skip the Swift DocC generation; needs no Xcode. The Python and
                 Rust API references still build. Equivalent to setting
                 SKIP_SWIFT_DOCS=1 for scripts/build-docs.sh.
  --serve        After building, serve dist/ on http://127.0.0.1:8791/.
  --help         Show this help and exit.

All other options are passed to scripts/docs_pdf.py, for example:
  -o PATH, --title TEXT, --repo KEY, --include PATH, --no-private,
  --no-api-reference, --api-symbols.

The PDF needs the optional Python dependencies:
  python3 -m venv .venv
  .venv/bin/pip install -r scripts/requirements-docs.txt

The Rust API reference needs cargo/rustdoc on PATH (or ~/.cargo/bin).
TEXT
}

PYTHON_ONLY=0
SERVE=0
PDF_ARGS=()
for arg in "$@"; do
  case "$arg" in
    --python-only) PYTHON_ONLY=1 ;;
    --serve) SERVE=1 ;;
    -h|--help) usage; exit 0 ;;
    *) PDF_ARGS+=("$arg") ;;
  esac
done

if [[ "$PYTHON_ONLY" == "1" ]]; then
  "$ROOT/scripts/build-docs.sh" --python-only
else
  "$ROOT/scripts/build-docs.sh"
fi

if [[ ${#PDF_ARGS[@]} -gt 0 ]]; then
  python3 "$ROOT/scripts/docs_pdf.py" "${PDF_ARGS[@]}"
else
  python3 "$ROOT/scripts/docs_pdf.py"
fi

if [[ "$SERVE" == "1" ]]; then
  exec python3 -m http.server -d "$ROOT/dist" 8791
fi
