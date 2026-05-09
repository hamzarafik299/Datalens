import { useMemo, useState } from "react";
import { TopProductsTable } from "@/components/dashboard/TopProductsTable";
import { Button } from "@/components/ui/Button";
import { Card } from "@/components/ui/Card";
import { useTopProducts } from "@/hooks/useAnalytics";

const pageSize = 12;

export function TopProductsPage() {
  const [offset, setOffset] = useState(0);
  const [category, setCategory] = useState("");
  const [source, setSource] = useState("");
  const [minScore, setMinScore] = useState(70);

  const filters = useMemo(
    () => ({
      limit: pageSize,
      offset,
      min_score: minScore,
      category: category || undefined,
      source: source || undefined,
    }),
    [offset, minScore, category, source],
  );

  const query = useTopProducts(filters);
  const total = query.data?.meta.total ?? 0;

  return (
    <div className="space-y-4">
      <Card>
        <div className="grid gap-4 md:grid-cols-4">
          <label className="text-sm">
            <span className="mb-2 block text-muted">Minimum score</span>
            <input
              type="range"
              min={0}
              max={100}
              value={minScore}
              onChange={(event) => {
                setOffset(0);
                setMinScore(Number(event.target.value));
              }}
              className="w-full"
            />
            <span className="mt-2 block font-medium">{minScore}</span>
          </label>
          <label className="text-sm">
            <span className="mb-2 block text-muted">Category</span>
            <input
              value={category}
              onChange={(event) => {
                setOffset(0);
                setCategory(event.target.value);
              }}
              placeholder="Abaya"
              className="w-full rounded-2xl border border-border bg-transparent px-4 py-3 outline-none"
            />
          </label>
          <label className="text-sm">
            <span className="mb-2 block text-muted">Source</span>
            <input
              value={source}
              onChange={(event) => {
                setOffset(0);
                setSource(event.target.value);
              }}
              placeholder="modanisa"
              className="w-full rounded-2xl border border-border bg-transparent px-4 py-3 outline-none"
            />
          </label>
          <div className="flex items-end">
            <div className="rounded-3xl bg-[color:var(--color-accent-soft)] px-4 py-3 text-sm text-accent">
              {total} products match current filters
            </div>
          </div>
        </div>
      </Card>

      <TopProductsTable products={query.data?.items ?? []} />

      <div className="flex items-center justify-between">
        <p className="text-sm text-muted">
          Showing {offset + 1} to {Math.min(offset + pageSize, total)} of {total}
        </p>
        <div className="flex gap-3">
          <Button type="button" onClick={() => setOffset((value) => Math.max(0, value - pageSize))} disabled={offset === 0}>
            Previous
          </Button>
          <Button
            type="button"
            onClick={() => setOffset((value) => value + pageSize)}
            disabled={offset + pageSize >= total}
          >
            Next
          </Button>
        </div>
      </div>
    </div>
  );
}

