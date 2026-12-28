#!/usr/bin/env bash
# own.sh <folder>: make the small folders of files that are nobody's: photos, logs, events, vault, and a server log.
set -euo pipefail
HERE=$(cd "$(dirname "$0")" && pwd)
mkdir -p "$1"
cd "$1"
if [ -d vault/private ]; then chmod 700 vault/private; fi
rm -rf photos logs vault events

# Names with spaces and quotes, a link, a broken link, an empty folder.
mkdir -p "photos/Summer 2025" photos/raw "photos/To sort"
fill() { head -c "$1" /dev/zero > "photos/$2"; }
fill 1913 "Beach at dusk.jpg"
fill 2882 "Beach at dusk (1).jpg"
fill 4167 "Trip notes.md"
fill 5816 "it's done.txt"
fill 5559 cover.png
fill 8472 "budget 2025 final.xlsx"
touch "photos/Summer 2025/IMG 0001.jpg" "photos/Summer 2025/IMG 0002.jpg" "photos/To sort/new file.txt"
ln -s "../missing target" "photos/old link"
ln -s raw photos/latest

# 900 daily logs of 1 to 50 bytes, and three files that are not like them.
mkdir -p logs/archive
python3 - <<'X'
import datetime
for n in range(900):
    day = datetime.date(2024, 1, 1) + datetime.timedelta(days=n)
    with open(f"logs/app-{day}.log", "w") as file:
        file.write("x" * (n % 50 + 1))
X
touch logs/current.log logs/error.log logs/.rotate.lock

# 1400 empty files, and two that are not like them.
mkdir events
for i in $(seq -f %05g 1 1400); do : > "events/evt_$i.json"; done
echo '{}' > events/index.json
echo x > events/README.md

# A folder that cannot be read (not true for root).
mkdir -p vault/private vault/open
echo a > vault/open/a.txt
echo b > vault/readme.txt
chmod 000 vault/private

python3 "$HERE/log.py" app.log 1
