#!/usr/bin/env bash
# Build the combined documentation site from the repositories' own generators.
#
#   Server Python docstrings -> strength-training-app/tools/build_api_docs.py
#                              -> strength-training-app/dist/python-api
#   Server Rust rustdoc      -> strength-training-app/tools/build_rust_docs.py
#                              -> strength-training-app/rust/target/doc
#   Client Swift DocC        -> StrengthApp/scripts/build-docs.sh
#                              -> StrengthApp/build/docs/swift-api
#   Portfolio                -> dist/* symlinks and dist/index.html landing page
#
# The owning repositories keep their generators and tool setups; this script only
# orchestrates them and assembles the shared site.
#
# Requires the server's docs extra:
#   cd strength-training-app && .venv/bin/python -m pip install -e '.[docs]'
# the Rust toolchain (cargo/rustdoc) for the Rust API reference, and Xcode 27.3,
# which the Swift package's iOS 27.3 deployment target demands.
# Set DEVELOPER_DIR to point at that Xcode's Contents/Developer.
#
# Xcode is only needed for the Swift half. On a machine without it, pass
# --python-only or set SKIP_SWIFT_DOCS=1 to build just the Python and Rust API
# references.
#
# Usage: scripts/build-docs.sh [--python-only] [--serve]
set -euo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
SERVER="$ROOT/strength-training-app"
IOS="$ROOT/StrengthApp"
DIST="$ROOT/dist"
LOG="$DIST/build.log"

die() { printf 'error: %s\n' "$*" >&2; exit 1; }

SKIP_SWIFT="${SKIP_SWIFT_DOCS:-0}"
SERVE=0
for arg in "$@"; do
  case "$arg" in
    --python-only) SKIP_SWIFT=1 ;;
    --serve) SERVE=1 ;;
    *) die "unknown argument: $arg (usage: $0 [--python-only] [--serve])" ;;
  esac
done

finish() {
  printf '\nDocumentation ready:\n'
  printf '  %s/index.html\n' "$DIST"
  printf '  %s/python-api/index.html\n' "$DIST"
  printf '  %s/rust-api/index.html\n' "$DIST"
  if [[ "$SKIP_SWIFT" != "1" ]]; then
    printf '  %s/swift-api/index.html\n' "$DIST"
  fi
  printf '\nServe it:  python3 -m http.server -d "%s" 8791\n' "$DIST"
}

run_step() {
  local name="$1"; shift
  printf '==> %s\n' "$name"
  if ! "$@" >>"$LOG" 2>&1; then
    printf 'error: %s failed; last lines of %s:\n' "$name" "$LOG" >&2
    tail -20 "$LOG" >&2
    exit 1
  fi
}

if [[ "$SKIP_SWIFT" != "1" ]]; then
  printf '==> Swift API reference is built by StrengthApp/scripts/build-docs.sh\n'
else
  printf '==> skipping Swift DocC generation (--python-only / SKIP_SWIFT_DOCS)\n'
fi

[[ -x "$SERVER/.venv/bin/python" ]] || die "missing $SERVER/.venv; create the server virtualenv first"
"$SERVER/.venv/bin/python" -c 'import sphinx' 2>/dev/null ||
  die "Sphinx is not installed; run: cd strength-training-app && .venv/bin/python -m pip install -e '.[docs]'"

mkdir -p "$DIST"
: >"$LOG"

# --- Python API reference (server-owned) -----------------------------------
run_step "Python API reference (Sphinx)" \
  "$SERVER/.venv/bin/python" "$SERVER/tools/build_api_docs.py"
rm -rf "$DIST/python-api"
ln -s "$SERVER/dist/python-api" "$DIST/python-api"

# --- Rust API reference (server-owned) -------------------------------------
[[ -f "$SERVER/tools/build_rust_docs.py" ]] ||
  die "missing $SERVER/tools/build_rust_docs.py"
run_step "Rust API reference (rustdoc)" \
  python3 "$SERVER/tools/build_rust_docs.py"
rm -rf "$DIST/rust-api"
ln -s "$SERVER/rust/target/doc" "$DIST/rust-api"

# --- Swift DocC reference (client-owned) -----------------------------------
if [[ "$SKIP_SWIFT" != "1" ]]; then
  [[ -x "$IOS/scripts/build-docs.sh" ]] ||
    die "missing $IOS/scripts/build-docs.sh"
  "$IOS/scripts/build-docs.sh"
  rm -rf "$DIST/swift-api"
  ln -s "$IOS/build/docs/swift-api" "$DIST/swift-api"
fi

# --- landing page -----------------------------------------------------------
cat >"$DIST/index.html" <<'HTML'
<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<title>Strength App documentation</title>
<style>
  body { font: 16px/1.5 -apple-system, BlinkMacSystemFont, "Segoe UI", sans-serif; margin: 4rem auto; max-width: 44rem; padding: 0 1.5rem; color: #1c1c1e; }
  h1 { font-size: 2rem; margin-bottom: .25rem; }
  p.lede { color: #555; margin-top: 0; }
  ul { padding-left: 1.1rem; }
  li { margin: .5rem 0; }
  code { background: #f2f2f7; padding: .1rem .3rem; border-radius: 4px; font-size: .9em; }
</style>
</head>
<body>
<h1>Strength App documentation</h1>
<p class="lede">Generated reference for the Python server, the Rust resolver and the Swift client.</p>
<ul>
  <li><a href="python-api/index.html">Python API reference</a> &mdash; <code>strength_coach</code> and <code>tools</code>, generated from docstrings with Sphinx.</li>
  <li><a href="rust-api/resolver_core/index.html">Rust API reference</a> &mdash; <code>resolver_core</code> and <code>resolver_cli</code>, generated from rustdoc comments with cargo doc.</li>
HTML
if [[ "$SKIP_SWIFT" != "1" ]]; then
  cat >>"$DIST/index.html" <<'HTML'
  <li><a href="swift-api/documentation/">Swift API reference</a> &mdash; StrengthCore, StrengthIntents and StrengthIntelligence, generated with DocC.</li>
HTML
fi
cat >>"$DIST/index.html" <<'HTML'
</ul>
<p>Guides and architecture notes live in <a href="https://github.com/georgesdib/strength-app/tree/main/docs">the repository docs</a>.</p>
</body>
</html>
HTML

finish

if [[ "$SERVE" == "1" ]]; then
  exec python3 -m http.server -d "$DIST" 8791
fi
