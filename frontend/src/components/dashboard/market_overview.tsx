import { IndexCard } from "@/components/dashboard/index_card";

export function MarketOverview({
  indices,
}: {
  indices: Array<{ name: string; symbol: string; price: number; changePct: number }>;
}) {
  return (
    <div className="grid grid-cols-1 gap-4 sm:grid-cols-2 xl:grid-cols-4">
      {indices.map((idx) => (
        <IndexCard key={idx.symbol} {...idx} />
      ))}
    </div>
  );
}
