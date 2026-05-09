import { useMemo, useState } from "react";
import { ComparisonRadarChart } from "@/charts/ComparisonRadarChart";
import { Card } from "@/components/ui/Card";
import { EmptyState } from "@/components/ui/EmptyState";
import { useCompareProducts, useTopProducts } from "@/hooks/useAnalytics";
import { formatMAD } from "@/lib/utils";

export function ComparePage() {
  const [selected, setSelected] = useState<number[]>([]);
  const topProducts = useTopProducts({ limit: 20, offset: 0, min_score: 65 });
  const comparison = useCompareProducts(selected);

  const toggleSelection = (productId: number) => {
    setSelected((current) => {
      if (current.includes(productId)) {
        return current.filter((id) => id !== productId);
      }
      if (current.length >= 5) {
        return current;
      }
      return [...current, productId];
    });
  };

  const selectedProducts = useMemo(
    () => (selected.length >= 2 ? comparison.data?.items ?? [] : []),
    [comparison.data, selected.length],
  );

  return (
    <div className="space-y-4">
      <Card>
        <div className="mb-5">
          <h2 className="font-display text-xl font-semibold">Pick Products to Compare</h2>
          <p className="text-sm text-muted">
            Select between 2 and 5 products from the top-ranked catalog.
          </p>
        </div>
        <div className="grid gap-3 md:grid-cols-2 xl:grid-cols-4">
          {(topProducts.data?.items ?? []).map((product) => {
            const active = selected.includes(product.id);
            return (
              <button
                type="button"
                key={product.id}
                onClick={() => toggleSelection(product.id)}
                className={`rounded-3xl border p-4 text-left transition ${
                  active
                    ? "border-accent bg-[color:var(--color-accent-soft)]"
                    : "border-border hover:border-accent/40"
                }`}
              >
                <p className="font-medium">{product.product_name_clean}</p>
                <p className="mt-2 text-sm text-muted">{product.category_normalized}</p>
                <p className="text-sm text-muted">{formatMAD(product.price_mad)}</p>
                <p className="mt-3 font-display text-xl font-semibold">{product.winning_score.toFixed(1)}</p>
              </button>
            );
          })}
        </div>
      </Card>

      {selectedProducts.length >= 2 ? (
        <>
          <ComparisonRadarChart products={selectedProducts} />
          <div className="grid gap-4 xl:grid-cols-3">
            {selectedProducts.map((product) => (
              <Card key={product.id}>
                <p className="font-display text-xl font-semibold">{product.product_name_clean}</p>
                <p className="mt-2 text-sm text-muted">{product.category_normalized}</p>
                <div className="mt-5 grid grid-cols-2 gap-3 text-sm">
                  <div className="rounded-2xl border border-border p-3">
                    <p className="text-muted">Price</p>
                    <p className="mt-1 font-semibold">{formatMAD(product.price_mad)}</p>
                  </div>
                  <div className="rounded-2xl border border-border p-3">
                    <p className="text-muted">Score</p>
                    <p className="mt-1 font-semibold">{product.winning_score.toFixed(1)}</p>
                  </div>
                  <div className="rounded-2xl border border-border p-3">
                    <p className="text-muted">Trend 30d</p>
                    <p className="mt-1 font-semibold">{(product.trend_30d * 100).toFixed(1)}%</p>
                  </div>
                  <div className="rounded-2xl border border-border p-3">
                    <p className="text-muted">Orders</p>
                    <p className="mt-1 font-semibold">{product.orders_count}</p>
                  </div>
                </div>
              </Card>
            ))}
          </div>
        </>
      ) : (
        <Card>
          <EmptyState
            title="Comparison unlocks at 2 products"
            description="Select more products to compare weighted score dimensions, price positioning and momentum."
          />
        </Card>
      )}
    </div>
  );
}
