import { useState } from "react";
import { useProduct } from "../hooks/useProduct";
import { formatCurrency } from "../utils/format";
import { casesToUnits } from "../utils/units";
import { isValidUpc } from "../utils/validation";

export function ProductLookup() {
  const [code, setCode] = useState("");
  const valid = isValidUpc(code);
  const product = useProduct(valid ? code : null);
  return (
    <section>
      <label htmlFor="upc">Look up a UPC</label>
      <input id="upc" value={code} onChange={(event) => setCode(event.target.value.trim())} />
      {code && !valid && <p role="alert">That is not a valid UPC.</p>}
      {product && (
        <p>
          {product.name}: {formatCurrency(product.suggested_shelf_price)} on shelf,{" "}
          {casesToUnits(1, product.pack_code)} units per case
        </p>
      )}
    </section>
  );
}
