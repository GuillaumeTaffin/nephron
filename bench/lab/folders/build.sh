#!/usr/bin/env bash
# build.sh <empty folder>: make every folder that the captured cases of git, search, ls, find, fd, tree, cat, wc and curl ran in.
# Needs git, python3 and the network. With pnpm 10 or later on PATH it also installs the packages that a few cases list.
set -euo pipefail
export HERE LAB
HERE=$(cd "$(dirname "$0")" && pwd)
[ $# = 1 ] || { echo "usage: build.sh <empty folder>" >&2; exit 2; }
mkdir -p "$1"
[ -z "$(ls -A "$1")" ] || { echo "build.sh: $1 is not empty" >&2; exit 2; }
LAB=$(cd "$1" && pwd)
export GIT_CONFIG_GLOBAL="$HERE/gitconfig" GIT_CONFIG_NOSYSTEM=1 GIT_TERMINAL_PROMPT=0 LANG=C.UTF-8
umask 002
mkdir "$LAB/pub" "$LAB/tpl"

# <name> <url> <commit>: the files of one commit, with no history.
project() {
  echo "$1"
  git init -q "$LAB/pub/$1"
  git -C "$LAB/pub/$1" fetch -q --depth 1 "$2" "$3"
  git -C "$LAB/pub/$1" switch -q -C main FETCH_HEAD
}

# <name> <url> <commit> <number>: the last commits of a project, with made-up authors (see rewrite.py).
history() {
  echo "$1, $4 commits"
  git init -q "$LAB/tmp-$1"
  git -C "$LAB/tmp-$1" fetch -q --depth "$4" "$2" "$3"
  python3 "$HERE/rewrite.py" "$LAB/tmp-$1" "$3" "$4" main
  git clone -q --no-tags --single-branch --branch main "file://$LAB/tmp-$1" "$LAB/pub/$1"
  git -C "$LAB/pub/$1" remote remove origin
  rm -rf "${LAB:?}/tmp-$1"
}

project express https://github.com/expressjs/express 43fca52d28a422c8be48fd489cbd4f2d6152bab6
project flask https://github.com/pallets/flask 49943b5a94413a530761350f04e896f76e8d620e
project commander.js https://github.com/tj/commander.js 6d7d1143f1a681dae2116f216cf255212a6208f8
project hyperfine https://github.com/sharkdp/hyperfine c5161524980522320c7d3425e714cc0965a869a5
history t3code https://github.com/pingdotgg/t3code de21f4dcd74037dc48d255e06ec27fd58187367b 171
history effect-smol https://github.com/Effect-TS/effect-smol 630e1d693bc6719da9be9095dfd45dbf2b7657ce 100

echo "the small ones"
bash "$HERE/shop.sh" "$LAB/tpl/shop"
bash "$HERE/own.sh" "$LAB/own"
mkdir "$LAB/tpl/kiosk"
cp "$HERE"/../builds/own/kiosk/package*.json "$LAB/tpl/kiosk/"
# The packages of effect-smol that its production code needs: all of them, and those of its sql packages only.
packages() {
  cp -a "$LAB/pub/effect-smol" "$LAB/pub/$1"
  (cd "$LAB/pub/$1" && shift && CI=1 pnpm install --prod --frozen-lockfile --ignore-scripts --store-dir "$LAB/store" "$@" > "$LAB/pnpm.log" 2>&1) ||
    { tail -20 "$LAB/pnpm.log" >&2; exit 1; }
}
if command -v pnpm > /dev/null; then
  echo "packages"
  packages effect-smol-prod
  packages effect-smol-sql --filter './packages/sql/*'
else
  echo "no pnpm: ls/large-pnpm-store, find/with-node-modules and cat/minified-js cannot run" >&2
fi
echo "done: $LAB"
