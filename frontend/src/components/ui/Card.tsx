import { PropsWithChildren } from "react";
import { cn } from "@/lib/utils";

export function Card({
  children,
  className,
}: PropsWithChildren<{ className?: string }>) {
  return (
    <section className={cn("glass rounded-[28px] border border-border p-5 shadow-panel", className)}>
      {children}
    </section>
  );
}

