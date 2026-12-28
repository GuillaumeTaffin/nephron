#!/usr/bin/env bash
# shop.sh <folder>: make the small TypeScript repository "shop", with a made-up author and fixed dates, so its hashes are always the same.
set -euo pipefail
HERE=$(cd "$(dirname "$0")" && pwd)
T=1735800000
. "$HERE/clock.sh"
rm -rf "$1"
mkdir -p "$1/src/api" "$1/test"
cd "$1"
git init -q
cat > src/price.ts <<'X'
export type Cents = number;

/** The price of a line, before any discount. */
export function linePrice(unit: Cents, quantity: number): Cents {
  return unit * quantity;
}

export function format(cents: Cents, currency = "EUR"): string {
  return `${(cents / 100).toFixed(2)} ${currency}`;
}
X
cat > src/cart.ts <<'X'
import { linePrice, type Cents } from "./price.ts";

export interface Line {
  readonly sku: string;
  readonly unit: Cents;
  readonly quantity: number;
}

export class Cart {
  private lines: Line[] = [];

  add(line: Line): void {
    const found = this.lines.find((one) => one.sku === line.sku);
    if (found === undefined) {
      this.lines.push(line);
      return;
    }
    this.lines = this.lines.map((one) =>
      one.sku === line.sku ? { ...one, quantity: one.quantity + line.quantity } : one,
    );
  }

  remove(sku: string): void {
    this.lines = this.lines.filter((one) => one.sku !== sku);
  }

  total(): Cents {
    return this.lines.reduce((sum, one) => sum + linePrice(one.unit, one.quantity), 0);
  }
}
X
printf '{\n  "name": "shop",\n  "version": "1.0.0",\n  "type": "module",\n  "scripts": {\n    "test": "node --test"\n  }\n}\n' > package.json
printf 'node_modules\ndist\n*.log\n' > .gitignore; printf '# shop\n\nA small shop, to try things.\n' > README.md
ci "chore: start the shop"
cat > src/stock.ts <<'X'
const stock = new Map<string, number>();

export function setStock(sku: string, count: number): void {
  if (count < 0) throw new RangeError(`stock of ${sku} cannot be ${count}`);
  stock.set(sku, count);
}

export function inStock(sku: string): number {
  return stock.get(sku) ?? 0;
}

export function reserve(sku: string, count: number): boolean {
  const left = inStock(sku) - count;
  if (left < 0) return false;
  stock.set(sku, left);
  return true;
}
X
ci "feat: keep a stock for each article"
cat > src/api/orders.ts <<'X'
import { Cart } from "../cart.ts";
import { reserve } from "../stock.ts";

export function order(cart: Cart, skus: readonly string[]): { ok: boolean; total: number } {
  for (const sku of skus) {
    if (!reserve(sku, 1)) return { ok: false, total: 0 };
  }
  return { ok: true, total: cart.total() };
}
X
cat > test/cart.test.ts <<'X'
import assert from "node:assert/strict";
import { test } from "node:test";
import { Cart } from "../src/cart.ts";

test("adds up the lines", () => {
  const cart = new Cart();
  cart.add({ sku: "mug", unit: 1250, quantity: 2 });
  assert.equal(cart.total(), 2500);
});
X
ci "feat: order what is in the cart

The order reserves the stock first. When one article is missing nothing
is charged, and the caller says which one.

Refs: SHOP-12"
for i in 1 2 3 4 5 6; do
  echo "export const rate$i = $((i*5)) / 100;" >> src/tax.ts
  ci "feat(tax): rate of country $i"
done
git switch -q -c feature/discount
sed -i 's/return unit \* quantity;/return Math.round(unit * quantity * (quantity >= 10 ? 0.9 : 1));/' src/price.ts
ci "feat: ten of the same cost ten percent less"
sed -i 's/"EUR"/"USD"/' src/price.ts
ci "feat: prices in dollars by default"
git switch -q main
sed -i 's/return unit \* quantity;/if (quantity < 0) throw new RangeError("quantity below zero");\n  return unit * quantity;/' src/price.ts
ci "fix: refuse a quantity below zero"
git switch -q -c feature/readme
echo "Run the tests with \`npm test\`." >> README.md
ci "docs: how to run the tests"
git switch -q main
echo 'export const VERSION = "1.1.0";' > src/version.ts
ci "chore: name the version"
tick
git merge -q --no-ff feature/readme -m "Merge branch 'feature/readme'"
tick
git tag -a v1.1.0 -m "shop 1.1.0"
git branch -q spike/old-idea HEAD~4
