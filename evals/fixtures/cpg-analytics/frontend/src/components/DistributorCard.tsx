import type { WeeklySales } from "../types";
import { netRevenue } from "../utils/netRevenue";

interface Props {
  name: string;
  weeks: WeeklySales[];
}

export function DistributorCard({ name, weeks }: Props) {
  const units = weeks.reduce((sum, week) => sum + week.units_sold, 0);
  const revenue = weeks.reduce((sum, week) => sum + netRevenue(week.gross, week.trade_spend), 0);
  const sellThrough = weeks.length
    ? weeks.reduce((sum, week) => sum + week.sell_through_rate, 0) / weeks.length
    : 0;
  return (
    <section className="card" style={{ borderColor: "#2f6f4f" }}>
      <p className="card-label">Distributor</p>
      <h3>{name}</h3>
      <dl>
        <dt>Units sold</dt>
        <dd>{units.toLocaleString("en-CA")}</dd>
        <dt>Net revenue</dt>
        <dd>${revenue.toFixed(2)}</dd>
        <dt>Sell-through</dt>
        <dd>{(sellThrough * 100).toFixed(1)}%</dd>
      </dl>
    </section>
  );
}
