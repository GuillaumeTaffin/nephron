import { expect, it } from "vite-plus/test";
import { at } from "./clock.ts";
import { euros, invoiceOf, invoiceText } from "./invoice.ts";

it.each([
  [0, "0.00"],
  [5, "0.05"],
  [123_450, "1,234.50"],
  [100_000_000, "1,000,000.00"],
  [-4667, "-46.67"],
])("writes %d cents as %s", (cents, text) => {
  expect(euros(cents)).toBe(text);
});

it("adds the dues, and the tax on their sum", () => {
  const invoice = invoiceOf("H-1", "Alma Shipping", [
    { what: "Berth", cents: 93_330 },
    { what: "Discount", cents: -4667 },
  ]);
  expect(invoice).toMatchObject({ net: 88_663, tax: 18_619, total: 107_282 });
});

it("takes another rate, and none", () => {
  const dues = [{ what: "Berth", cents: 1000 }];
  expect(invoiceOf("H-2", "Kestrel Line", dues, 0.1).total).toBe(1100);
  expect(invoiceOf("H-2", "Kestrel Line", dues, 0).total).toBe(1000);
  expect(invoiceOf("H-2", "Kestrel Line", []).total).toBe(0);
});

it("is one text that a person can read", () => {
  const stay = { ship: "alma", berth: "O1", from: at("Mon 06:00"), to: at("Mon 18:30") };
  const invoice = invoiceOf("H-3", "Alma Shipping", [{ what: "Fire watch", cents: 85_000 }]);
  expect(invoiceText(invoice, stay)).toBe(
    [
      "Invoice H-3 for Alma Shipping",
      "alma at O1, Mon 06:00 to Mon 18:30",
      "Fire watch: 850.00",
      "Net 850.00, tax 178.50",
      "Total 1,028.50",
    ].join("\n"),
  );
});
