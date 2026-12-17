import React from "react";
import { Link, useLocation } from "react-router-dom";
import {
  Briefcase,
  Building2,
  LayoutDashboard,
  LogOut,
  Moon,
  ShieldCheck,
  Sun,
  Users,
} from "lucide-react";
import { useAuth } from "@/context/AuthContext";
import { Badge, Button } from "@/components/ui/Primitives";

export function Layout({ children }: { children: React.ReactNode }) {
  const { user, darkMode, toggleDarkMode, logout } = useAuth();
  const location = useLocation();

  const navItems =
    user?.role === "admin"
      ? [
          { to: "/admin", label: "Platform Overview", icon: <ShieldCheck className="h-4 w-4" /> },
          { to: "/recruiter", label: "Recruiter & Jobs", icon: <Briefcase className="h-4 w-4" /> },
        ]
      : [
          { to: "/recruiter", label: "Recruiter Console", icon: <LayoutDashboard className="h-4 w-4" /> },
        ];

  return (
    <div className="flex min-h-screen bg-[#F8FAFC] dark:bg-[#0B1120]">
      <aside className="hidden w-64 flex-col border-r border-slate-200 bg-white p-5 dark:border-slate-800 dark:bg-slate-900 md:flex">
        <div className="flex items-center gap-2.5 px-2 pb-6">
          <div className="flex h-9 w-9 items-center justify-center rounded-xl bg-gradient-to-br from-[#4F46E5] to-[#7C3AED] text-white font-bold">
            C
          </div>
          <div>
            <p className="text-base font-bold text-[#101828] dark:text-white">CareerHub</p>
            <p className="text-[11px] text-[#64748B]">Console</p>
          </div>
        </div>

        <nav className="flex-1 space-y-1">
          {navItems.map((item) => {
            const active = location.pathname.startsWith(item.to);
            return (
              <Link
                key={item.to}
                to={item.to}
                className={`flex items-center gap-3 rounded-xl px-3 py-2.5 text-sm font-medium transition-colors ${
                  active
                    ? "bg-indigo-50 text-[#4F46E5] dark:bg-indigo-950/60 dark:text-indigo-300"
                    : "text-[#64748B] hover:bg-slate-100 dark:text-slate-400 dark:hover:bg-slate-800"
                }`}
              >
                {item.icon}
                {item.label}
              </Link>
            );
          })}
        </nav>

        <div className="border-t border-slate-200 pt-4 dark:border-slate-800">
          <div className="mb-3 px-2">
            <p className="truncate text-sm font-semibold text-[#101828] dark:text-white">
              {user?.full_name || user?.email}
            </p>
            <div className="mt-1">
              <Badge color={user?.role === "admin" ? "indigo" : "green"}>
                {user?.role?.toUpperCase()}
              </Badge>
            </div>
          </div>
          <div className="flex items-center gap-2">
            <Button variant="outline" size="sm" onClick={toggleDarkMode} className="flex-1">
              {darkMode ? <Sun className="h-4 w-4" /> : <Moon className="h-4 w-4" />}
              {darkMode ? "Light" : "Dark"}
            </Button>
            <Button variant="ghost" size="sm" onClick={logout} title="Sign out">
              <LogOut className="h-4 w-4" />
            </Button>
          </div>
        </div>
      </aside>

      <main className="flex-1 overflow-y-auto p-4 md:p-8">{children}</main>
    </div>
  );
}
