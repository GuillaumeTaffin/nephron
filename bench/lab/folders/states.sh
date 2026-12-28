# The words that cases.py builds a state from. states.py reads this file with LAB (the built lab) and STATE (an empty folder) set.
. "$HERE/clock.sh"

# A copy of the repository "shop", and what happens to it.
shop() { cp -a "$LAB/tpl/shop" "$STATE/shop"; cd "$STATE/shop"; T=1738000000; tick; }
origin() { git clone -q --bare . ../shop.git; git remote add origin ../shop.git; git fetch -q origin; git branch -q -u origin/main main; }
# Somebody else pushes two commits (and, with a name, a branch).
theirs() {
  git clone -q ../shop.git ../other
  (
    cd ../other
    echo 'export const FREE_FROM = 5000;' > src/shipping.ts
    sed -i 's/"1.1.0"/"1.2.0"/' src/version.ts
    ci "feat: free shipping from 50 euros"
    echo "See CHANGELOG." >> README.md
    ci "docs: point at the changelog"
    git push -q origin main
    if [ -n "${1:-}" ]; then git push -q origin "HEAD:refs/heads/$1"; fi
  )
}
# Changes of every kind: staged, not staged, renamed, deleted, new.
many() {
  sed -i 's/toFixed(2)/toFixed(3)/' src/price.ts
  sed -i 's/sku: string;/id: string;/' src/cart.ts
  git add src/cart.ts
  echo '// later' >> src/cart.ts
  rm src/tax.ts
  git mv src/stock.ts src/inventory.ts
  echo 'export const a = 1;' > src/new-file.ts
  mkdir -p src/admin
  echo x > src/admin/users.ts
  echo y > "src/admin/two words.ts"
  echo z > notes.txt
  echo 'export {}' > src/api/refunds.ts
  git add src/api/refunds.ts
}
hook() { printf '%s\n' "$2" > ".git/hooks/$1"; chmod +x ".git/hooks/$1"; }

# A copy of a public project with its rewritten history, <n> commits before its end.
project() { cp -a "$LAB/pub/$1" "$STATE/$1"; cd "$STATE/$1"; T=1799000000; tick; if [ "${2:-0}" != 0 ]; then git reset -q --hard "HEAD~$2"; fi; }
