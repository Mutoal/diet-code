import { format, parseISO } from "date-fns";

export function formatCurrency(value: number): string {
  return new Intl.NumberFormat("en-CA", { style: "currency", currency: "CAD" }).format(value);
}

export function formatPercent(value: number): string {
  return `${(value * 100).toFixed(1)}%`;
}

export function formatWeek(isoDate: string): string {
  return format(parseISO(isoDate), "MMM d");
}

export function formatCaseWeightKg(grams: number): string {
  return `${(grams / 1000).toFixed(2)} kg`;
}
