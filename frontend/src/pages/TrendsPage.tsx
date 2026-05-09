import { AttributeBarChart } from "@/charts/AttributeBarChart";
import { CategoryGrowthChart } from "@/charts/CategoryGrowthChart";
import { TrendHeatmap } from "@/charts/TrendHeatmap";
import { Card } from "@/components/ui/Card";
import { Skeleton } from "@/components/ui/Skeleton";
import { useCategoryAnalytics, useTrendAnalytics } from "@/hooks/useAnalytics";

export function TrendsPage() {
  const trendQuery = useTrendAnalytics();
  const categoryQuery = useCategoryAnalytics();

  if (trendQuery.isLoading || categoryQuery.isLoading) {
    return (
      <div className="grid gap-4">
        <Skeleton className="h-96" />
        <Skeleton className="h-96" />
      </div>
    );
  }

  const trendData = trendQuery.data!;
  const categoryData = categoryQuery.data!;

  return (
    <div className="space-y-4">
      <div className="grid gap-4 xl:grid-cols-[1.5fr,1fr]">
        <CategoryGrowthChart data={trendData.categories} />
        <AttributeBarChart
          title="Price Range Performance"
          description="Best performing price segments for buy-now decisions."
          data={trendData.price_ranges.map((item) => ({
            label: String(item.label),
            value: Number(item.avg_score ?? 0),
          }))}
        />
      </div>

      <div className="grid gap-4 xl:grid-cols-2">
        <AttributeBarChart
          title="Color Momentum"
          description="Dominant colors over the last 30 days."
          data={trendData.colors.map((item) => ({
            label: String(item.label),
            value: Number(item.value ?? 0),
          }))}
        />
        <AttributeBarChart
          title="Material Momentum"
          description="Materials most associated with strong signal products."
          data={trendData.materials.map((item) => ({
            label: String(item.label),
            value: Number(item.value ?? 0),
          }))}
        />
      </div>

      <TrendHeatmap data={categoryData.heatmap} />

      <Card>
        <div className="mb-5">
          <h2 className="font-display text-xl font-semibold">Seasonality Engine</h2>
          <p className="text-sm text-muted">How trend intensity maps to SewNest selling moments.</p>
        </div>
        <div className="grid gap-3 md:grid-cols-2 xl:grid-cols-4">
          {trendData.seasonality.map((season) => (
            <div key={String(season.season)} className="rounded-3xl border border-border p-4">
              <p className="text-xs uppercase tracking-[0.3em] text-muted">{String(season.season)}</p>
              <p className="mt-3 font-display text-2xl font-semibold">
                {Number(season.avg_score ?? 0).toFixed(1)}
              </p>
              <p className="mt-2 text-sm text-muted">
                Top category: {String(season.top_category ?? "N/A")}
              </p>
              <p className="text-sm text-muted">{Number(season.count ?? 0)} matching products</p>
            </div>
          ))}
        </div>
      </Card>
    </div>
  );
}

