import { Bar, BarChart, CartesianGrid, ResponsiveContainer, Tooltip, XAxis, YAxis } from "recharts";
import { Card } from "@/components/ui/Card";

export function AttributeBarChart({
  title,
  description,
  data,
}: {
  title: string;
  description: string;
  data: Array<Record<string, unknown>>;
}) {
  return (
    <Card>
      <div className="mb-5">
        <h2 className="font-display text-xl font-semibold">{title}</h2>
        <p className="text-sm text-muted">{description}</p>
      </div>
      <div className="h-72">
        <ResponsiveContainer width="100%" height="100%">
          <BarChart data={data} layout="vertical" margin={{ left: 12 }}>
            <CartesianGrid stroke="rgba(148, 163, 184, 0.12)" horizontal={false} />
            <XAxis type="number" stroke="var(--color-muted)" />
            <YAxis dataKey="label" type="category" stroke="var(--color-muted)" width={72} />
            <Tooltip />
            <Bar dataKey="value" radius={[0, 12, 12, 0]} fill="var(--color-accent)" />
          </BarChart>
        </ResponsiveContainer>
      </div>
    </Card>
  );
}

