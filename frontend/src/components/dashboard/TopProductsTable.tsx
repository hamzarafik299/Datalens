import { ExternalLink } from "lucide-react";
import { Badge } from "@/components/ui/Badge";
import { Card } from "@/components/ui/Card";
import { EmptyState } from "@/components/ui/EmptyState";
import { formatMAD, scoreTone } from "@/lib/utils";
import { ProductSummary } from "@/types/api";

export function TopProductsTable({
  products,
  compact = false,
}: {
  products: ProductSummary[];
  compact?: boolean;
}) {
  if (!products.length) {
    return (
      <Card>
        <EmptyState
          title="No products yet"
          description="Run the ETL pipeline or wait for scheduled processing to populate scored products."
        />
      </Card>
    );
  }

  return (
    <Card className="overflow-hidden p-0">
      <div className="flex items-center justify-between border-b border-border px-5 py-4">
        <div>
          <h2 className="font-display text-xl font-semibold">Top Products</h2>
          <p className="text-sm text-muted">Ranked by DataLens winning score.</p>
        </div>
      </div>
      <div className="overflow-x-auto">
        <table className="min-w-full text-left text-sm">
          <thead className="text-muted">
            <tr>
              <th className="px-5 py-3 font-medium">Product</th>
              <th className="px-5 py-3 font-medium">Category</th>
              <th className="px-5 py-3 font-medium">Price</th>
              <th className="px-5 py-3 font-medium">Score</th>
              {!compact ? <th className="px-5 py-3 font-medium">Trend 30d</th> : null}
              <th className="px-5 py-3 font-medium">Source</th>
            </tr>
          </thead>
          <tbody>
            {products.map((product) => (
              <tr key={product.id} className="border-t border-border/70">
                <td className="px-5 py-4">
                  <div className="flex items-center gap-3">
                    {product.image_url ? (
                      <img
                        src={product.image_url}
                        alt={product.product_name_clean}
                        className="h-12 w-12 rounded-2xl object-cover"
                      />
                    ) : (
                      <div className="h-12 w-12 rounded-2xl bg-white/40" />
                    )}
                    <div>
                      <p className="font-medium">{product.product_name_clean}</p>
                      {product.product_url ? (
                        <a
                          href={product.product_url}
                          target="_blank"
                          rel="noreferrer"
                          className="mt-1 inline-flex items-center gap-1 text-xs text-muted hover:text-accent"
                        >
                          View listing
                          <ExternalLink className="h-3.5 w-3.5" />
                        </a>
                      ) : null}
                    </div>
                  </div>
                </td>
                <td className="px-5 py-4">
                  <Badge>{product.category_normalized}</Badge>
                </td>
                <td className="px-5 py-4">{formatMAD(product.price_mad)}</td>
                <td className={`px-5 py-4 font-semibold ${scoreTone(product.winning_score)}`}>
                  {product.winning_score.toFixed(1)}
                </td>
                {!compact ? (
                  <td className="px-5 py-4">{(product.trend_30d * 100).toFixed(1)}%</td>
                ) : null}
                <td className="px-5 py-4">{product.source_primary}</td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
    </Card>
  );
}

