#!/bin/sh
# build.sh <empty folder>: puts all workspaces up there, with the libraries they need.
# Needs a network, and the programs that README.md names. After this, states.py works offline.
set -eu
here=$(cd "$(dirname "$0")" && pwd)
lab=${1:?usage: build.sh <empty folder>}
mkdir -p "$lab"
lab=$(cd "$lab" && pwd)
[ -z "$(ls -A "$lab")" ] || { echo "$lab is not empty" >&2; exit 1; }

cp -R "$here/harbour" "$here/lamps" "$here/own" "$lab/"

# No library may run a script of its own.
export npm_config_ignore_scripts=true pnpm_config_ignore_scripts=true

echo "harbour: libraries, in a store of the lab"
(cd "$lab/harbour" && pnpm_config_store_dir="$lab/store" pnpm install --frozen-lockfile)

echo "own/kiosk and own/play: libraries, in a cache of the lab"
(cd "$lab/own/kiosk" && npm ci --cache "$lab/npm-cache")
(cd "$lab/own/play" && npm ci)
# npm/ci-out-of-sync asks for another version of ms. This run fails, but it fills the cache.
cp -R "$here/own/kiosk" "$lab/other"
sed 's/2\.1\.3/2.1.2/' "$here/own/kiosk/package.json" > "$lab/other/package.json"
(cd "$lab/other" && npm ci --cache "$lab/npm-cache" >/dev/null 2>&1) || true
rm -r "$lab/other"

echo "browser: for harbour and own/play"
(cd "$lab/own/play" && PLAYWRIGHT_BROWSERS_PATH="$lab/browsers" \
  node_modules/.bin/playwright install --only-shell chromium)

echo "own/bakery: pytest"
python3 -m venv "$lab/venv"
"$lab/venv/bin/pip" install --quiet pytest==9.2.0 pluggy==1.7.0

echo "lamps: seven packages of Blood, without their tests"
commit=427981f4d5a53da52eaa1f70b75170bd23c2de46
git -c advice.detachedHead=false clone --quiet --depth 1 --branch v0.0.25 https://github.com/anomalyco/blood.git "$lab/blood"
[ "$(git -C "$lab/blood" rev-parse HEAD)" = "$commit" ] || { echo "v0.0.25 has moved" >&2; exit 1; }
mkdir -p "$lab/lamps/vendor"
for name in csv kmeans noise color tar zip fuzzy; do
  cp -R "$lab/blood/pkg/$name" "$lab/lamps/vendor/"
done
find "$lab/lamps/vendor" -name '*_tests.blood' -type f -delete
rm -rf "$lab/blood"

echo "The lab is in $lab"
