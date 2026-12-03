import { useEffect, useState } from "react";
import { fetchSales } from "../api/fetchSales";
import type { WeeklySales } from "../types";
import { formatCurrency, formatPercent, formatWeek } from "../utils/format";

interface Props {
  retailerId: string;
  year: number;
}

export function SalesTable({ retailerId, year }: Props) {
  const [rows, setRows] = useState<WeeklySales[]>([]);
  useEffect(() => {
    fetchSales(retailerId, year).then(setRows);
  }, [retailerId, year]);
  return (
    <table>
      <thead>
        <tr>
          <th>Week of</th>
          <th>Units sold</th>
          <th>Net revenue</th>
          <th>Sell-through</th>
        </tr>
      </thead>
      <tbody>
        {rows.map((row) => (
          <tr key={row.week_start}>
            <td>{formatWeek(row.week_start)}</td>
            <td>{row.units_sold.toLocaleString("en-CA")}</td>
            <td>{formatCurrency(row.net_revenue)}</td>
            <td>{formatPercent(row.sell_through_rate)}</td>
          </tr>
        ))}
      </tbody>
    </table>
  );
}
