import { Bar, BarChart, CartesianGrid, ResponsiveContainer, Tooltip, XAxis, YAxis } from "recharts";
import { Card } from "@/components/ui/Card";
import { TrendPoint } from "@/types/api";

export function ScoreDistributionChart({ data }: { data: TrendPoint[] }) {
  return (
    <Card>
      <div className="mb-5">
        <h2 className="font-display text-xl font-semibold">Score Distribution</h2>
        <p className="text-sm text-muted">Where the catalog sits on the winning scale.</p>
      </div>
      <div className="h-72">
        <ResponsiveContainer width="100%" height="100%">
          <BarChart data={data}>
            <CartesianGrid stroke="rgba(148, 163, 184, 0.12)" vertical={false} />
            <XAxis dataKey="label" stroke="var(--color-muted)" />
            <YAxis stroke="var(--color-muted)" />
            <Tooltip />
            <Bar dataKey="value" radius={[12, 12, 0, 0]} fill="var(--color-accent)" />
          </BarChart>
        </ResponsiveContainer>
      </div>
    </Card>
  );
}

