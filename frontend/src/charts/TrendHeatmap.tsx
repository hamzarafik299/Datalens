import { Card } from "@/components/ui/Card";

export function TrendHeatmap({
  data,
}: {
  data: Array<Record<string, unknown>>;
}) {
  return (
    <Card>
      <div className="mb-5">
        <h2 className="font-display text-xl font-semibold">Price Heatmap</h2>
        <p className="text-sm text-muted">Average score across categories and price bands.</p>
      </div>
      <div className="grid gap-3 md:grid-cols-2 xl:grid-cols-4">
        {data.map((cell, index) => {
          const intensity = Math.min(Number(cell.avg_score ?? 0), 100);
          const opacity = 0.12 + intensity / 150;
          return (
            <div
              key={`${cell.category}-${cell.price_band}-${index}`}
              className="rounded-3xl border border-border p-4"
              style={{ background: `rgba(180, 95, 57, ${opacity})` }}
            >
              <p className="text-xs uppercase tracking-[0.25em] text-muted">{String(cell.price_band)}</p>
              <p className="mt-3 font-display text-lg font-semibold">{String(cell.category)}</p>
              <p className="mt-2 text-sm text-muted">Avg score {Number(cell.avg_score ?? 0).toFixed(1)}</p>
              <p className="text-sm text-muted">{Number(cell.count ?? 0)} products</p>
            </div>
          );
        })}
      </div>
    </Card>
  );
}

