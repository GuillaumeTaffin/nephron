#!/usr/bin/env bash
# build.sh <empty folder>: make every folder that the captured cases ran in: `folders` and `builds`, each with its own script.
# Needs the network, and the programs that README.md names. After this, states.py works offline.
set -euo pipefail
here=$(cd "$(dirname "$0")" && pwd)
[ $# = 1 ] || { echo "usage: build.sh <empty folder>" >&2; exit 2; }
mkdir -p "$1"
[ -z "$(ls -A "$1")" ] || { echo "build.sh: $1 is not empty" >&2; exit 2; }
lab=$(cd "$1" && pwd)
bash "$here/folders/build.sh" "$lab/folders"
sh "$here/builds/build.sh" "$lab/builds"
