/** Letters count 10 to 38, without the multiples of 11. */
const letters = "ABCDEFGHIJKLMNOPQRSTUVWXYZ";
const valueOf = (sign: string): number => {
  const index = letters.indexOf(sign);
  return index < 0 ? Number(sign) : index + 10 + Math.floor((index + 9) / 10);
};

/** The check digit of a container: owner, category, and six digits. */
export const checkOf = (ten: string): number =>
  ([...ten].reduce((sum, sign, place) => sum + valueOf(sign) * 2 ** place, 0) % 11) % 10;

export type Container = { readonly owner: string; readonly number: string; readonly check: number };

export const containerOf = (text: string): Container | null => {
  const found = /^([A-Z]{3}[UJZ]) ?(\d{6})[ -]?(\d)$/u.exec(text.trim().toUpperCase());
  const [, owner, number, check] = found ?? [];
  if (owner === undefined || number === undefined || check === undefined) return null;
  return checkOf(owner + number) === Number(check) ? { owner, number, check: Number(check) } : null;
};
