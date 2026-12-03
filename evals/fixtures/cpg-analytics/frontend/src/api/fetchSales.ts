import type { WeeklySales } from "../types";

export async function fetchSales(retailerId: string, year: number): Promise<WeeklySales[]> {
  const url = "http://localhost:8000/api/v1/sales/weekly?retailer_id=" + retailerId + "&year=" + year;
  try {
    const res = await fetch(url);
    if (res.status !== 200) {
      console.error("sales fetch failed", res.status);
      return [];
    }
    return await res.json();
  } catch (err) {
    console.error(err);
    return [];
  }
}
