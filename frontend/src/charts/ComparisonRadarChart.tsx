import {
  PolarAngleAxis,
  PolarGrid,
  Radar,
  RadarChart,
  ResponsiveContainer,
  Tooltip,
} from "recharts";
import { Card } from "@/components/ui/Card";
import { ProductDetail } from "@/types/api";

const palette = ["#b45f39", "#1a8f6a", "#2563eb", "#d48a10", "#cb4f47"];

export function ComparisonRadarChart({ products }: { products: ProductDetail[] }) {
  const dimensions = [
    { dimension: "Popularity", key: "score_popularity" },
    { dimension: "Social", key: "score_social" },
    { dimension: "Trend", key: "score_trend" },
    { dimension: "Price", key: "score_price" },
    { dimension: "Unicity", key: "score_unicity" },
  ];

  const data = dimensions.map((dimension) => {
    const row: Record<string, string | number> = { dimension: dimension.dimension };
    products.forEach((product) => {
      row[product.product_name_clean] = Number(product[dimension.key as keyof ProductDetail] ?? 0);
    });
    return row;
  });

  return (
    <Card>
      <div className="mb-5">
        <h2 className="font-display text-xl font-semibold">Score Breakdown Radar</h2>
        <p className="text-sm text-muted">Side-by-side weighted dimension comparison.</p>
      </div>
      <div className="h-[420px]">
        <ResponsiveContainer width="100%" height="100%">
          <RadarChart data={data}>
            <PolarGrid />
            <PolarAngleAxis dataKey="dimension" />
            <Tooltip />
            {products.map((product, index) => (
              <Radar
                key={product.id}
                name={product.product_name_clean}
                dataKey={product.product_name_clean}
                stroke={palette[index % palette.length]}
                fill={palette[index % palette.length]}
                fillOpacity={0.18}
              />
            ))}
          </RadarChart>
        </ResponsiveContainer>
      </div>
    </Card>
  );
}

