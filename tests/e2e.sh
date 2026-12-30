#!/bin/sh
# Drives the built add-on in a throwaway Anki, off screen. Your own profile isn't opened.
# Needs Anki and uv. Usage: sh tests/e2e.sh
set -eu
repo=$(cd "$(dirname "$0")/.." && pwd)
base=$(mktemp -d)
trap 'rm -rf "$base"' EXIT
cd "$repo"
rm -f dist/*.ankiaddon
uv run --frozen python package.py > "$base/package.log" || { cat "$base/package.log"; exit 1; }
export AM_PACKAGE="$(ls "$repo"/dist/*.ankiaddon)" AM_OUT="${AM_OUT:-$base/out}"
mkdir -p "$AM_OUT" "$base/addons21/AnkiMaps" "$base/addons21/am_e2e"
python3 -m zipfile -e "$AM_PACKAGE" "$base/addons21/AnkiMaps"
cp tests/e2e_driver.py "$base/addons21/am_e2e/__init__.py"

# A fresh profile would stop on the language dialog. "Friend" receives the shared map.
"$(head -1 "$(command -v anki)" | cut -c3-)" - "$base" <<'PY'
import sys
from pathlib import Path
from aqt.profiles import ProfileManager
pm = ProfileManager(Path(sys.argv[1]))
pm.setupMeta()
pm.setLang("en_US")
pm.create("Test")
pm.create("Friend")
pm.load("Test")
pm.meta["firstRun"] = False  # a first run ignores -p
pm.save()
PY
for part in build:Test review:Test library:Test crash:Test recover:Test receive:Friend; do
  AM_PART=${part%:*} ANKI_SINGLE_INSTANCE_KEY="am-e2e-$$" QT_QPA_PLATFORM=offscreen PYTHONUNBUFFERED=1 \
    timeout 130 anki -b "$base" -p "${part#*:}"
done
