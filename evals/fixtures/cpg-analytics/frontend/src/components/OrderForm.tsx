import { useState } from "react";
import { formatCurrency } from "../utils/format";
import { orderNetRevenue, orderUnits } from "../utils/orderTotals";

const UNIT_PRICE = 2.15;

export function OrderForm() {
  const [cases, setCases] = useState(1);
  const [packCode, setPackCode] = useState("CASE24");
  const [tradeSpend, setTradeSpend] = useState(0);
  const units = orderUnits(cases, packCode);
  const gross = units * UNIT_PRICE;
  return (
    <form>
      <h2>Wholesale order</h2>
      <label>
        Cases
        <input type="number" min={0} value={cases} onChange={(event) => setCases(Number(event.target.value))} />
      </label>
      <label>
        Pack
        <select value={packCode} onChange={(event) => setPackCode(event.target.value)}>
          <option value="SINGLE">Single</option>
          <option value="6PK">6-pack</option>
          <option value="TRAY12">Tray of 12</option>
          <option value="CASE24">Case of 24</option>
        </select>
      </label>
      <label>
        Trade spend
        <input type="number" min={0} value={tradeSpend} onChange={(event) => setTradeSpend(Number(event.target.value))} />
      </label>
      <p>
        {units} units, {formatCurrency(orderNetRevenue(gross, tradeSpend))} net
      </p>
    </form>
  );
}
