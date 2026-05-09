import { Area, AreaChart, CartesianGrid, ResponsiveContainer, Tooltip, XAxis, YAxis } from "recharts";
import { Card } from "@/components/ui/Card";

export function CategoryGrowthChart({
  data,
}: {
  data: Array<Record<string, unknown>>;
}) {
  return (
    <Card>
      <div className="mb-5">
        <h2 className="font-display text-xl font-semibold">Category Growth</h2>
        <p className="text-sm text-muted">Average score momentum across rising categories.</p>
      </div>
      <div className="h-80">
        <ResponsiveContainer width="100%" height="100%">
          <AreaChart data={data}>
            <defs>
              <linearGradient id="categoryGrowth" x1="0" y1="0" x2="0" y2="1">
                <stop offset="5%" stopColor="var(--color-accent)" stopOpacity={0.5} />
                <stop offset="95%" stopColor="var(--color-accent)" stopOpacity={0.03} />
              </linearGradient>
            </defs>
            <CartesianGrid stroke="rgba(148, 163, 184, 0.12)" vertical={false} />
            <XAxis dataKey="category" stroke="var(--color-muted)" />
            <YAxis stroke="var(--color-muted)" />
            <Tooltip />
            <Area
              type="monotone"
              dataKey="average_score"
              stroke="var(--color-accent)"
              strokeWidth={2.5}
              fill="url(#categoryGrowth)"
            />
          </AreaChart>
        </ResponsiveContainer>
      </div>
    </Card>
  );
}

