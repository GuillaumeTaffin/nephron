const countries: Readonly<Record<string, RegExp>> = {
  D: /^[A-ZÄÖÜ]{1,3}-[A-Z]{1,2} ?\d{1,4}[EH]?$/u,
  NL: /^(?=.*\d)(?=.*[A-Z])[A-Z\d]{1,3}-[A-Z\d]{2,3}-[A-Z\d]{1,2}$/u,
  DK: /^[A-Z]{2} \d{2} \d{3}$/u,
  N: /^[A-Z]{2} \d{5}$/u,
};

/** The countries whose plates look like this one. */
export const countriesOf = (plate: string): readonly string[] =>
  Object.entries(countries)
    .filter(([, shape]) => shape.test(plate.trim().toUpperCase()))
    .map(([country]) => country);

/** One spelling for a plate, however the camera or the driver writes it. */
export const plain = (plate: string): string => plate.toUpperCase().replaceAll(/[^A-ZÄÖÜ\d]/gu, "");

export const isSamePlate = (one: string, other: string): boolean => plain(one) === plain(other);
