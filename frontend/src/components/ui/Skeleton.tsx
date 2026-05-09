export function Skeleton({ className }: { className?: string }) {
  return <div className={`animate-pulse-soft rounded-2xl bg-white/40 ${className ?? ""}`} />;
}

