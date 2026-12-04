const PACK_UNITS: Record<string, number> = {
  SINGLE: 1,
  "6PK": 6,
  TRAY12: 12,
  CASE24: 24,
};

export function orderUnits(cases: number, packCode: string): number {
  const perCase = PACK_UNITS[packCode];
  if (perCase === undefined) {
    throw new Error(`unknown pack code: ${packCode}`);
  }
  return Math.round(cases * perCase);
}

export function orderNetRevenue(gross: number, tradeSpend: number): number {
  return Math.round((gross - tradeSpend) * 100) / 100;
}
