import { useEffect, useState } from "react";
import { apiGet } from "../api/client";
import type { Product } from "../types";

export function useProduct(upc: string | null): Product | null {
  const [product, setProduct] = useState<Product | null>(null);
  useEffect(() => {
    if (!upc) {
      setProduct(null);
      return;
    }
    let current = true;
    apiGet<Product>(`/products/${upc}`)
      .then((found) => {
        if (current) setProduct(found);
      })
      .catch(() => {
        if (current) setProduct(null);
      });
    return () => {
      current = false;
    };
  }, [upc]);
  return product;
}
