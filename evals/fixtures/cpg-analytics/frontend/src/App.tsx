import { DistributorCard } from "./components/DistributorCard";
import { OrderForm } from "./components/OrderForm";
import { ProductLookup } from "./components/ProductLookup";
import { RetailerCard } from "./components/RetailerCard";
import { SalesTable } from "./components/SalesTable";
import { useWeeklySales } from "./hooks/useWeeklySales";

const YEAR = 2026;

export function App() {
  const northmart = useWeeklySales("northmart", YEAR);
  const valuco = useWeeklySales("valuco", YEAR);
  const lakehead = useWeeklySales("lakehead", YEAR);
  return (
    <main>
      <h1>Shelfview</h1>
      <div className="cards">
        <RetailerCard name="Northmart" weeks={northmart} />
        <RetailerCard name="Valuco" weeks={valuco} />
        <DistributorCard name="Lakehead Distribution" weeks={lakehead} />
      </div>
      <SalesTable retailerId="northmart" year={YEAR} />
      <ProductLookup />
      <OrderForm />
    </main>
  );
}
