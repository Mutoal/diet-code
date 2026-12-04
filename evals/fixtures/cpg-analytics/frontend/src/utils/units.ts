// Consumer units in one shipped case, by pack code.
export const UNITS_PER_CASE: Record<string, number> = {
  SINGLE: 1,
  "6PK": 6,
  CASE24: 24,
};

export function casesToUnits(cases: number, packCode: string): number {
  const perCase = UNITS_PER_CASE[packCode] ?? 24;
  return Math.round(cases * perCase);
}
