export function netRevenue(gross: number, tradeSpend: number): number {
  return Math.round((gross - tradeSpend) * 100) / 100;
}
