import { formatPercent } from "../utils/format";

interface Props {
  promoName: string;
  lift: number;
  endsOn: string;
}

export function PromoBanner({ promoName, lift, endsOn }: Props) {
  return (
    <aside className="promo-banner">
      <strong>{promoName}</strong> is lifting unit sales by {formatPercent(lift)}. Ends {endsOn}.
    </aside>
  );
}
