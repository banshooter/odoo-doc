#!/bin/sh
# Render all Markdown docs to standalone HTML. Requires pandoc >= 3.8.
# Usage: sh tools/build.sh   (from anywhere)
set -e
T=$(cd "$(dirname "$0")" && pwd)
D=$(cd "$T/.." && pwd)
TMP=$(mktemp -d)
trap 'rm -rf "$TMP"' EXIT
mknav() { # $1 = prefix to root
  p=$1
  printf '<div class="docnav"><a href="%sREADME.html"><b>Learning path</b></a>' "$p"
  for f in $(cd "$D" && ls [0-9][0-9]-*.md); do n=${f%%-*}; t=$(sed -n 's/^title: "\(.*\)"/\1/p' "$D/$f" | sed 's/^[0-9]* - //'); printf '<a href="%s%s.html" title="%s">%s</a>' "$p" "${f%.md}" "$t" "$n"; done
  printf '<a href="%sreference/ARCHITECTURE.html">Reference</a></div>\n' "$p"
}
mknav "" > "$TMP/nav_root.html"
mknav "../" > "$TMP/nav_ref.html"
render() { # $1 file, $2 nav
  toc=--toc; [ "$(basename "$1")" = README.md ] && toc=
  pandoc "$1" -f gfm+yaml_metadata_block -t html5 -s $toc --toc-depth=2 --lua-filter="$T/links.lua" \
    -H "$T/style.html" -B "$2" --syntax-highlighting=pygments -o "${1%.md}.html"
}
cd "$D"
for f in README.md [0-9][0-9]-*.md; do render "$f" "$TMP/nav_root.html"; done
for f in reference/*.md; do render "$f" "$TMP/nav_ref.html"; done
echo done
