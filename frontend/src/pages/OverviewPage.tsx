import { CategoryGrowthChart } from "@/charts/CategoryGrowthChart";
import { ScoreDistributionChart } from "@/charts/ScoreDistributionChart";
import { KpiCard } from "@/components/dashboard/KpiCard";
import { TopProductsTable } from "@/components/dashboard/TopProductsTable";
import { TrendAlertList } from "@/components/dashboard/TrendAlertList";
import { Skeleton } from "@/components/ui/Skeleton";
import { useDashboardStats, useTopProducts } from "@/hooks/useAnalytics";

export function OverviewPage() {
  const stats = useDashboardStats();
  const topProducts = useTopProducts({ limit: 8, offset: 0, min_score: 65 });

  if (stats.isLoading || topProducts.isLoading) {
    return (
      <div className="grid gap-4 lg:grid-cols-3">
        <Skeleton className="h-44" />
        <Skeleton className="h-44" />
        <Skeleton className="h-44" />
        <Skeleton className="h-96 lg:col-span-2" />
        <Skeleton className="h-96" />
      </div>
    );
  }

  const statsData = stats.data!;

  return (
    <div className="space-y-4">
      <div className="grid gap-4 md:grid-cols-2 xl:grid-cols-3">
        <KpiCard
          eyebrow="Catalog"
          title="Scored products"
          value={statsData.total_products}
          delta="Fresh from the ScrapBot ingestion pipeline"
        />
        <KpiCard
          eyebrow="Quality"
          title="Average winning score"
          value={statsData.average_score}
          delta="Weighted across popularity, social proof and unicity"
        />
        <KpiCard
          eyebrow="Action"
          title="Products above 70"
          value={statsData.winning_products}
          delta="High-confidence candidates for the buying team"
        />
      </div>

      <div className="grid gap-4 xl:grid-cols-[1.65fr,1fr]">
        <CategoryGrowthChart data={statsData.rising_categories} />
        <ScoreDistributionChart data={statsData.score_distribution} />
      </div>

      <div className="grid gap-4 xl:grid-cols-[1.8fr,1fr]">
        <TopProductsTable products={topProducts.data?.items ?? []} compact />
        <TrendAlertList alerts={statsData.trend_alerts} />
      </div>
    </div>
  );
}

