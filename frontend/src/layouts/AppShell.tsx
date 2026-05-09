import { BarChart3, GitCompareArrows, LayoutDashboard, LogOut, Sparkles } from "lucide-react";
import { NavLink, Outlet, useNavigate } from "react-router-dom";
import { ThemeToggle } from "@/components/ui/ThemeToggle";
import { cn } from "@/lib/utils";
import { clearToken } from "@/services/session";

const navigation = [
  { to: "/", label: "Overview", icon: LayoutDashboard },
  { to: "/products", label: "Top Products", icon: Sparkles },
  { to: "/trends", label: "Trends", icon: BarChart3 },
  { to: "/compare", label: "Compare", icon: GitCompareArrows },
];

export function AppShell() {
  const navigate = useNavigate();

  return (
    <div className="min-h-screen grid-shell">
      <div className="mx-auto flex min-h-screen w-full max-w-[1600px] flex-col px-4 py-4 md:flex-row md:gap-5">
        <aside className="glass mb-4 flex shrink-0 flex-col rounded-[28px] border border-border px-4 py-5 shadow-panel md:mb-0 md:w-[280px]">
          <div className="mb-8 flex items-center gap-3 px-2">
            <div className="flex h-12 w-12 items-center justify-center rounded-2xl bg-[color:var(--color-accent-soft)]">
              <span className="font-display text-xl font-bold text-accent">DL</span>
            </div>
            <div>
              <div className="font-display text-xl font-bold">DataLens</div>
              <p className="text-sm text-muted">SewNest product intelligence</p>
            </div>
          </div>

          <nav className="space-y-2">
            {navigation.map(({ to, label, icon: Icon }) => (
              <NavLink
                key={to}
                to={to}
                end={to === "/"}
                className={({ isActive }) =>
                  cn(
                    "flex items-center gap-3 rounded-2xl px-4 py-3 text-sm font-medium transition",
                    isActive
                      ? "bg-[color:var(--color-accent-soft)] text-accent"
                      : "text-muted hover:bg-white/40 hover:text-ink",
                  )
                }
              >
                <Icon className="h-4 w-4" />
                {label}
              </NavLink>
            ))}
          </nav>

          <div className="mt-auto rounded-3xl border border-border bg-white/40 p-4 dark:bg-white/5">
            <p className="font-display text-sm font-semibold">Daily pipeline</p>
            <p className="mt-2 text-sm text-muted">
              ETL, scoring and trend refresh are scheduled automatically for the SewNest buying team.
            </p>
          </div>
        </aside>

        <main className="flex-1">
          <div className="glass mb-4 flex flex-wrap items-center justify-between gap-3 rounded-[28px] border border-border px-5 py-4 shadow-panel">
            <div>
              <p className="text-sm uppercase tracking-[0.25em] text-muted">Product Analytics</p>
              <h1 className="font-display text-2xl font-bold">Winning modest-fashion intelligence</h1>
            </div>
            <div className="flex items-center gap-3">
              <ThemeToggle />
              <button
                type="button"
                className="inline-flex items-center gap-2 rounded-2xl border border-border px-4 py-2 text-sm text-muted transition hover:text-ink"
                onClick={() => {
                  clearToken();
                  navigate("/login");
                }}
              >
                <LogOut className="h-4 w-4" />
                Logout
              </button>
            </div>
          </div>
          <Outlet />
        </main>
      </div>
    </div>
  );
}

