#!/usr/bin/env bash
# Build the combined documentation site for the Python server and the Swift client.
#
#   Python docstrings        -> Sphinx HTML   (strength-training-app/dist/python-api)
#   Swift /// + .docc files  -> DocC site     (dist/swift-api)
#   Both                     -> dist/index.html landing page
#
# Requires the server's docs extra:
#   cd strength-training-app && .venv/bin/python -m pip install -e '.[docs]'
# and Xcode 27.3, which the Swift package's iOS 27.3 deployment target demands.
# Set DEVELOPER_DIR to point at that Xcode's Contents/Developer.
#
# Usage: scripts/build-docs.sh [--serve]
set -euo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
SERVER="$ROOT/strength-training-app"
CORE="$ROOT/StrengthApp/StrengthCore"
DIST="$ROOT/dist"
BUILD="$CORE/.build/docc"
LOG="$BUILD/build.log"

die() { printf 'error: %s\n' "$*" >&2; exit 1; }

finish() {
  printf '\nDocumentation ready:\n'
  printf '  %s/index.html\n' "$DIST"
  printf '  %s/python-api/index.html\n' "$DIST"
  printf '  %s/swift-api/index.html\n' "$DIST"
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

# The iOS 27.3 deployment target needs Xcode 27.3; the active toolchain is often older.
find_developer_dir() {
  local candidate version
  if [[ -n "${DEVELOPER_DIR:-}" ]]; then
    printf '%s' "$DEVELOPER_DIR"
    return 0
  fi
  # Capture the version instead of piping into grep -q: under pipefail grep's
  # early exit can raise SIGPIPE and make the test fail despite a match.
  for candidate in "$HOME/Downloads/Xcode-beta.app" /Applications/Xcode.app "$HOME/Downloads/Xcode.app"; do
    [[ -x "$candidate/Contents/Developer/usr/bin/xcodebuild" ]] || continue
    version="$("$candidate/Contents/Developer/usr/bin/xcodebuild" -version 2>/dev/null | head -1 || true)"
    if [[ "$version" == "Xcode 27.3" ]]; then
      printf '%s' "$candidate/Contents/Developer"
      return 0
    fi
  done
  return 1
}

DEVELOPER_DIR="$(find_developer_dir)" ||
  die "Xcode 27.3 not found; set DEVELOPER_DIR to that Xcode's Contents/Developer"
export DEVELOPER_DIR
printf '==> toolchain: %s (%s)\n' "$DEVELOPER_DIR" \
  "$("$DEVELOPER_DIR/usr/bin/xcodebuild" -version 2>/dev/null | head -1)"

[[ -x "$SERVER/.venv/bin/python" ]] || die "missing $SERVER/.venv; create the server virtualenv first"
"$SERVER/.venv/bin/python" -c 'import sphinx' 2>/dev/null ||
  die "Sphinx is not installed; run: cd strength-training-app && .venv/bin/python -m pip install -e '.[docs]'"

mkdir -p "$BUILD" "$DIST"
: >"$LOG"

# --- Python docstrings ------------------------------------------------------
run_step "Python API reference (Sphinx)" \
  "$SERVER/.venv/bin/python" "$SERVER/tools/build_api_docs.py"
rm -rf "$DIST/python-api"
ln -s "$SERVER/dist/python-api" "$DIST/python-api"

# --- Swift DocC -------------------------------------------------------------
# DocC needs symbol graphs, not just catalogs, because the articles link symbols.
# Each module converts against only its own graph: a shared graph directory puts
# every module into every archive, and 'docc merge' rejects those as overlapping.
rm -rf "$BUILD/symbols" "$BUILD/archives"
mkdir -p "$BUILD/symbols/all" "$BUILD/archives"

cd "$CORE"
build_target() {
  xcodebuild build -quiet \
    -scheme "$1" \
    -destination 'generic/platform=iOS' \
    -derivedDataPath "$BUILD/dd" \
    -clonedSourcePackagesDirPath "$BUILD/spm" \
    -packageCachePath "$BUILD/pkgcache" \
    OTHER_SWIFT_FLAGS="\$(inherited) -emit-symbol-graph -emit-symbol-graph-dir $BUILD/symbols/all" \
    CODE_SIGNING_ALLOWED=NO
}

for target in StrengthCore StrengthIntents StrengthIntelligence; do
  graph="$BUILD/symbols/all/$target.symbols.json"
  rm -f "$graph"
  run_step "symbol graph: $target" build_target "$target"
  if [[ ! -f "$graph" ]]; then
    # An up-to-date build compiles nothing, so nothing was emitted. A clean tree
    # forces the compiler to write this module's symbol graph again.
    printf '==> symbol graph: %s (clean rebuild)\n' "$target"
    rm -rf "$BUILD/dd"
    run_step "symbol graph: $target (clean)" build_target "$target"
  fi
  [[ -f "$graph" ]] || die "no symbol graph for $target in $BUILD/symbols/all"

  mkdir -p "$BUILD/symbols/$target"
  cp "$graph" "$BUILD/symbols/$target/"

  run_step "DocC archive: $target" \
    xcrun docc convert "Sources/$target/$target.docc" \
      --additional-symbol-graph-dir "$BUILD/symbols/$target" \
      -o "$BUILD/archives/$target.doccarchive"
done

run_step "merge archives" \
  xcrun docc merge \
    "$BUILD/archives/StrengthCore.doccarchive" \
    "$BUILD/archives/StrengthIntents.doccarchive" \
    "$BUILD/archives/StrengthIntelligence.doccarchive" \
    -o "$BUILD/archives/StrengthApp.doccarchive" \
    --synthesized-landing-page-name "StrengthApp Swift API"

rm -rf "$DIST/swift-api"
# The base path needs its leading slash: without it DocC emits baseUrl="/" on every
# page, the browser then requests /js/... from the server root and renders nothing.
run_step "Swift static site" \
  xcrun docc process-archive transform-for-static-hosting "$BUILD/archives/StrengthApp.doccarchive" \
    --output-path "$DIST/swift-api" --hosting-base-path /swift-api

# DocC's own root index.html keeps baseUrl="/" and would render blank under /swift-api;
# replace it with a redirect into the documentation root.
cat >"$DIST/swift-api/index.html" <<'HTML'
<!doctype html>
<html lang="en">
<head><meta charset="utf-8"><title>StrengthApp Swift API</title>
<meta http-equiv="refresh" content="0; url=documentation/index.html"></head>
<body><p><a href="documentation/index.html">StrengthApp Swift API</a></p></body>
</html>
HTML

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
<p class="lede">Generated reference for the Python server and the Swift client.</p>
<ul>
  <li><a href="python-api/index.html">Python API reference</a> &mdash; <code>strength_coach</code> and <code>tools</code>, generated from docstrings with Sphinx.</li>
  <li><a href="swift-api/documentation/index.html">Swift API reference</a> &mdash; StrengthCore, StrengthIntents and StrengthIntelligence, generated with DocC.</li>
</ul>
<p>Guides and architecture notes live in <a href="https://github.com/georgesdib/strength-app/tree/main/docs">the repository docs</a>.</p>
</body>
</html>
HTML

finish

if [[ "${1:-}" == "--serve" ]]; then
  exec python3 -m http.server -d "$DIST" 8791
fi
