import type { LucideIcon } from "lucide-react";

interface StatCardProps {
  title: string;
  value: number | string;
  icon: LucideIcon;
  accent?: "red" | "amber" | "emerald" | "indigo";
  subtitle?: string;
}

const accentStyles = {
  red: "bg-red-50 text-red-700 border-red-100",
  amber: "bg-amber-50 text-amber-700 border-amber-100",
  emerald: "bg-emerald-50 text-emerald-700 border-emerald-100",
  indigo: "bg-indigo-50 text-indigo-700 border-indigo-100",
};

const iconStyles = {
  red: "text-red-600",
  amber: "text-amber-600",
  emerald: "text-emerald-600",
  indigo: "text-indigo-600",
};

export function StatCard({
  title,
  value,
  icon: Icon,
  accent = "indigo",
  subtitle,
}: StatCardProps) {
  return (
    <div className={`rounded-2xl border p-5 shadow-sm ${accentStyles[accent]}`}>
      <div className="flex items-start justify-between">
        <div>
          <p className="text-sm font-medium opacity-80">{title}</p>
          <p className="mt-2 text-3xl font-bold tracking-tight">{value}</p>
          {subtitle && <p className="mt-1 text-xs opacity-70">{subtitle}</p>}
        </div>
        <div className={`rounded-xl bg-white/70 p-2.5 ${iconStyles[accent]}`}>
          <Icon className="h-5 w-5" />
        </div>
      </div>
    </div>
  );
}
