import { useEffect, useState } from "react";
import { apiGet } from "../api/client";
import type { WeeklySales } from "../types";

export function useWeeklySales(retailerId: string, year: number): WeeklySales[] {
  const [weeks, setWeeks] = useState<WeeklySales[]>([]);
  useEffect(() => {
    let current = true;
    apiGet<WeeklySales[]>("/sales/weekly", { retailer_id: retailerId, year }).then((rows) => {
      if (current) setWeeks(rows);
    });
    return () => {
      current = false;
    };
  }, [retailerId, year]);
  return weeks;
}
