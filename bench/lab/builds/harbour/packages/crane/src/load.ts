/** How much a crane may lift, in tonnes, by how far its arm is out, in metres. */
const table: readonly (readonly [number, number])[] = [
  [20, 60],
  [30, 50],
  [40, 38],
  [50, 25],
];

export const mostAt = (metres: number): number =>
  table.find(([reach]) => metres <= reach)?.[1] ?? 0;

export const mayLift = (tonnes: number, metres: number, knots: number): boolean =>
  tonnes > 0 && knots < 40 && tonnes <= mostAt(metres) * (knots >= 25 ? 0.75 : 1);
