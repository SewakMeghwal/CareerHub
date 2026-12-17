import React, { useState } from "react";
import { useNavigate } from "react-router-dom";
import { useAuth } from "@/context/AuthContext";
import { Button, Card } from "@/components/ui/Primitives";

export function LoginPage() {
  const { login, registerRecruiter } = useAuth();
  const navigate = useNavigate();
  const [mode, setMode] = useState<"login" | "register">("login");
  const [fullName, setFullName] = useState("");
  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  const [error, setError] = useState("");
  const [submitting, setSubmitting] = useState(false);

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    setError("");
    setSubmitting(true);
    try {
      const user =
        mode === "login"
          ? await login(email, password)
          : await registerRecruiter(fullName, email, password);

      if (user.role === "admin") {
        navigate("/admin");
      } else if (user.role === "recruiter") {
        navigate("/recruiter");
      } else {
        setError("This web console is for Recruiters and Administrators. Please use the CareerHub Android app for Job Seeker accounts.");
      }
    } catch (err: any) {
      setError(err?.response?.data?.message || "Authentication failed. Check your credentials.");
    } finally {
      setSubmitting(false);
    }
  };

  return (
    <div className="flex min-h-screen items-center justify-center bg-[#F8FAFC] p-4 dark:bg-[#0B1120]">
      <Card className="w-full max-w-md space-y-6">
        <div className="text-center">
          <div className="mx-auto flex h-12 w-12 items-center justify-center rounded-2xl bg-gradient-to-br from-[#4F46E5] to-[#7C3AED] text-xl font-bold text-white">
            C
          </div>
          <h1 className="mt-4 text-2xl font-bold text-[#101828] dark:text-white">
            {mode === "login" ? "Sign in to CareerHub" : "Create Recruiter Account"}
          </h1>
          <p className="mt-1 text-sm text-[#64748B]">
            One Platform. Every Career Opportunity.
          </p>
        </div>

        {error && (
          <div className="rounded-xl border border-red-200 bg-red-50 p-3 text-sm text-[#EF4444] dark:border-red-900/50 dark:bg-red-950/40">
            {error}
          </div>
        )}

        <form onSubmit={handleSubmit} className="space-y-4">
          {mode === "register" && (
            <div>
              <label className="mb-1 block text-xs font-medium text-[#64748B]">Full Name</label>
              <input
                type="text"
                required
                value={fullName}
                onChange={(e) => setFullName(e.target.value)}
                placeholder="Priya Nair"
                className="w-full rounded-xl border border-slate-200 px-3.5 py-2.5 text-sm outline-none focus:border-[#4F46E5] dark:border-slate-700 dark:bg-slate-800"
              />
            </div>
          )}
          <div>
            <label className="mb-1 block text-xs font-medium text-[#64748B]">Email Address</label>
            <input
              type="email"
              required
              value={email}
              onChange={(e) => setEmail(e.target.value)}
              placeholder="recruiter@careerhub.in"
              className="w-full rounded-xl border border-slate-200 px-3.5 py-2.5 text-sm outline-none focus:border-[#4F46E5] dark:border-slate-700 dark:bg-slate-800"
            />
          </div>
          <div>
            <label className="mb-1 block text-xs font-medium text-[#64748B]">Password</label>
            <input
              type="password"
              required
              minLength={8}
              value={password}
              onChange={(e) => setPassword(e.target.value)}
              placeholder="••••••••"
              className="w-full rounded-xl border border-slate-200 px-3.5 py-2.5 text-sm outline-none focus:border-[#4F46E5] dark:border-slate-700 dark:bg-slate-800"
            />
          </div>
          <Button type="submit" disabled={submitting} className="w-full py-2.5">
            {submitting ? "Please wait..." : mode === "login" ? "Sign In" : "Create Recruiter Account"}
          </Button>
        </form>

        <div className="text-center text-sm text-[#64748B]">
          {mode === "login" ? (
            <>
              New recruiter?{" "}
              <button
                type="button"
                onClick={() => setMode("register")}
                className="font-semibold text-[#4F46E5] hover:underline"
              >
                Register here
              </button>
            </>
          ) : (
            <>
              Already have an account?{" "}
              <button
                type="button"
                onClick={() => setMode("login")}
                className="font-semibold text-[#4F46E5] hover:underline"
              >
                Sign in
              </button>
            </>
          )}
        </div>
      </Card>
    </div>
  );
}
