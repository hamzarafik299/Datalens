import { BellDot } from "lucide-react";
import { Card } from "@/components/ui/Card";

export function TrendAlertList({ alerts }: { alerts: Array<Record<string, unknown>> }) {
  return (
    <Card>
      <div className="mb-5 flex items-center gap-3">
        <div className="rounded-2xl bg-[color:var(--color-accent-soft)] p-3 text-accent">
          <BellDot className="h-4 w-4" />
        </div>
        <div>
          <h2 className="font-display text-xl font-semibold">Trend Alerts</h2>
          <p className="text-sm text-muted">Signals worth acting on this week.</p>
        </div>
      </div>
      <div className="space-y-3">
        {alerts.map((alert, index) => (
          <div key={`${alert.title}-${index}`} className="rounded-2xl border border-border p-4">
            <p className="font-semibold">{String(alert.title ?? "Untitled alert")}</p>
            <p className="mt-1 text-sm text-muted">{String(alert.description ?? "")}</p>
          </div>
        ))}
      </div>
    </Card>
  );
}

