import React from "react";
import { clsx, type ClassValue } from "clsx";
import { twMerge } from "tailwind-merge";

export function cn(...inputs: ClassValue[]) {
  return twMerge(clsx(inputs));
}

export function Card({
  className,
  children,
}: {
  className?: string;
  children: React.ReactNode;
}) {
  return (
    <div
      className={cn(
        "rounded-2xl border border-slate-200/80 bg-white p-6 shadow-sm dark:border-slate-800 dark:bg-slate-900",
        className
      )}
    >
      {children}
    </div>
  );
}

export function Button({
  variant = "primary",
  size = "md",
  className,
  ...props
}: React.ButtonHTMLAttributes<HTMLButtonElement> & {
  variant?: "primary" | "secondary" | "outline" | "danger" | "ghost";
  size?: "sm" | "md";
}) {
  const variants = {
    primary: "bg-[#4F46E5] text-white hover:bg-[#4338CA] shadow-sm",
    secondary: "bg-[#7C3AED] text-white hover:bg-[#6D28D9] shadow-sm",
    outline:
      "border border-slate-200 bg-white text-[#101828] hover:bg-slate-50 dark:border-slate-700 dark:bg-slate-900 dark:text-slate-100 dark:hover:bg-slate-800",
    danger: "bg-[#EF4444] text-white hover:bg-red-600",
    ghost: "text-slate-600 hover:bg-slate-100 dark:text-slate-300 dark:hover:bg-slate-800",
  };
  const sizes = {
    sm: "px-3 py-1.5 text-xs",
    md: "px-4 py-2 text-sm",
  };
  return (
    <button
      className={cn(
        "inline-flex items-center justify-center gap-2 rounded-xl font-medium transition-colors disabled:opacity-50",
        variants[variant],
        sizes[size],
        className
      )}
      {...props}
    />
  );
}

export function Badge({
  color = "indigo",
  children,
}: {
  color?: "indigo" | "green" | "amber" | "red" | "slate";
  children: React.ReactNode;
}) {
  const styles = {
    indigo: "bg-indigo-50 text-[#4F46E5] dark:bg-indigo-950/60 dark:text-indigo-300",
    green: "bg-emerald-50 text-[#16A34A] dark:bg-emerald-950/60 dark:text-emerald-300",
    amber: "bg-amber-50 text-[#F59E0B] dark:bg-amber-950/60 dark:text-amber-300",
    red: "bg-red-50 text-[#EF4444] dark:bg-red-950/60 dark:text-red-300",
    slate: "bg-slate-100 text-slate-600 dark:bg-slate-800 dark:text-slate-300",
  };
  return (
    <span className={cn("inline-flex items-center rounded-full px-2.5 py-0.5 text-xs font-medium", styles[color])}>
      {children}
    </span>
  );
}

export function StatCard({
  label,
  value,
  icon,
  trend,
}: {
  label: string;
  value: string | number;
  icon: React.ReactNode;
  trend?: string;
}) {
  return (
    <Card className="flex items-start justify-between">
      <div>
        <p className="text-xs font-medium uppercase tracking-wider text-[#64748B] dark:text-slate-400">
          {label}
        </p>
        <p className="mt-2 text-2xl font-bold text-[#101828] dark:text-white">{value}</p>
        {trend && <p className="mt-1 text-xs text-[#16A34A]">{trend}</p>}
      </div>
      <div className="rounded-xl bg-indigo-50 p-3 text-[#4F46E5] dark:bg-indigo-950/60 dark:text-indigo-300">
        {icon}
      </div>
    </Card>
  );
}
