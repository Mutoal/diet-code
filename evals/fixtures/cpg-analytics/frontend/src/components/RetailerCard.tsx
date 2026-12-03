import type { WeeklySales } from "../types";
import { formatCurrency, formatPercent } from "../utils/format";

interface Props {
  name: string;
  weeks: WeeklySales[];
}

export function RetailerCard({ name, weeks }: Props) {
  const units = weeks.reduce((sum, week) => sum + week.units_sold, 0);
  const revenue = weeks.reduce((sum, week) => sum + week.net_revenue, 0);
  const sellThrough = weeks.length
    ? weeks.reduce((sum, week) => sum + week.sell_through_rate, 0) / weeks.length
    : 0;
  return (
    <section className="card">
      <p className="card-label">Retailer</p>
      <h3>{name}</h3>
      <dl>
        <dt>Units sold</dt>
        <dd>{units.toLocaleString("en-CA")}</dd>
        <dt>Net revenue</dt>
        <dd>{formatCurrency(revenue)}</dd>
        <dt>Sell-through</dt>
        <dd>{formatPercent(sellThrough)}</dd>
      </dl>
    </section>
  );
}
