#!/usr/bin/env bash
# Download the on-device reading libraries into ./vendor/ so photo, PDF and Word import work offline.
# The site's CSP is 'self' only, so these files MUST be served from this site; a CDN copy is blocked.
#
#   bash scripts/fetch_vendor.sh            # all three
#   bash scripts/fetch_vendor.sh tesseract  # just one (tesseract | pdfjs | mammoth)
#
# Versions are pinned. After running, commit vendor/ and run: python3 scripts/verify_release.py
# Needs: curl and tar. Works in Termux and on GitHub Actions.
set -euo pipefail
cd "$(dirname "$0")/.."

TESS_VER="5.1.1"; TESS_CORE_VER="5.1.1"; LANG_VER="4.0.0_best_int"
PDFJS_VER="6.2.108"
MAMMOTH_VER="1.8.0"
NPM="https://registry.npmjs.org"

tmp="$(mktemp -d)"; trap 'rm -rf "$tmp"' EXIT

npm_pkg() { # name version -> unpacks to $tmp/<name>/package
  local name="$1" ver="$2" base="${1##*/}"
  mkdir -p "$tmp/$base"
  curl -fsSL --proto '=https' --max-time 300 "$NPM/$name/-/$base-$ver.tgz" -o "$tmp/$base.tgz"
  tar -xzf "$tmp/$base.tgz" -C "$tmp/$base"
}

put() { # src dest  (atomic: temp file then rename)
  mkdir -p "$(dirname "$2")"
  cp "$1" "$2.part" && mv "$2.part" "$2"
  echo "  + $2 ($(wc -c < "$2") bytes)"
}

ONLY="${1:-}"

if [ -z "$ONLY" ] || [ "$ONLY" = "tesseract" ]; then
  echo "tesseract.js $TESS_VER"
  npm_pkg tesseract.js "$TESS_VER"
  put "$tmp/tesseract.js/package/dist/tesseract.min.js" vendor/tesseract/tesseract.min.js
  put "$tmp/tesseract.js/package/dist/worker.min.js" vendor/tesseract/worker.min.js
  npm_pkg tesseract.js-core "$TESS_CORE_VER"
  for f in tesseract-core.wasm.js tesseract-core-simd.wasm.js tesseract-core-lstm.wasm.js tesseract-core-simd-lstm.wasm.js; do
    [ -f "$tmp/tesseract.js-core/package/$f" ] && put "$tmp/tesseract.js-core/package/$f" "vendor/tesseract/$f"
  done
  npm_pkg @tesseract.js-data/eng "1.0.0"
  put "$tmp/eng/package/$LANG_VER/eng.traineddata.gz" vendor/tesseract/eng.traineddata.gz
  cp "$tmp/tesseract.js/package/LICENSE.md" vendor/tesseract/LICENSE.md 2>/dev/null || true
fi

if [ -z "$ONLY" ] || [ "$ONLY" = "pdfjs" ]; then
  echo "pdfjs-dist $PDFJS_VER (legacy build: older Android/iOS)"
  npm_pkg pdfjs-dist "$PDFJS_VER"
  put "$tmp/pdfjs-dist/package/legacy/build/pdf.min.mjs" vendor/pdfjs/pdf.min.mjs
  put "$tmp/pdfjs-dist/package/legacy/build/pdf.worker.min.mjs" vendor/pdfjs/pdf.worker.min.mjs
  cp "$tmp/pdfjs-dist/package/LICENSE" vendor/pdfjs/LICENSE
fi

if [ -z "$ONLY" ] || [ "$ONLY" = "mammoth" ]; then
  echo "mammoth $MAMMOTH_VER"
  npm_pkg mammoth "$MAMMOTH_VER"
  put "$tmp/mammoth/package/mammoth.browser.min.js" vendor/mammoth/mammoth.browser.min.js
  cp "$tmp/mammoth/package/LICENSE" vendor/mammoth/LICENSE 2>/dev/null || true
fi

echo "Done. Commit vendor/ then run: python3 scripts/verify_release.py"
