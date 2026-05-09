import { FormEvent, useState } from "react";
import { useNavigate } from "react-router-dom";
import { Button } from "@/components/ui/Button";
import { Card } from "@/components/ui/Card";
import { useLogin } from "@/hooks/useAuth";

export function LoginPage() {
  const navigate = useNavigate();
  const [email, setEmail] = useState("admin@datalens.local");
  const [password, setPassword] = useState("ChangeMe123!");
  const login = useLogin();

  const onSubmit = async (event: FormEvent) => {
    event.preventDefault();
    try {
      await login.mutateAsync({ email, password });
      navigate("/");
    } catch {
      // The mutation state already exposes the error for the UI.
    }
  };

  return (
    <div className="flex min-h-screen items-center justify-center px-4">
      <div className="absolute inset-0 bg-[radial-gradient(circle_at_top_left,rgba(180,95,57,0.25),transparent_30%),radial-gradient(circle_at_bottom_right,rgba(26,143,106,0.18),transparent_25%)]" />
      <Card className="relative z-10 w-full max-w-md p-8">
        <p className="text-xs uppercase tracking-[0.3em] text-muted">SewNest Intelligence</p>
        <h1 className="mt-4 font-display text-4xl font-bold">DataLens</h1>
        <p className="mt-3 text-sm text-muted">
          Sign in to analyze winning products, trends and pricing signals.
        </p>

        <form className="mt-8 space-y-4" onSubmit={onSubmit}>
          <label className="block">
            <span className="mb-2 block text-sm font-medium">Email</span>
            <input
              value={email}
              onChange={(event) => setEmail(event.target.value)}
              className="w-full rounded-2xl border border-border bg-transparent px-4 py-3 outline-none transition focus:border-accent"
              type="email"
            />
          </label>
          <label className="block">
            <span className="mb-2 block text-sm font-medium">Password</span>
            <input
              value={password}
              onChange={(event) => setPassword(event.target.value)}
              className="w-full rounded-2xl border border-border bg-transparent px-4 py-3 outline-none transition focus:border-accent"
              type="password"
            />
          </label>
          {login.isError ? (
            <p className="text-sm text-danger">Unable to sign in. Check your backend and credentials.</p>
          ) : null}
          <Button type="submit" className="w-full py-3" disabled={login.isPending}>
            {login.isPending ? "Signing in..." : "Access Dashboard"}
          </Button>
        </form>
      </Card>
    </div>
  );
}
