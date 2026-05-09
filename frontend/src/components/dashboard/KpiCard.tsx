import { ArrowUpRight } from "lucide-react";
import { Card } from "@/components/ui/Card";
import { formatNumber } from "@/lib/utils";

export function KpiCard({
  eyebrow,
  title,
  value,
  delta,
}: {
  eyebrow: string;
  title: string;
  value: number;
  delta?: string;
}) {
  return (
    <Card className="animate-fade-up overflow-hidden">
      <div className="flex items-start justify-between">
        <div>
          <p className="text-xs uppercase tracking-[0.3em] text-muted">{eyebrow}</p>
          <h3 className="mt-4 text-sm font-medium text-muted">{title}</h3>
          <p className="mt-2 font-display text-4xl font-bold">{formatNumber(value)}</p>
        </div>
        <div className="rounded-2xl bg-[color:var(--color-accent-soft)] p-3 text-accent">
          <ArrowUpRight className="h-4 w-4" />
        </div>
      </div>
      {delta ? <p className="mt-6 text-sm text-muted">{delta}</p> : null}
    </Card>
  );
}

